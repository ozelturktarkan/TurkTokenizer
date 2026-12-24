"""P472 kayıtlarında çoğul ad başı, eksik ilgi adayı ve ek öneriler."""
from experiments.p472_yuklem_niteleme.bag import (
    at, content, lower, nouns, paths, unpack, COORD, part, OTHER, poss, verbs,
)


def plural(u):
    return [k for k in nouns(u) if unpack(k)[2] in (("NUMBER_PL",),("ZERO_NOUN","NUMBER_PL"))]


def derived_only(keys):
    return bool(keys) and all("PART_AOR" in unpack(k)[2] and
                              set(unpack(k)[2])&{"MAKE","A_MAKE"} for k in keys)


def owner_surface(seq,i):
    # Kesme, açık ilgi sonu ve oran öbeği yalnız metinsel bir ipucu verir.
    if not at(seq,i,i+1) or not content(seq[i+1]) or not any(
            "PART_FUT" in unpack(k)[2] and poss(k) for k in nouns(seq[i])):
        return None
    percent = False
    for j in range(i-1,max(-1,i-10),-1):
        u = seq[j]
        if not at(seq,i,j):
            break
        raw = lower(u["raw"]).replace("’","'")
        if raw in ("yüzde","%"):
            percent = True
            continue
        if raw.isdigit() or raw=="-" or any(unpack(k)[0]=="oran" for k in nouns(u)):
            continue
        base,sep,end = raw.rpartition("'")
        if (percent and u["word"] and u["complete"] and not u["keys"] and sep and base.isalpha()
                and u["raw"][:1].isupper() and end in ("in","ın","un","ün","nin","nın","nun","nün")):
            return u["address"]
        break
    return None


def extend(seq,i,v,rules):
    if v["position"] in rules.controls:
        return v
    if not v["branch"]:
        owner = owner_surface(seq,i)
        if owner:
            return dict(v,partial_owner=owner,partial_anchor=seq[i+1]["address"],
                        reason="çıplak ilgi yüzeyi, fiziksel tamlayan adayı eksik")
        return v
    if v["branch"]=="K16.4" and plural(seq[i]) and derived_only(v["supported"]):
        return dict(v,branch=None,kind=None,anchor=None,anchor_keys=[],supported=[],signals=[],
                    reason="çoğul ad ve yalnız türetilmiş sıfat-fiil rakibi")
    if v["branch"] not in ("K16.2","K16.4","K15.1") or v["kind"]=="durum":
        return v
    j = i+1
    if at(seq,i,i+2) and lower(seq[j]["raw"]) in COORD and part(seq[j+1],OTHER|{"PART_FUT"}):
        j += 2
    if not at(seq,i,j+1) or not at(seq,i,j) or v["anchor"]!=seq[j+1]["address"]:
        return v
    heads = plural(seq[j])
    following = seq[j+1]
    if heads and (verbs(following) or lower(following["raw"]) in {"var","yok"}):
        return dict(v,anchor=seq[j]["address"],anchor_keys=heads,reason="çoğul ad ve sağdaki yargı")
    return v
