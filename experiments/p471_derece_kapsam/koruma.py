"""P470'in eski puanlarını görmeden aynı ek kanıtları bütün birimlerde dene."""
from experiments.p470_kosul_birlesik_yuklem.bag import (
    FLAGS, MEASURE, nominal, person, inf_person, predicate_keys, lower, paths, unpack, window,
)
from .bag import span


def support(seq,i):
    if span(seq,i,i-3) and any("CONV_IP" in unpack(k)[2] for k in paths(seq[i-2])) and any(
            "CASE_DAT" in unpack(k)[2] for k in paths(seq[i-3])):
        return "yönelme ve sıralı eylem"
    if span(seq,i,i-4) and any("CONV_ARAK" in unpack(k)[2] for k in paths(seq[i-2])) and any(
            unpack(k)[3]=="ADJ" for k in paths(seq[i-3])) and any(
            "CASE_ACC" in unpack(k)[2] for k in paths(seq[i-4])):
        return "nesne ve ara niteleme"
    directed = False
    for j in window(seq,i,i+1,8):
        unit = seq[j]
        if directed and any({"TAM_IMP","AGR_2_PLUR"}<=set(unpack(k)[2]) for k in predicate_keys(unit)):
            return "yönelme ve çoğul emir"
        if any({"CASE_DAT","POSS_2_PLUR"}<=set(unpack(k)[2]) for k in paths(unit)):
            directed = True
    return None


def extend(seq,i,old,rules):
    keys = paths(seq[i])
    if not keys or old["position"] in rules.controls:
        return old
    if old["branch"]=="K09.3":
        if any(unpack(k)[1] in ("NOUN","ADJ") and "COP_COND" in unpack(k)[2] and
               unpack(k)[0] in ("var","yok") for k in keys):
            return dict(old,branch=None,anchor=None,anchor_keys=[],kind=None,signals=[],supported=[],
                        reason="varlık bildirimi ve koşullu ek-fiil rakibi")
        if span(seq,i,i+1) and lower(seq[i+1]["raw"])=="dahi":
            return dict(old,kind="ödünleme",reason="koşul ve dahi")
    if old["branch"]:
        return old

    def link(b,why,kind,links,choice,aux=None,who=None,subject=None):
        gate = rules.review(old["position"],keys,FLAGS[b],source="P471 · geçmiş bağ")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[b]:
            raise ValueError(b)
        return dict(old,branch=b,anchor=seq[i-1]["address"],anchor_keys=links,signals=FLAGS[b],
                    supported=sorted(set(choice)&set(gate["compatible"])),person=who,subject=subject,
                    secondary=seq[i+1]["address"] if aux else None,secondary_keys=aux or [],
                    kind=kind,reason=why)

    if not span(seq,i,i-1):
        return old
    if span(seq,i,i+1) and any(unpack(k)[0]=="zor" and {"CASE_LOC","POSS_3_SING"}<=set(unpack(k)[2])
                                for k in keys):
        inf = [k for k in paths(seq[i-1]) if unpack(k)[2][-1:]==("INF_MAK",)]
        direct = [k for k in predicate_keys(seq[i+1]) if unpack(k)[0] in ("kal","ol") and
                  unpack(k)[1]=="VERB" and len(unpack(k)[2])==2 and unpack(k)[2][0].startswith("TAM_")]
        who = person(direct)
        subject = inf_person(seq,i)
        if inf and who and (not subject or subject==who):
            return link("K10.1","doğrudan kişi çekimi","yardımcı",inf,[],direct,who,subject)
    et = [k for k in keys if unpack(k)[:2]==("et","VERB") and unpack(k)[2][-2:]==("TAM_AOR","CONV_KEN")]
    if et:
        bare = [k for k in nominal(seq[i-1]) if unpack(k)[0] not in MEASURE]
        if bare and (i<2 or not (seq[i-2]["raw"].isdigit() or any(unpack(k)[1]=="NUM" for k in paths(seq[i-2])))):
            cue = support(seq,i)
            if cue:
                return link("K10.2",cue,"ad + et",bare,et)
    return old
