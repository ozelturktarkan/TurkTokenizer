"""P466 izleri üstünde iki dar değişiklik. Önceki adaylar ve diğer kayıtlar korunur."""
from experiments.p453_arac_adi.bag import lower, unpack
from experiments.p466_arayuz_baglari.bag import title, FLAGS


def revised(seq,i,previous,rules):
    u = seq[i]
    old = previous["relation"]
    name = title(seq,i)
    if not name or not name["tool"]:
        return old
    def good(j):
        return (i<j<len(seq) and seq[j]["word"] and seq[j]["complete"] and
                seq[j]["group"]==u["group"] and seq[j-1]["end"]+1==seq[j]["start"])
    if not old and name["case"]=="CASE_LOC" and good(i+1) and good(i+2):
        keys = [k for k in seq[i+1]["keys"] if unpack(k)[2][-2:]==("VOICE_PASS","INF_MAK")
                and unpack(k)[3]=="NOUN"]
        post = any(unpack(k)[1:]==("ADP",(),"ADP") for k in seq[i+2]["keys"])
        if keys and post and lower(seq[i+2]["raw"])=="üzere":
            return dict(branch="K07.2",anchor=seq[i+1]["address"],anchor_keys=keys,
                        members=name["members"],span=name["span"],reason="edilgen mastar ve ilgeç")
    if old and old["branch"]=="K07.3":
        j = next((n for n,w in enumerate(seq) if w["address"]==old["anchor"]),None)
        if j is None or not good(j) or not good(j+1):
            return old
        obj = any(unpack(k)[1]=="NOUN" and unpack(k)[2] in (("CASE_ACC",),("NUMBER_PL","CASE_ACC"))
                  for k in seq[j]["keys"])
        # Mevcut baş doğrudan iyelikli eylem adı veya -DIK ise yerini koru.
        direct = any(any(t in ("VN_MA","PART_DIK","PART_FUT") for t in unpack(k)[2]) for k in old["anchor_keys"])
        heads = [k for k in seq[j+1]["keys"] if unpack(k)[2][-3:]==("VN_MA","POSS_3_SING","CASE_ACC")
                 and unpack(k)[3]=="NOUN"]
        if obj and not direct and heads and len(heads)==len(seq[j+1]["keys"]):
            return dict(old,anchor=seq[j+1]["address"],anchor_keys=heads,reason="belirtmeli nesne ve iyelikli eylem adı")
    return old


def compare(seq,i,old,rules):
    link = revised(seq,i,old,rules)
    supported = old["supported"]
    if link!=old["relation"] and old["kept"] and old["complete"]:
        code = link["branch"]
        gate = rules.review(old["position"],old["kept"],FLAGS[code],source="P467 · ayrı P466 kontrolü")
        if gate["applied"] or [v["code"] for v in gate["branches"]]!=[code]:
            raise ValueError(code)
        supported = gate["compatible"]
    return dict(position=old["position"],before=old["relation"],after=link,supported=supported,
                same=link==old["relation"] and supported==old["supported"],applied=False)
