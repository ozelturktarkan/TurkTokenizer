"""P470. Yalnız ham birimler ve P21 yolları. Beklentilere erişmez."""
from experiments.p469_madan_zaman_kosul.bag import (
    unpack, lower, regular, paths, predicate_keys, impossible, window,
)

FLAGS = {
    "K09.3": ["eylem_yuklemi","kosul_bagi"],
    "K10.1": ["mastar_oznesi_uyumlu","zorunluluk_yuklemi"],
    "K10.2": ["ad_ve_fiil_ortak_anlam","hedef_yardimci_fiil"],
    "K13.5": ["kacinilmazlik_kalibi","madan_bicimi"],
}
PERSON = {"ben":"1_SING","sen":"2_SING","biz":"1_PLUR","siz":"2_PLUR"}
MEASURE = {"lira","dolar","kuruş","euro","avro","kilo","gram","metre","para","puan","kat","yıl"}
DATIVE = {"dikkat","hesap","göz","el","kayıt","koruma","gözetim","denetim"}


def nominal(unit):
    return [k for k in paths(unit) if unpack(k)[1]=="NOUN" and not unpack(k)[2] and unpack(k)[3]=="NOUN"]


def person(keys):
    people = {t.split("_",1)[1] for k in keys for t in unpack(k)[2] if t.startswith("AGR_")}
    if not people:
        people = {t[5:] for k in keys for t in unpack(k)[2] if t.startswith("POSS_")
                  and any(m.startswith("PART_") for m in unpack(k)[2])}
    return next(iter(people)) if len(people)==1 else None


def inf_person(seq,i):
    # Birinci ve ikinci kişi özneleri açıksa kişi çelişkisinde karar verme.
    for j in range(i-2,max(-1,i-10),-1):
        u = seq[j]
        if u["group"]!=seq[i]["group"] or u["raw"] in (".","!","?",";",":"):
            break
        if lower(u["raw"]) in PERSON and any(unpack(k)[1]=="PRON" for k in paths(u)):
            return PERSON[lower(u["raw"])]
        if any(any(t.startswith("TAM_") and t!="TAM_IMP" for t in unpack(k)[2]) for k in predicate_keys(u)):
            break
    return None


def conditional(seq,i):
    kind = "koşul"
    for j in window(seq,i,i+1,10):
        unit = seq[j]
        text = lower(unit["raw"])
        if j==i+1 and text in ("de","da","bile"):
            kind = "ödünleme"
            continue
        if text in ("ne","kim","hangi","nasıl","neden","de","da","bile"):
            continue
        keys = [k for k in predicate_keys(unit) if unpack(k)[1]=="VERB" and
                not {"TAM_COND","TAM_IMP","TAM_OPT"}.intersection(unpack(k)[2])]
        if keys:
            return j,keys,kind
    return None,[],kind


def obligation(seq,i):
    if not regular(seq,i,i-1):
        return
    inf = [k for k in paths(seq[i-1]) if unpack(k)[2][-1:]==("INF_MAK",) and unpack(k)[3]=="NOUN"]
    marker = [k for k in paths(seq[i]) if unpack(k)[0]=="zor" and
              {"POSS_3_SING","CASE_LOC"}<=set(unpack(k)[2])]
    if not inf or not marker:
        return
    direct = [k for k in marker if unpack(k)[3]=="VERB"]
    known = inf_person(seq,i)
    j = None
    aux = []
    if regular(seq,i,i+1):
        aux = [k for k in paths(seq[i+1]) if unpack(k)[0] in ("kal","ol") and unpack(k)[1]=="VERB"
               and any(t.startswith(("TAM_","PART_")) for t in unpack(k)[2])]
        if aux:
            j = i+1
    agreement = person(aux or direct)
    if not aux and not direct and (i+1==len(seq) or seq[i+1]["raw"] in (".","!","?")):
        agreement = "3_SING"
    if not agreement or (known and known!=agreement):
        return
    return inf,j,aux,agreement,known


def action_frame(seq,i,choices):
    # -ken öbeğinin ayrı bir yargısı ya da ad öbeği dışında bir tümleci olmalı.
    if not any(any(t.startswith(("CONV_","TAM_","INF_")) and t!="TAM_IMP"
                   for t in unpack(k)[2]) for k in choices):
        return False
    if i>=2 and regular(seq,i,i-2):
        for k in paths(seq[i-2]):
            _,_,tags,end = unpack(k)
            if end in ("NOUN","PRON","PROPN") and tags[-1:] in (
                    ("CASE_DAT",),("CASE_ACC",),("CASE_ABL",),("CASE_INS",)):
                return True
    if not any(any(t.startswith("CONV_") for t in unpack(k)[2]) for k in choices):
        return False
    for j in window(seq,i,i+1,18):
        if any(unpack(k)[1]=="VERB" and "TAM_OPT" not in unpack(k)[2]
               and "TAM_IMP" not in unpack(k)[2] for k in predicate_keys(seq[j])):
            return True
    return False


