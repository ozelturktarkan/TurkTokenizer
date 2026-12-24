"""Önceki karar ve adaylara dokunmadan ek bağlam işaretlerini kaydet."""
from experiments.p473_gecmis_ve_cati.bag import at, lower, paths, unpack, object_link, self_link, person


def extend(seq,i,old):
    u = seq[i]
    keys = paths(u)
    # Desteği olan eski çatı yorumunu yeniden sınıflama.
    if not keys or old["branch"] in ("K17.1","K17.3"):
        return old
    alternatives = [k for k in keys if unpack(k)[1]=="VERB" and unpack(k)[3]=="VERB"
                    and any(t.startswith("AGR_") for t in unpack(k)[2])]
    who = person(alternatives)
    if who not in ("1_SING","1_PLUR"):
        return old
    signal,link = None,None
    if (any(unpack(k)[0] in {"arttır","azalt","yükselt","durdur","büyüt","daralt","genişlet"}
            and "TAM_PAST" in unpack(k)[2] for k in alternatives)
            and not any("VOICE_CAUS" in unpack(k)[2] for k in keys)):
        link = object_link(seq,i)
        if link is not None:
            signal = "K17.1"
    if not signal and not any("VOICE_REFL" in unpack(k)[2] for k in keys):
        acquired = {unpack(k)[0] for k in keys if "A_ACQUIRE" in unpack(k)[2] and unpack(k)[3]=="VERB"
                    and "AGR_"+who in unpack(k)[2]}
        agent = any(lower(seq[j]["raw"]) in {"tarafından","tarafımdan","tarafımızdan"}
                    for j in range(max(0,i-6),i) if at(seq,i,j))
        if not agent and any(unpack(k)[0] in {r+"la" for r in acquired}|{r+"le" for r in acquired}
                             and "VOICE_PASS" in unpack(k)[2] for k in alternatives):
            signal,link = "K17.3",self_link(seq,i,who)
    if not signal:
        return old
    return dict(old,context_hint=dict(branch=signal,person=who,anchor=seq[link]["address"] if link is not None else None,
                                      supported=[],applied=False))
