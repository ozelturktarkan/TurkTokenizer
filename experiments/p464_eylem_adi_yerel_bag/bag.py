"""K08 ve K18.1. Girdi olarak yalnız metin, adaylar ve P463 bağ izleri kullanılır."""
from collections import defaultdict

from experiments.p451_eylem_adi_emir.bag import (
    adjacent, choices, decision, ending, forms, point, warning,
)
from experiments.p463_yerel_bag.bag import FLAGS as LOCAL_FLAGS
from experiments.p463_yerel_bag.paylasilan import unpack
from .hazirla import require

MODES = ("yerel", "esgudum", "ortak")
NOMINAL = ("K08.1", "K08.2", "object", "K08.4")


def span(x, start, end):
    return (0 <= start <= end < len(x["units"]) and
            all(adjacent(x,j,j+1) for j in range(start,end)) and
            all(v["kind"]=="WORD" and v["complete"] and v["keys"] and v["group"] is not None
                for v in x["units"][start:end+1]))


def simple(x, i, pos):
    if not span(x,i,i):
        return []
    out = []
    for k in x["units"][i]["keys"]:
        _, root, tags, end = unpack(k)
        if root == pos == end and not tags:
            out.append(k)
    return out


def third_head(x, i):
    if not span(x,i,i):
        return []
    out = []
    for k in x["features"][i].get("poss",[]):
        tags = unpack(k)[2]
        if tags and tags[-1].startswith("CASE_"):
            tags = tags[:-1]
        if tags[:1] == ("NUMBER_PL",):
            tags = tags[1:]
        if tags in (("POSS_3_SING",),("POSS_3_PLUR",)):
            out.append(k)
    return out


def genitive_actions(f):
    keys = []
    for k in f.get("action",[]):
        tags = unpack(k)[2]
        if ("POLARITY_NEG" not in tags and
                tags[tags.index("VN_MA"):] in (("VN_MA","CASE_GEN"),("VN_MA","NUMBER_PL","CASE_GEN"))):
            keys.append(k)
    return keys


def connections(x):
    """X ve/veya [zarf] Y(-in) + iyelikli ad. İki emir için ayrıca yasak kanıtı ara."""
    found = defaultdict(list)
    fs = x["features"]
    for j,word in enumerate(x["units"]):
        if word["raw"].lower() not in ("ve","veya","yahut") or not simple(x,j,"CONJ"):
            continue
        a, b = j-1, j+1
        if simple(x,b,"ADV"):
            b += 1
        if not span(x,a,b):
            continue
        left, right = fs[a], fs[b]
        both_commands = left.get("ban") and right.get("ban")
        warned = warning(x,a)
        if both_commands and ending(x,b) and (warned or (left.get("plural") and right.get("plural"))):
            for idx in (a,b):
                found[idx].append(dict(role="K08.3", reason="eşgüdümlü yasak",
                    anchor=point(x,idx,fs[idx].get("plural",fs[idx]["ban"])), join=j, members=[a,b]))
            continue
        if warned or not left.get("name") or not span(x,a,b+1):
            continue
        heads = third_head(x,b+1)
        gen = genitive_actions(right)
        if not heads or not (gen or right.get("name")):
            continue
        # Ortak adın önündeki ilgi eki ikinci eylem adı üzerinde bulunabilir.
        for idx in ([a,b] if right.get("name") else [a]):
            other = a if idx == b else b
            other_keys = left["name"] if other == a else (gen or right["name"])
            found[idx].append(dict(role="K08.2", reason="ortak iyelikli ad", anchor=point(x,b+1,heads),
                evidence=point(x,other,other_keys), join=j, members=[a,b], genitive=bool(gen)))
    return found


def nominal_context(x,i,support):
    """Gerek- yan cümlesi ve aynı belgedeki bağımsız iyelikli işlem adı desteği."""
    if not span(x,i-1,i+1) or not x["features"][i].get("name") or warning(x,i):
        return None
    adv = simple(x,i-1,"ADV")
    anchors = []
    for k in x["units"][i+1]["keys"]:
        r, kind, tags, end = unpack(k)
        if (r=="gerek" and kind=="VERB" and end=="NOUN" and
                tags==("PART_DIK","POSS_3_SING","CASE_LOC")):
            anchors.append(k)
    if not adv or not anchors:
        return None
    examples = []
    for ref in support:
        if ref["code"] == x["code"] or ref["text"] == x["text"] or ref["doc"] != x["doc"]:
            continue
        shared = sorted(set(ref["names"]) & set(x["features"][i]["name"]))
        if shared and set(adv) & set(ref["adverbs"]):
            examples.append(dict(code=ref["code"], position=ref["position"], keys=shared, head=ref["anchor"]))
    if not examples:
        return None
    return dict(role="K08.1", reason="gereklilik ve paralel işlem", anchor=point(x,i+1,anchors),
                evidence=point(x,i-1,adv), parallels=examples)


