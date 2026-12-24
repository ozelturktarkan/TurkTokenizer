"""K13.3 için virgüllü uzak bağ. Girdiler P21 birimleri ve önceki karar."""
from experiments.p469_madan_zaman_kosul.bag import FLAGS, BREAK, lower, paths, unpack
from experiments.p476_ken_eylem_bagi.bag import END, QUOTES, near

TIME = {"önce", "evvel", "sonra", "beri", "itibaren", "çoktan", "henüz", "vakit"}
STOP = BREAK | TIME | {"yoksa", "derken", "diye"}
AUX = {"et", "ol", "yap", "kıl", "eyle"}


def nominal(u, bare=False):
    return [k for k in paths(u) for _,p,t,e in [unpack(k)] if e in {"NOUN","PRON","PROPN"}
            and ((not t and p == e) or (not bare and t[-1:] == ("CASE_ACC",)))]


def finite(u):
    result = []
    for key in paths(u):
        _,_,tags,end = unpack(key)
        if end!="VERB" or not any(t.startswith("AGR_") for t in tags):
            continue
        if any(t.startswith(("VN_","INF_","CONV_","PART_")) for t in tags):
            continue
        if "TAM_IMP" in tags and "AGR_2_SING" in tags:
            continue
        if any(t.startswith(("TAM_","COP_")) for t in tags):
            result.append(key)
    return result


def final_predicate(seq, j, forms):
    if j+1 < len(seq) and seq[j+1]["raw"] not in END:
        return []
    options = []
    for key in forms:
        root, pos, tags, _ = unpack(key)
        if pos!="VERB" or set(tags) & {"TAM_IMP","TAM_OPT","POLARITY_NEG","COP_COND","TAM_COND"}:
            continue
        if not set(tags) & {"TAM_PAST","TAM_PROG1","TAM_PROG2","COP_PAST"}:
            continue
        if root in AUX and not nominal(seq[j-1],bare=True):
            continue
        options.append(key)
    return options


def enclosed(seq, j, forms):
    # Bir biçimin hem emir hem ilgeç olabilmesi tek başına yeterli değil.
    if not near(seq,j,j+1) or not paths(seq[j+1]):
        return None
    if (all("TAM_IMP" in unpack(k)[2] for k in forms)
            and any(unpack(k)[3] in {"POSTP","ADP"} for k in paths(seq[j]))
            and any(unpack(k)[3] in {"NOUN","PROPN","PRON"} for k in paths(seq[j-1]))):
        return "ad sonrası ilgeç"
    if (lower(seq[j+1]["raw"])=="gibi"
            and any(unpack(k)[3] in {"POSTP","ADP"} for k in paths(seq[j+1]))
            and all("COP_EVID" in unpack(k)[2] and unpack(k)[1]!="VERB" for k in forms)):
        return "benzetme öbeğinde ek-fiil"


def distant(seq, i, detailed):
    if not i or not near(seq,i,i-1) or not nominal(seq[i-1]):
        return None
    if not near(seq,i,i+1) or seq[i+1]["raw"] != ",":
        return None
    skipped, commas = [], 0
    for j in range(i+1, min(len(seq), i+49)):
        u = seq[j]
        s = lower(u["raw"])
        if not near(seq,i,j) or s in STOP | QUOTES | END:
            return None
        if s == ",":
            if seq[j-1]["raw"] == ",":
                return None
            commas += 1
            continue
        if not paths(u) or any("CONV_MADAN" in unpack(k)[2] for k in paths(u)):
            return None
        forms = finite(u)
        if not forms:
            continue
        why = enclosed(seq,j,forms) if detailed else None
        if why:
            skipped.append(dict(position=u["address"],raw=u["raw"],reason=why))
            continue
        keys = final_predicate(seq,j,forms)
        if not keys or (j-i <= 12 and commas < 2):
            return None
        return j, keys, skipped, commas


def evaluate(seq, i, old, rules):
    u = seq[i]
    if old["branch"] or u["address"] in rules.controls:
        return old,old
    adv = [k for k in paths(u) if unpack(k)[1]=="VERB" and unpack(k)[3]=="ADV"
           and unpack(k)[2][-1:]==("CONV_MADAN",)]
    if not adv:
        return old,old

    def proposal(option):
        if option is None:
            return old
        j,keys,skipped,commas = option
        signals = FLAGS["K13.3"]
        gate = rules.review(u["address"], old["kept"], signals, source="P478")
        if gate["applied"] or [b["code"] for b in gate["branches"]] != ["K13.3"]:
            raise ValueError("K13.3")
        supported = sorted(set(adv) & set(gate["compatible"]))
        if not supported:
            return old
        h = seq[j]["address"]
        return dict(old,branch="K13.3",anchor=h,anchor_keys=keys,event=h,event_keys=keys,
                    supported=supported,frame=seq[i-1]["address"],signals=signals,
                    reason="nesne ve uzak olumlu yüklem",distance=j-i,commas=commas,skipped=skipped)

    local = proposal(distant(seq,i,False))
    return local, local if local != old else proposal(distant(seq,i,True))
