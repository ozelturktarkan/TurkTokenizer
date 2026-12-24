"""Tamlayan için her özgün anahtarın kökü, türleri ve son eki birlikte okunur."""
from experiments.p510_kok_siniri_cekim.bag import unpack
from experiments.p512_tamlayan_zarf_bagi.bag import GEN,SECOND,THIRD

NOMINAL={"NOUN","PROPN","PRON"}
CLEAR={"tek yol","yalnız iç iyelik kişisi farklı"}


def signature(k):
    root,start,events,end=unpack(k)
    return root,start,end


def genitive(k):
    """Dış ilgi yalnız son olay olabilir. İçte kalmış ilgi yeterli değildir."""
    root,start,events,end=unpack(k)
    return bool(root and start and end in NOMINAL and events and events[-1][0]==GEN)


def family(k):
    """İlginin hemen önündeki tek iyeliğin kişisi dışında bütün olayları sakla."""
    root,start,events,end=unpack(k)
    prefix=events
    if (len(events)>=2 and events[-1][0]==GEN and events[-2][0].startswith("POSS_")
            and sum(m.startswith("POSS_") for m,_ in events)==1):
        prefix=events[:-2]+(("*",events[-2][1]),events[-1])
    return root,start,prefix,end


def describe(keys):
    keys=sorted(set(keys))
    paths=[k for k in keys if genitive(k)]
    others=[k for k in keys if not genitive(k)]
    kinds={signature(k) for k in paths}
    rival_kinds={signature(k) for k in others}
    if not keys:
        why="aday yok"
    elif not paths:
        why="dış ilgi yok"
    elif len(kinds)>1:
        why="ilgi yollarında kök veya tür ayrışıyor"
    elif rival_kinds-kinds:
        why="başka kök veya tür rakibi"
    elif others:
        why="aynı kök ve türde başka çekim"
    elif len({family(k) for k in paths})>1:
        why="türetme veya ek dizisi ayrışıyor"
    else:
        why="tek yol" if len(paths)==1 else "yalnız iç iyelik kişisi farklı"
    return dict(reason=why,paths=paths,rivals=others,identities=sorted(kinds),
                other_identity=bool(rival_kinds-kinds),same_identity=bool(rival_kinds&kinds))


def examine(keys,raw,gap,pairs,targets,evidence):
    """Bir yolun ekini diğer adayın köküne veya türüne bağlama."""
    facts=describe(keys)
    paths=facts["paths"]
    all_pairs={k for pair in pairs for k in pair}
    backed={pair[int(raw==THIRD)] for pair in pairs}
    if raw and (not evidence or not set(evidence)<=backed):
        raise ValueError("Özgün hedef anahtarı bulunamadı")
    if not pairs or not all_pairs<=set(targets):
        raise ValueError("Özgün çift eksik")
    complete_target=all_pairs==set(targets)
    direct=not (raw==SECOND and gap>0)
    if not raw:
        decision="önceki işaret yok"
    elif not direct:
        decision="uzak zamir, ara bağ açık"
    elif not paths:
        decision="ilgi yoluyla desteklenmiyor"
    elif facts["reason"] not in CLEAR:
        decision="rakip yol"
    elif any(end=="PRON" for _,_,end in facts["identities"]):
        decision="zamirin kişi bağı ayrı"
    elif raw!=THIRD:
        decision="kişi bağı ayrıca gerekli"
    elif set(evidence)!=backed:
        decision="kısmi hedef desteği"
    else:
        decision="yol desteği"
    signal=raw if decision=="yol desteği" else ""
    return dict(**facts,direct=direct,decision=decision,signal=signal,
                narrow=signal if complete_target else "",complete_target=complete_target)


def combine(previous,signal):
    return dict(person=previous or signal,
                source="P516" if previous else "P517" if signal else "çekimser",
                conflict=bool(previous and signal and previous!=signal))
