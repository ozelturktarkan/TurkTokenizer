"""Aynı ölçütü P468'in tüm birimlerine uygula. Önceki puan ve hedefler okunmaz."""
from experiments.p468_zaman_eylem_zinciri.bag import frame, paths, FLAGS
from .bag import window, event, strength, unpack


def weak(keys):
    return bool(keys) and all("TAM_OPT" in unpack(k)[2] or
                              not any(t.startswith("TAM_") for t in unpack(k)[2]) for k in keys)


def extend(seq,i,old,rules):
    if old["branch"] not in (None,"K12.1") or old["position"] in rules.controls:
        return old
    if old["branch"] and not weak(old["anchor_keys"]):
        return old
    # İlk çekim sadece olası istek veya ek-fiil ise daha güçlü sağ bağ ara.
    valid = [k for k in paths(seq[i]) if unpack(k)[1]=="VERB" and unpack(k)[3]=="ADV"
             and unpack(k)[2][-2:]==("TAM_AOR","CONV_KEN") and frame(seq,i,unpack(k)[0])]
    if not valid:
        return old
    j,keys = event(seq,window(seq,i,i+1,16))
    if j is None or strength(seq[j],keys)<3 or weak(keys):
        return old
    anchor = seq[j]["address"]
    if old["anchor"]==anchor:
        return old
    if old["branch"]:
        prior = next(n for n,v in enumerate(seq) if v["address"]==old["anchor"])
        if not i<prior<j:
            return old
    gate = rules.review(old["position"],old["kept"],FLAGS["K12.1"],source="P469 · zaman denetimi")
    if gate["applied"] or [x["code"] for x in gate["branches"]]!=["K12.1"]:
        raise ValueError("K12.1")
    supported = sorted(set(valid)&set(gate["compatible"]))
    if not supported:
        return old
    return dict(old,branch="K12.1",anchor=anchor,anchor_keys=keys,frame=seq[i-1]["address"],
                signals=FLAGS["K12.1"],supported=supported,reason="çerçeve ve güçlü sağ çekim")
