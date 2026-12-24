"""Zaman bağında yargı sınırı. Yalnız gözlenen birimler ve önceki karar kullanılır."""
from experiments.p476_ken_eylem_bagi.bag import (
    BOUND, END, FLAGS, QUOTES, frame, govern, near, paths, raw, report_paths, unpack,
)


def select(u, *events, start=None, end=None, root=None):
    found = []
    for k in paths(u):
        stem, pos, tags, last = unpack(k)
        if (start and pos != start) or (end and last != end) or (root and stem != root):
            continue
        if all(x in tags for x in events):
            found.append(k)
    return found


def bare(u, pos):
    return [k for k in paths(u) if unpack(k)[1:] == (pos, (), pos)]


def ken(u):
    return [k for k in paths(u) if unpack(k)[1:] == ("VERB", ("TAM_AOR", "CONV_KEN"), "ADV")]


def possessed(u, form):
    return [k for k in select(u, form, start="VERB") if any(x.startswith("POSS_") for x in unpack(k)[2])
            and not any(x.startswith(("COP_", "TAM_")) for x in unpack(k)[2])]


def window(seq, i):
    # Bir sonraki yargıyı aşma. Tırnak içini, çizgiyle ayrılmış ara cümleyi atla.
    js = []
    quoted = aside = False
    for j in range(i+1, min(i+49, len(seq))):
        u = seq[j]
        r = raw(u)
        if not near(seq, i, j):
            break
        if r in QUOTES:
            quoted = not quoted
            continue
        if quoted:
            continue
        if r == "-" and (aside or any(x["raw"] == "-" for x in seq[j+1:j+13])):
            aside = not aside
            continue
        if aside:
            continue
        if r in END | BOUND | {";"}:
            break
        js.append(j)
    return js


def after(seq, j):
    return raw(seq[j+1]) if near(seq, j, j+1) else ""


def replace_head(seq, i, js, h):
    """Yanlış çekim veya iç tümce kanıtı varsa daha güçlü bir yüklem ara."""
    u = seq[h]
    nxt = after(seq, h)
    rest = [j for j in js if j > h]
    # Açık konuşma çizgisinden sonra alıntı arasına giren aktarım.
    for j in js:
        if j >= h:
            break
        if after(seq, j) == ";" and any(raw(seq[x]) == ":" for x in js if x < j):
            speech = report_paths(govern(seq[j])[1])
            if speech:
                return j, speech, "ara aktarımın sonu"
    if h not in js or not rest:
        return
    n = rest[0]
    adjacent = n == h+1
    if adjacent and select(u, "TAM_FUT", start="VERB"):
        aux = [k for k in govern(seq[n])[1] if unpack(k)[0] == "ol" and "TAM_COND" in unpack(k)[2]]
        if aux:
            return n, aux, "gelecek zaman ve koşullu yardımcı fiil"
    if adjacent and bare(u, "NOUN") and (bare(seq[h-1], "NUM") or seq[h-1]["raw"].isdigit()):
        aux = [k for k in govern(seq[n])[1] if unpack(k)[0] == "ol"]
        if aux:
            return n, aux, "sayı öbeği ardından yüklem"

    part = select(u, "PART_AN", start="VERB")
    dik = possessed(u, "PART_DIK")
    reason = None
    minimum = 4
    if part and adjacent and bare(u, "PROPN") and u["raw"][:1].isupper() and seq[n]["raw"][:1].isupper():
        reason = "özel ad dizisi"
    elif (part and adjacent and h == i+1 and len(rest) >= 3 and rest[:3] == [n,n+1,n+2]
          and bare(seq[n], "NOUN") and bare(seq[n+1], "NOUN") and govern(seq[n+2])[0] >= 4):
        reason = "nitelenen yalın özne ve eksiz nesne"
    elif any("CASE_ABL" in unpack(k)[2] for k in dik) and (nxt in {"ötürü","dolayı"} or select(seq[h-1], "CASE_GEN")):
        reason = "iç cümlede ayrılma hâli"
    elif any("CASE_ACC" in unpack(k)[2] for k in dik) and adjacent:
        reports = report_paths(govern(seq[n])[1])
        if reports:
            return n, reports, "belirtmeli içerik ve aktarım"
        if nxt == "," and raw(seq[i+1]) == ",":
            reason = "virgüller arasında belirtmeli içerik"
    elif h == i+1 and any(unpack(k)[3] == "ADJ" for k in dik):
        for j in rest[:5]:
            imp = [k for k in govern(seq[j])[1] if "TAM_IMP" in unpack(k)[2]]
            if imp and select(seq[j-1], "CASE_ACC") and j >= h+2:
                return j, imp, "nitelenen nesne ve çoğul emir"
    elif adjacent and select(u, "PART_FUT") and bare(seq[n], "NOUN") and select(u, "VOICE_PASS"):
        reason = "edilgen sıfat-fiil ve ad"
    elif adjacent and bare(u, "NOUN") and select(seq[n], "INF_MAK") and after(seq,n) in {"için","üzere"}:
        reason, minimum = "amaç öbeğinde yalın nesne", 3
    elif adjacent and select(u, "NUMBER_PL", "COP_GENERAL", start="NOUN") and select(seq[n], "PART_AN"):
        reason = "süre ifadesi ve sıfat-fiil"
    if reason:
        for j in rest:
            level, keys = govern(seq[j])
            if level >= minimum and after(seq,j) in END | BOUND | {"",":",";","ki",","}:
                return j, keys, reason


