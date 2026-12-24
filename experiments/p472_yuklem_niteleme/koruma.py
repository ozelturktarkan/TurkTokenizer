"""P471'in boş adaylı ikinci başını ayrı tut. Yüzey izi aday üretmez."""
from experiments.p471_derece_kapsam.bag import degree, feature, lower, paths, unpack, COORD


def extend(seq,i,v,rules):
    if v["branch"]!="K01.2" or v["kind"]!="özellik" or i+5>=len(seq):
        return v
    if v["position"] in rules.controls or not feature(seq,i+1):
        return v
    conj,second,missing,cop = seq[i+2:i+6]
    if not all(z["group"]==seq[i]["group"] and z["word"] for z in (conj,second,missing,cop)):
        return v
    if lower(conj["raw"]) not in COORD or not degree(second):
        return v
    if not missing["complete"] or missing["keys"] or not missing["raw"].isalpha():
        return v
    if not any(unpack(k)[:2]==("i","VERB") and "TAM_PAST" in unpack(k)[2] for k in paths(cop)):
        return v
    # İlk yerel kararı iki başlı tam ilişki diye puanlama.
    return dict(v,branch=None,kind=None,anchors=[],anchor_keys=[],signals=[],supported=[],
                partial_anchors=[seq[i+1]["address"],second["address"],missing["address"]],
                missing_head=missing["address"],reason="ikinci derece başında P21 adayı yok")
