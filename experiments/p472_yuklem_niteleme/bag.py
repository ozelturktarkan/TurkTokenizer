"""Bağımsız yargı, içerik, sıfat-fiil ve yoksunluk için bağlam kanıtı."""
from experiments.p453_arac_adi.bag import lower, unpack
from experiments.p468_zaman_eylem_zinciri.bag import paths

FLAGS = {
    "K16.1":["bagimsiz_yargi","gelecek_zaman_bagi"],
    "K16.2":["nitelik_ada_bagli","gelecek_sifat_fiili"],
    "K16.3":["icerik_isteyen_ad","iyelikli_yan_cumle","gelecek_sifat_fiili"],
    "K16.4":["nitelik_ada_bagli","sifat_fiili_bagi"],
    "K15.1":["yoksunluk_anlami","durum_veya_ad_niteligi"],
}
CONTENT = {"beklenti","görüş","olasılık","ihtimal","iddia","varsayım","öngörü","tahmin","inanç","kanaat","düşünce"}
STATES = {"dur","kal","yat","bekle","dik","otur","görün","yaşa"}
OTHER = {"PART_DIK","PART_AN","PART_MIS","PART_AOR"}
COORD = {"ve","veya","yahut"}
MODIFIERS = {"bir","bu","şu","diğer","başka","bütün","her","toplam","yaklaşık","milyon","milyar","bin"}


def at(seq,i,j):
    return 0<=j<len(seq) and seq[i]["group"]==seq[j]["group"]


def nouns(u):
    return [k for k in paths(u) if unpack(k)[3] in ("NOUN","PROPN")]


def verbs(u):
    return [k for k in paths(u) if unpack(k)[3]=="VERB" and
            any(t.startswith("TAM_") for t in unpack(k)[2]) and
            any(t.startswith("AGR_") for t in unpack(k)[2])]


def part(u,tags):
    return [k for k in paths(u) if unpack(k)[3]=="ADJ" and set(unpack(k)[2])&tags]


def poss(key):
    return next((t[5:] for t in reversed(unpack(key)[2]) if t.startswith("POSS_")),None)


def content(u):
    return [k for k in nouns(u) if unpack(k)[0] in CONTENT and poss(k)]


def genitive(seq,i):
    for j in range(i-1,max(-1,i-10),-1):
        u = seq[j]
        if not at(seq,i,j):
            break
        if u["raw"].isdigit() or u["raw"] in ("-","%"):
            continue
        if not paths(u) or lower(u["raw"]) in {"ama","ancak","çünkü","fakat","ve"}:
            break
        gen = [k for k in paths(u) if unpack(k)[3] in ("NOUN","PROPN","PRON")
               and unpack(k)[2][-1:]==("CASE_GEN",)]
        if gen:
            return j,gen
        if all(k in verbs(u) for k in paths(u)):
            break
    return None,[]


def owner_agrees(k,g):
    base,p,_,_ = unpack(g)
    direct = {"ben":"1_SING","sen":"2_SING","biz":"1_PLUR","siz":"2_PLUR"}
    if p=="PRON" and base in direct:
        return poss(k)==direct[base]
    return poss(k) in ("3_SING","3_PLUR")


def judgement(seq,i):
    if i<1 or not at(seq,i,i-1):
        return
    left = nouns(seq[i-1])
    if at(seq,i,i+2) and at(seq,i,i+1) and lower(seq[i+1]["raw"])=="gibi":
        stance = [k for k in verbs(seq[i+2]) if unpack(k)[0] in ("görün","dur","gel","gözük")]
        if stance:
            return i+2,stance,"görünüş"
    if not left:
        return
    if i+1==len(seq) or seq[i+1]["raw"] in (".","!","?"):
        return i-1,left,"cümle sonu"
    if not at(seq,i,i+1):
        return
    right = seq[i+1]["raw"]
    if lower(right) in {"mı","mi","mu","mü"} and (i+2==len(seq) or seq[i+2]["raw"]=="?"):
        return i-1,left,"soru"
    if (seq[i-1]["raw"].isupper() and seq[i]["raw"].isupper() and right[:1].isupper()
            and not right.isupper() and i+2<len(seq) and seq[i+2]["raw"][:1].isupper()):
        return i-1,left,"başlık"


