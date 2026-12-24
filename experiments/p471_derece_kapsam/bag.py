"""Derece, iki alternatif ve iki yerel baş. Girdi yalnız metin ve adaylar."""
from experiments.p469_madan_zaman_kosul.bag import lower, paths, unpack, predicate_keys
from experiments.p470_kosul_birlesik_yuklem.bag import nominal

FLAGS = {
    "K01.2":["derecelenebilir_bas","derece_ozellik_veya_eylemde"],
    "K01.3":["ayrilma_obegi","iki_alternatif_karsilasiyor"],
    "K15.4":["ca_bicimi","esitlik_hal_bagi"],
    "K18.3":["ilk_ogede_derece","ikinci_ogede_ayri_derece"],
}
RELATION = {"K01.3","K18.3"}
DEGREE = {"çok","az","pek","hiç","öyle","fazla","gayet","oldukça","daha","en"}
COORD = {"ve","veya","yahut","ama","fakat"}
QUANTITY = {"sayı","miktar","adet","kez","şey","kişi","defa","yıl","gün","saat","tane","yüzyıl"}


def span(seq,i,j):
    return 0<=j<len(seq) and all(seq[z]["group"]==seq[i]["group"] and paths(seq[z])
                                   for z in range(min(i,j),max(i,j)+1))


def tagged(u,tag):
    return [k for k in paths(u) if tag in unpack(k)[2]]


def degree(u):
    return [k for k in paths(u) if unpack(k)[3]=="ADV"] if lower(u["raw"]) in DEGREE else []


def feature(seq,j):
    u = seq[j]
    if any(unpack(k)[0] in QUANTITY and unpack(k)[3]=="NOUN" for k in paths(u)):
        return []
    if lower(u["raw"]) in COORD:
        return []
    result = []
    for k in paths(u):
        _,p,t,e = unpack(k)
        if e in ("ADJ","ADV") or (p=="ADJ" and e=="VERB" and any(x.startswith("COP_") for x in t)):
            result.append(k)
        elif p=="ADJ" and t[-1:]==("CASE_ABL",):
            result.append(k)
        elif e=="NOUN" and "V_AGENT" in t and span(seq,j,j+1) and any(
                unpack(x)[0] in ("biçim","şekil","tarz") and "CASE_LOC" in unpack(x)[2]
                for x in paths(seq[j+1])):
            result.append(k)
    return result


def scope(seq,i):
    if not span(seq,i,i+1):
        return
    h1 = feature(seq,i+1)
    if not h1:
        return
    for j in (i+2,i+3):
        if not span(seq,i,j+2) or lower(seq[j]["raw"]) not in COORD:
            continue
        second = degree(seq[j+1])
        h2 = feature(seq,j+2)
        if second and h2:
            return [(i+1,h1),(j+1,second),(j+2,h2)]