def batch(docs, rules, *, remote=False):
    """İlk turda doğrudan dayanaklar çıkar. Paralel destek kendini beslemez."""
    for x in docs:
        x["features"] = [forms(u) if u["group"] is not None else {} for u in x["units"]]
    support = []
    for x in docs:
        x["results"] = {}
        pairs = connections(x)
        for i,f in enumerate(x["features"]):
            if not (f.get("action") or f.get("ban")):
                continue
            links = choices(x,i,docs if remote else [])["joint"]
            base = decision(rules,x,i,links)
            plus = pairs.get(i,[])
            if plus and any(t["role"] != plus[0]["role"] for t in links):
                plus = links+plus
            if not plus:
                plus = links
            step = decision(rules,x,i,plus)
            x["results"][i] = dict(yerel=base, esgudum=step)
            if step["role"]=="K08.2" and span(x,i-1,i) and simple(x,i-1,"ADV"):
                support.append(dict(doc=x["doc"],code=x["code"],text=x["text"],
                    position=x["units"][i]["address"],names=step["supported"],
                    adverbs=simple(x,i-1,"ADV"),anchor=step["links"][0]["anchor"]))
    for x in docs:
        for i,modes in x["results"].items():
            previous = modes["esgudum"]
            proof = nominal_context(x,i,support) if not previous["links"] else None
            modes["ortak"] = decision(rules,x,i,[proof]) if proof else previous
        yield x


def reconcile(q, units, analyses, mode, rules):
    """K18.1 ilişkisinde iki emir yolu ile aynı adı niteleyen iki işlemi ayır."""
    if not q or not q["branch"]:
        return None
    pos = {v["address"]:i for i,v in enumerate(units)}
    gate = rules.review(q["position"],units[pos[q["position"]]]["keys"],q["signals"],source="P464 · yerel bağ")
    require(q["signals"]==list(LOCAL_FLAGS) and not gate["applied"] and gate["reasons"]==["relation_only"]
            and [v["code"] for v in gate["branches"]]==["K18.1"], "K18.1 sözleşmesi")
    hid, pid = pos[q["head"]],pos[q["peer"]]
    old = dict(modifier=q["position"], head=q["head"], peer=q["peer"], conjunction=q["conjunction"],
               side=q["side"], applied=False, adverb_keys=q["adverb_keys"])
    def status(kind, left, right, anchor=None):
        return dict(**old, kind=kind, head_keys=left, peer_keys=right, anchor=anchor)
    a = analyses.get(hid,{}).get(mode,{})
    b = analyses.get(pid,{}).get(mode,{})
    if a.get("role") in NOMINAL or b.get("role") in NOMINAL:
        # Ortak ad kanıtı olmadan tek taraftan karşı tarafın görevini türetme.
        if a.get("role")==b.get("role")=="K08.2":
            l, r = a["links"][0], b["links"][0]
            if (l["anchor"]==r["anchor"] and l.get("members")==r.get("members")==sorted((hid,pid))
                    and l.get("join")==r.get("join")==pos[q["conjunction"]]
                    and pos[q["position"]]+1==hid and q["heads"]==[q["head"]]):
                return status("eylem_adi",a["supported"],b["supported"],units[l["anchor"]["index"]]["address"])
        return status("ertele",[],[])
    # İki emir adayının uyumu kendi başına yasak kanıtı sayılmaz.
    for decision_at_head, keys in ((a,q["finite_keys"]), (b,q["peer_keys"])):
        if keys and all("TAM_IMP" in unpack(k)[2] and "POLARITY_NEG" in unpack(k)[2] for k in keys):
            if decision_at_head.get("role") != "K08.3":
                return status("ertele",[],[])
    return status("cekimli",q["finite_keys"]+q["participle_keys"],q["peer_keys"])
