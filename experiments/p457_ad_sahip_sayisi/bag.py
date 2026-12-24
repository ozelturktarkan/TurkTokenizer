"""K05.1–3 · Etiketsiz sayı kanıtı. Eski karar ve hedef listesi alınmaz."""
from collections import defaultdict
from experiments.p455_iyelik_belirtme.bag import choices, unpack, lower
from .hazirla import require

PL = "NUMBER_PL"
SG3 = "POSS_3_SING"
PL3 = "POSS_3_PLUR"
ACC = "CASE_ACC"
GEN = "CASE_GEN"
S, P = "tekil", "çoğul"
CODES = {"K05.1": (P,S), "K05.2": (P,P), "K05.3": (S,P)}
PREFIX = {"K05.1": (PL,SG3), "K05.2": (PL,PL3), "K05.3": (PL3,)}
FLAGS = {b: ("ad_cogul_kanitli" if x==P else "ad_tekil_kanitli",
             "sahip_ucuncu_tekil" if y==S else "sahip_ucuncu_cogul") for b,(x,y) in CODES.items()}
MODES = ("bicim","ad","sahip","ortak","terim")
QUANTITY = {"çeşitli":P, "tek":S, "biricik":S}
CASES = frozenset((ACC,GEN,"CASE_ABL","CASE_DAT","CASE_LOC","CASE_INS"))


def available(u, blocked):
    return u["word"] and u["complete"] and bool(u["keys"]) and u["address"] not in blocked


def before(units, i, blocked):
    for j in range(i-1, max(i-4,-1), -1):
        u = units[j]
        if not available(u, blocked) or u["group"]!=units[i]["group"]:
            break
        yield u


def family(u):
    """Üç olasılığı aynı ad tabanında ve aynı dış hâlde doğrula."""
    forms = defaultdict(dict)
    for k,root,kind,tags,end in choices(u):
        if kind != "NOUN" or end != "NOUN":
            continue
        for b,prefix in PREFIX.items():
            if tags == prefix+(ACC,):
                forms[root].setdefault(b,[]).append(k)
    # Eksik üçlü veya birden fazla kök tek bir sayı kararına zorlanmaz.
    if len(forms)!=1:
        return {}
    paths = next(iter(forms.values()))
    if set(paths)!=set(CODES) or any(len(v)!=1 for v in paths.values()):
        return {}
    return {b:paths[b][0] for b in CODES}


def modifier(u):
    word = lower(u["raw"])
    if word not in QUANTITY:
        return None
    valid = [k for k,_,_,_,end in choices(u) if end=="ADJ"]
    if not valid or any(end in ("NOUN","PROPN","VERB","PRON") for *_,end in choices(u)):
        return None
    return dict(position=u["address"],raw=u["raw"],keys=valid,number=QUANTITY[word])


def possessor(u):
    values = defaultdict(list)
    for k,root,kind,tags,end in choices(u):
        if kind=="NOUN" and end=="NOUN" and tags in ((GEN,), (PL,GEN)):
            values["ad_tekil" if tags==(GEN,) else "ad_cogul"].append(k)
        if kind=="PRON" and end=="PRON" and tags in ((GEN,), (PL,GEN)):
            word = lower(u["raw"])
            if word=="onların" and lower(root) in ("o","onlar"):
                values["zamir_cogul"].append(k)
            if word=="onun" and lower(root)=="o" and tags==(GEN,):
                values["zamir_tekil"].append(k)
    if not values:
        return None
    keys = sorted(k for group in values.values() for k in group)
    numbers = {S if key.endswith("_tekil") else P for key in values}
    number = next(iter(numbers)) if len(numbers)==1 else None
    # Çoğul ad tamlayanı tekil iyelik uyumuna da izin verebilir.
    agreement = None if "ad_cogul" in values else number
    return dict(position=u["address"], raw=u["raw"], keys=keys, number=number, agreement=agreement,
                readings=sorted(values), alternative=sorted(set(u["keys"])-set(keys)))