def alternatives(seq,i):
    if not span(seq,i,i-1) or not span(seq,i,i+1):
        return
    left = [k for k in tagged(seq[i-1],"CASE_ABL") if unpack(k)[2][-1:] == ("CASE_ABL",)]
    if not left:
        return
    # Mastardan sonra ikinci eylem aranır. Salt ayrılma ve çekimli fiil yetmez.
    inf = [k for k in left if "INF_MAK" in unpack(k)[2]]
    if inf:
        for j in range(i+1,i+5):
            if not span(seq,i,j) or lower(seq[j]["raw"]) in COORD:
                break
            links = [k for k in paths(seq[j]) if unpack(k)[1]=="VERB" and
                     ("INF_MAK" in unpack(k)[2] or unpack(k)[2][-2:]==("TAM_AOR","CONV_KEN"))]
            if links:
                return [(i-1,inf),(j,links)]
            if any(unpack(k)[1]=="VERB" and not {"TAM_OPT","TAM_IMP"}.intersection(unpack(k)[2])
                   for k in predicate_keys(seq[j])):
                break
        return
    if lower(seq[i+1]["raw"])=="bir":
        for j in (i+2,i+3):
            if not span(seq,i,j):
                break
            heads = [k for k in paths(seq[j]) if unpack(k)[3]=="NOUN" and "POSS_3_SING" in unpack(k)[2]]
            if heads:
                return [(i-1,left),(j,heads)]
    # Karşıt türetimler için aynı taban ve sağda bir ad aranır.
    if span(seq,i,i+2) and any(unpack(k)[3]=="NOUN" for k in paths(seq[i+2])):
        roots = {unpack(k)[0] for k in left if "WITH" in unpack(k)[2]}
        opposite = [k for k in paths(seq[i+1]) if unpack(k)[3] in ("ADJ","NOUN") and any(
            unpack(k)[0]==r and "WITHOUT" in unpack(k)[2] or unpack(k)[0]==r+"dışı" for r in roots)]
        if opposite:
            return [(i-1,left),(i+1,opposite)]


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],branch=None,kind=None,
               anchors=[],anchor_keys=[],supported=[],applied=False,signals=[],reason="dayanak yetersiz")
    if not keys or u["address"] in rules.controls or not span(seq,i,i+1):
        return out

    def link(b,kind,links,choices,why):
        gate = rules.review(u["address"],keys,FLAGS[b],source="P471 · bağlam")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[b]:
            raise ValueError(b)
        supported = [] if b in RELATION else sorted(set(choices)&set(gate["compatible"]))
        return dict(out,branch=b,kind=kind,anchors=[seq[j]["address"] for j,_ in links],
                    anchor_keys=[x for _,x in links],supported=supported,signals=FLAGS[b],reason=why)

    # Ölçü derecesi için sıfat-fiil ve iyelik zinciri ile yeterlik veya mümkün ipucu.
    equ = [k for k in keys if unpack(k)[2][-3:]==("PART_DIK","POSS_3_SING","CASE_EQU") and
           ("ABILITY" in unpack(k)[2] or (span(seq,i,i-1) and lower(seq[i-1]["raw"])=="mümkün"))]
    head = feature(seq,i+1)
    if equ and head:
        return link("K15.4","ölçü",[(i+1,head)],equ,"yeterlik veya olanak sınırı ve derece alan baş")
    adv = degree(u)
    if not adv:
        return out
    pair = scope(seq,i)
    if pair:
        return link("K18.3","iki yerel derece",pair,[],"bağlaç iki ayrı derece öbeğini ayırıyor")
    if lower(u["raw"])!="çok":
        return out
    both = alternatives(seq,i)
    if both:
        return link("K01.3","alternatifler",both,[],"ayrılma öbeği ve yapısal karşıt")
    right = seq[i+1]
    if lower(right["raw"]) in COORD or lower(right["raw"])=="bir" or any(
            unpack(k)[0] in QUANTITY and unpack(k)[3]=="NOUN" for k in paths(right)):
        return out
    if span(seq,i,i+2) and nominal(right):
        aux = [k for k in predicate_keys(seq[i+2]) if unpack(k)[:2]==("et","VERB") and "TAM_IMP" not in unpack(k)[2]]
        if aux:
            return link("K01.2","birleşik",[(i+1,nominal(right)),(i+2,aux)],adv,"ad ve yardımcı fiil")
    verb = [k for k in predicate_keys(right) if unpack(k)[1]=="VERB" and not
            {"TAM_OPT","TAM_IMP"}.intersection(unpack(k)[2])]
    if verb and (not head or any(t in ("TAM_FUT","TAM_PROG1","TAM_PAST","TAM_EVID")
                                for k in verb for t in unpack(k)[2])):
        return link("K01.2","eylem",[(i+1,verb)],adv,"doğrudan eylem çekimi")
    if head:
        return link("K01.2","özellik",[(i+1,head)],adv,"derece alan özellik")
    return out