def head(seq,i):
    j = i+1
    coordinated = False
    if not at(seq,i,j):
        return
    # Yalnız kapanışı ve önceki açılışı doğrulanan kısa ara seçenek.
    if (seq[j]["raw"]==")" and i>=2 and seq[i-2]["raw"]=="("
            and lower(seq[i-1]["raw"]) in COORD):
        j += 1
    elif lower(seq[j]["raw"]) in COORD:
        if not at(seq,i,j+1) or not part(seq[j+1],OTHER|{"PART_FUT"}):
            return
        coordinated = True
        j += 2
    while at(seq,i,j) and j<=i+7:
        unit = seq[j]
        w = lower(unit["raw"])
        if w.isdigit():
            j += 1
            continue
        if not paths(unit) or w in COORD|{"çünkü","ama","ancak","gibi","için"}:
            return
        if w in MODIFIERS:
            j += 1
            continue
        candidates = nouns(unit)
        adjectival = any(unpack(k)[3]=="ADJ" and unpack(k)[1]!="VERB" for k in paths(unit))
        following = at(seq,i,j+1) and (nouns(seq[j+1]) or lower(seq[j+1]["raw"])=="bir")
        if adjectival and following and not any(poss(k) or any(t.startswith("CASE_") for t in unpack(k)[2])
                                                for k in candidates):
            j += 1
            continue
        if candidates:
            return j,candidates,coordinated
        if not adjectival:
            return
        j += 1


def state(seq,i):
    for j in (i+1,i+5):
        if not at(seq,i,j):
            continue
        if j!=i+1 and not (all(at(seq,i,n) and paths(seq[n]) for n in range(i+1,j))
                and lower(seq[i+1]["raw"]) in COORD and any(
                    unpack(k)[0] in ("biçim","şekil","tarz") and "CASE_LOC" in unpack(k)[2]
                    for k in nouns(seq[j-1]))):
            continue
        keys = [k for k in paths(seq[j]) if unpack(k)[0] in STATES and unpack(k)[1]=="VERB"
                and any(t.startswith(("TAM_","CONV_","PART_")) for t in unpack(k)[2])]
        if keys:
            return j,keys


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],branch=None,kind=None,anchor=None,
               anchor_keys=[],owner=None,owner_keys=[],supported=[],signals=[],reason="dayanak yetersiz",applied=False)
    if not keys or u["address"] in rules.controls:
        return out

    def link(b,kind,j,anchors,choices,why,owner=None,owners=()):
        gate = rules.review(u["address"],keys,FLAGS[b],source="P472 · bağlam")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[b]:
            raise ValueError(b)
        compatible = sorted(set(choices)&set(gate["compatible"]))
        return dict(out,branch=b,kind=kind,anchor=seq[j]["address"],anchor_keys=anchors,
                    owner=seq[owner]["address"] if owner is not None else None,owner_keys=list(owners),
                    supported=compatible,signals=FLAGS[b],reason=why)

    future = [k for k in keys if "TAM_FUT" in unpack(k)[2] and k in verbs(u)]
    future_adj = part(u,{"PART_FUT"})
    future_noun = [k for k in nouns(u) if "PART_FUT" in unpack(k)[2] and poss(k)]
    if future:
        pred = judgement(seq,i)
        if pred:
            j,anchors,kind = pred
            return link("K16.1",kind,j,anchors,future,"çekimli gelecek ve yargı sınırı")
    if at(seq,i,i+1) and (future_adj or future_noun):
        abstract = content(seq[i+1])
        if abstract:
            j,gen = genitive(seq,i)
            compatible = [k for k in future_noun if any(owner_agrees(k,g) for g in gen)]
            if compatible:
                owners = [g for g in gen if any(owner_agrees(k,g) for k in compatible)]
                return link("K16.3","içerik",i+1,abstract,compatible,"iyelikli içerik ve ilgi öbeği",j,owners)
            return dict(out,reason="içerik adı var, iyelik bağı eksik")
        if future_adj:
            pair = head(seq,i)
            if pair:
                j,anchors,_ = pair
                return link("K16.2","gelecek nitelemesi",j,anchors,future_adj,"açık ad başı")
    lack = [k for k in keys if unpack(k)[1]=="NOUN" and unpack(k)[2][-1:]==("WITHOUT",)
            and unpack(k)[3]=="ADJ"]
    if lack:
        if any(at(seq,i,j) and lower(seq[j]["raw"])==lower(u["raw"]) for j in (i-1,i+1)):
            return dict(out,reason="ikileme ve tarz olasılığı")
        stance = state(seq,i)
        if stance:
            j,anchors = stance
            return link("K15.1","durum",j,anchors,lack,"yoksunluk eki ve durum bildiren eylem")
        pair = head(seq,i)
        if pair:
            j,anchors,_ = pair
            return link("K15.1","ad başı",j,anchors,lack,"ad tabanı, yoksunluk eki ve nitelik taşıyıcısı")
        return out
    other = part(u,OTHER)
    if other:
        pair = head(seq,i)
        if pair:
            j,anchors,coord = pair
            if not coord and content(seq[j]) and any(poss(k) for k in nouns(u)):
                return dict(out,reason="adlaşmış içerik olasılığı")
            return link("K16.4","eşgüdüm" if coord else "ad başı",j,anchors,other,"sıfat-fiil ve ad başı")
    return out