def compound(seq,i):
    if not regular(seq,i,i-1):
        return
    left = seq[i-1]
    bare = [k for k in nominal(left) if unpack(k)[0] not in MEASURE]
    dat = [k for k in paths(left) if unpack(k)[0] in DATIVE and unpack(k)[1]=="NOUN"
           and unpack(k)[2]==("CASE_DAT",)]
    for base,links,kind in (("et",bare,"ad + et"),("al",dat,"yönelme + al")):
        if not links:
            continue
        choices = [k for k in paths(seq[i]) if unpack(k)[0:2]==(base,"VERB") and
                   any(t.startswith(("TAM_","CONV_","INF_","VN_","PART_")) for t in unpack(k)[2])]
        if not choices:
            continue
        if base=="et":
            # Eksiz ad ve bağımsız bir fiyat veya miktar ifadesini ayır.
            if i>=2 and (seq[i-2]["raw"].isdigit() or any(unpack(k)[1]=="NUM" for k in paths(seq[i-2]))):
                continue
            if not action_frame(seq,i,choices):
                continue
        else:
            # Belirtili nesne solda, devrik kullanımda sağda olabilir.
            found = False
            for direction in (-1,1):
                for step in range(1,9):
                    j = i+step*direction
                    if not regular(seq,i,j):
                        break
                    if any("CASE_ACC" in unpack(k)[2] and unpack(k)[3] in ("NOUN","PRON","PROPN")
                           for k in paths(seq[j])):
                        found = True
                        break
            if not found:
                continue
        return choices,links,kind


def inevitable(seq,i):
    if not regular(seq,i,i+1):
        return
    right = seq[i+1]
    negative = [k for k in paths(right) if unpack(k)[0] in ("et","dur") and unpack(k)[1]=="VERB" and
                {"ABILITY","POLARITY_NEG"}<=set(unpack(k)[2]) and
                (k in predicate_keys(right) or "PART_AN" in unpack(k)[2])]
    if negative:
        return negative,None,[]
    inf = [k for k in paths(right) if unpack(k)[0]=="dur" and {"ABILITY","INF_MAK"}<=set(unpack(k)[2])]
    if inf:
        for j in window(seq,i,i+2,4):
            limit = [k for k in paths(seq[j]) if impossible(k)]
            if limit:
                return inf,j,limit
            if lower(seq[j]["raw"]) not in ("de","da"):
                break


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],branch=None,anchor=None,
               anchor_keys=[],secondary=None,secondary_keys=[],person=None,subject=None,
               kind=None,signals=[],supported=[],reason="yeterli bağ yok",applied=False)
    if not keys or u["address"] in rules.controls:
        return out

    def link(b,j,anchors,choices,kind,reason,second=None,extra=(),who=None,subject=None):
        gate = rules.review(u["address"],keys,FLAGS[b],source="P470 · bağlam")
        if gate["applied"] or [z["code"] for z in gate["branches"]]!=[b]:
            raise ValueError(b)
        allowed = [] if b=="K10.1" else sorted(set(choices)&set(gate["compatible"]))
        return dict(out,branch=b,anchor=seq[j]["address"],anchor_keys=anchors,
                    secondary=seq[second]["address"] if second is not None else None,
                    secondary_keys=list(extra),signals=FLAGS[b],kind=kind,reason=reason,
                    supported=allowed,person=who,subject=subject)

    cond = [k for k in keys if "TAM_COND" in unpack(k)[2] and unpack(k)[3]=="VERB" and
            any(t.startswith("AGR_") for t in unpack(k)[2])]
    if cond:
        j,anchors,kind = conditional(seq,i)
        if anchors:
            return link("K09.3",j,anchors,cond,kind,"koşul kipi ve ayrı sonuç yüklemi")
    if any(unpack(k)[0]=="zor" for k in keys):
        pair = obligation(seq,i)
        if pair:
            inf,j,aux,who,subject = pair
            return link("K10.1",i-1,inf,[],"yardımcı" if aux else "yüklem",
                        "mastar, bulunma ve kişi uyumu",j,aux,who,subject)
    adv = [k for k in keys if unpack(k)[2][-1:]==("CONV_MADAN",) and unpack(k)[3]=="ADV"]
    if adv:
        z = inevitable(seq,i)
        if z:
            right,j,extra = z
            return link("K13.5",i+1,right,adv,"kaçınılmazlık","olumsuz yeterlik veya olanaksızlık",j,extra)
    if any(unpack(k)[0] in ("et","al") for k in keys):
        pair = compound(seq,i)
        if pair:
            choices,links,kind = pair
            return link("K10.2",i-1,links,choices,kind,"ad ve yardımcı eylem varsayımı")
    return out