def embedded(seq, i, js, h):
    """Açık yan cümle ve adlaşma kanıtını ayrı koşulda karşılaştır."""
    if h is None and i >= 2 and after(seq,i) in QUOTES:
        # İyelikli nesneye bağlanan tamlayan, alıntının dışındaki içerik ipucudur.
        j = i-2
        if raw(seq[j]) in {"da","de"}:
            j -= 1
        if j >= 0 and all(near(seq,i,x) for x in range(j,i)):
            obj = select(seq[i-1],"POSS_3_SING","CASE_ACC",end="NOUN")
            content = [k for k in possessed(seq[j],"PART_DIK") if "CASE_GEN" in unpack(k)[2]]
            if obj and content:
                return j, content, "alıntı öncesinde tamlayan ve iyelikli nesne"
    active = set(js)
    for j in js:
        if h is not None and j >= h:
            break
        u = seq[j]
        nxt = after(seq,j)
        left = seq[j-1]
        if j-1 in active:
            plural = select(u,"PART_AN","NUMBER_PL",start="VERB",end="NOUN")
            if plural and nxt == "," and possessed(left,"VN_MA"):
                return j, plural, "sıralamada adlaşmış çoğul sıfat-fiil"
            inability = select(u,"PART_AN","POLARITY_NEG","ABILITY",start="VERB")
            if h is None and inability and select(left,"CONV_MADAN"):
                return j, inability, "olumsuz zarf-fiil ve yetersizlik"
            if ken(left) and select(u,"PART_AN",start="VERB",end="ADJ") and raw(seq[i+1]) == "ve":
                return j, select(u,"PART_AN",start="VERB",end="ADJ"), "eşgüdümlü iki zaman bağı"
        if h is None:
            continue
        if j+1 in active:
            content = possessed(u, "PART_DIK")
            if content and possessed(seq[j+1],"VN_MA") and any(raw(seq[x]) in {"mi","mı","mu","mü"} for x in js if x < j):
                return j, content, "dolaylı soru ve eylem adı"
            if (any("CASE_ACC" in unpack(k)[2] for k in content) and bare(seq[j+1],"NOUN") and j+2 in active
                    and select(seq[j+2],"INF_MAK") and after(seq,j+2) in {"için","üzere"}):
                return j, [k for k in content if "CASE_ACC" in unpack(k)[2]], "amaç öbeğinden önce belirtmeli içerik"
            if (bare(u,"ADJ") and select(left,"CASE_ABL") and j-1 in active
                    and select(seq[j+1],"PART_AN",root="ol",start="VERB")):
                return j, bare(u,"ADJ"), "ayrılma hâli ve yardımcı fiilli sıfat"
        acts = [k for k in possessed(u,"VN_MA") if unpack(k)[3]=="NOUN"
                and not any(t.startswith("CASE_") for t in unpack(k)[2])]
        if acts and j-1 in active:
            if (select(left,"CASE_DAT") and h == j+3 and {j+1,j+2} <= active and
                    select(seq[j+2],"CASE_DAT") and select(seq[h],"TAM_AOR")):
                return j, acts, "yönelme ve iyelikli eylem adı"
            if (select(left,"CASE_ACC") and j+1 in active and select(seq[j+1],"CASE_GEN")
                    and select(seq[h],"COP_PAST",start="NOUN")):
                return j, acts, "nesneli eylem adı ve ek-fiilli ad yüklemi"
    if h is not None and bare(seq[h],"ADJ") and select(seq[h],"TAM_IMP") and select(seq[h-1],"CASE_DAT"):
        j = js[-1]
        if (j > h+1 and j-1 in active and bare(seq[j],"NOUN") and select(seq[j-1],"CASE_DAT")
                and after(seq,j) in END and not any(govern(seq[x])[0]>=4 for x in js if x>h)):
            return j, bare(seq[j],"NOUN"), "yönelmeli sıfat ve sonda yalın ad yüklemi"


def evaluate(seq, i, old, rules):
    if old["branch"] not in (None,"K12.1") or old["position"] in rules.controls:
        return old, old
    verbal = ken(seq[i])
    if not verbal:
        return old, old
    js = window(seq,i)
    h = next((j for j,v in enumerate(seq) if v["address"]==old["anchor"]),None)
    # P476’nın soldaki ve kayıtlar arası dayanakları sabit kalır.
    if old["anchor"] and (h is None or h <= i):
        return old, old

    def proposal(option):
        if not option:
            return old
        j, keys, reason = option
        if not keys or not near(seq,i,j) or j == h:
            return old
        valid = [k for k in verbal if old["branch"] or frame(seq,i,unpack(k)[0])]
        if not valid:
            return old
        signals = FLAGS["K12.1"]
        gate = rules.review(old["position"],old["kept"],signals,source="P477")
        if gate["applied"] or [b["code"] for b in gate["branches"]] != ["K12.1"]:
            raise ValueError("K12.1")
        supported = sorted(set(valid) & set(gate["compatible"]))
        if not supported:
            return old
        return dict(old,branch="K12.1",anchor=seq[j]["address"],anchor_keys=keys,
                    reason=reason,supported=supported,signals=signals,
                    frame=old["frame"] or (seq[i-1]["address"] if i else None))

    local = proposal(replace_head(seq,i,js,h) if h is not None else None)
    if local != old or (h is not None and h not in js):
        return local, local
    return local, proposal(embedded(seq,i,js,h))