def evidence(left):
    count = modifier(left[0]) if left else None
    rest = left[1:] if count else left
    if count and rest and modifier(rest[0]):
        return None, None, "coklu_niteleyici"
    holder = possessor(rest[0]) if rest else None
    if holder and len(rest)>1 and possessor(rest[1]):
        return count, None, "ic_ice_ilgi"
    return count, holder, None


def bare_root(u):
    roots = {lower(root) for _,root,kind,tags,end in choices(u) if kind==end=="NOUN" and not tags}
    if len(roots)!=1 or any(end in ("ADJ","VERB","PRON") for *_,end in choices(u)):
        return None
    return next(iter(roots))


def witnesses(records, blocked):
    """Başka metinde, başka dış hâlde ad çifti. Yalnız ayrı varsayım için."""
    index = defaultdict(list)
    for row in records:
        units = row["units"]
        text = tuple(lower(v["raw"]) for v in units)
        for i,u in enumerate(units):
            if not i or not available(u,blocked):
                continue
            v = units[i-1]
            if not available(v,blocked) or v["group"]!=u["group"]:
                continue
            root = bare_root(v)
            if not root:
                continue
            seen = set()
            for key,lemma,kind,tags,end in choices(u):
                if (kind==end=="NOUN" and tags and tags[-1] in CASES-{ACC}
                        and tags[:-1] in PREFIX.values() and (lemma,tags[-1]) not in seen):
                    index[root,lower(lemma)].append((text,dict(position=u["address"],left=v["address"],case=tags[-1])))
                    seen.add((lemma,tags[-1]))
    return index


def decide(rules, units, i, gate, index):
    u = units[i]
    t = dict(position=u["address"],raw=u["raw"],kept=u["keys"],gate=gate,applied=False,
             paths={},branches=[],noun=None,holder=None,issue=None,term=[],reason="kapsam_disi",
             modes={m:[] for m in MODES})
    if not gate or not available(u,rules.controls):
        return t
    paths = family(u)
    if not paths:
        t["reason"] = "uclu_yok"
        return t
    # Her dalı koşullu olarak ayrı dene. Bunlar üç eşzamanlı gözlem sayılmaz.
    for code,key in paths.items():
        res = rules.review(u["address"],u["keys"],FLAGS[code],source="P457 koşullu aday denetimi")
        require(not res["applied"] and [b["code"] for b in res["branches"]]==[code] and
                key in res["branches"][0]["compatible"],code)
    left = list(before(units,i,rules.controls))
    count, holder, issue = evidence(left)
    x = count["number"] if count else None
    y = holder["agreement"] if holder else None
    def allowed(noun=None,owner=None):
        return sorted(paths[b] for b,(n,s) in CODES.items()
                      if (not noun or n==noun) and (not owner or s==owner))
    both = allowed(x,y)
    if not both:
        issue = "uyumlu_yol_yok"
    if x and y and not issue:
        t["branches"] = [b for b,numbers in CODES.items() if numbers==(x,y)]
    if not x and not holder and not issue and left:
        pair = (bare_root(left[0]),lower(unpack(paths["K05.1"])[0]))
        sentence = tuple(lower(v["raw"]) for v in units)
        # Yakın bir ilgi tamlayanı varsa ad çifti varsayımını uygulama.
        if pair[0] and not any(possessor(v) for v in left[1:]):
            t["term"] = [ref for text,ref in index.get(pair,()) if text!=sentence]
    t["modes"] = dict(bicim=allowed(),ad=allowed(x),sahip=allowed(owner=y),ortak=both,
                      terim=allowed(owner=S) if t["term"] else both)
    reason = (issue or ("iki_kanit" if x and y else "ilgi_uyumu" if y else "ad_sayisi" if x
                        else "iyelik_uyumu_acik" if holder else "sayi_kaniti_yok"))
    t.update(paths=paths, noun=count, holder=holder, issue=issue, reason=reason)
    return t
