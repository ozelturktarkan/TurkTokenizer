"""İsim maddeleri için sınırlı biçim denemesi. Kararlı motora yol eklemez."""
from .bag import VOWELS,fold,key


def endings(root):
    last=next((c for c in reversed(root) if c in VOWELS),None)
    if not last:
        return
    high=dict(zip(VOWELS,"ıiıiuüuü"))[last]
    low="e" if last in "eiöü" else "a"
    stop="t" if root[-1] in "çfhkpsşt" else "d"
    vowel=root[-1] in VOWELS
    y="y" if vowel else ""
    loc=stop+low
    pl="l"+low+"r"
    yield "",[]
    yield y+high,["CASE_ACC"]
    yield y+low,["CASE_DAT"]
    yield loc,["CASE_LOC"]
    yield loc+"n",["CASE_ABL"]
    yield loc+"ki",["CASE_LOC","REL_KI_ADJ"]
    yield ("s" if vowel else "")+high,["POSS_3_SING"]
    yield ("n" if vowel else "")+high+"n",["CASE_GEN"]
    yield ("n" if vowel else high+"n"),["POSS_2_SING"]
    yield y+stop+high,["COP_PAST","AGR_3_SING"]
    yield pl,["NUMBER_PL"]
    yield pl+"d"+low+"n",["NUMBER_PL","CASE_ABL"]
    h="i" if low=="e" else "ı"
    yield pl+h,["NUMBER_PL","CASE_ACC"]
    yield pl+h,["NUMBER_PL","POSS_3_SING"]
    yield pl+h,["POSS_3_PLUR"]
    yield pl+h+"nd"+low,["NUMBER_PL","POSS_3_SING","CASE_LOC"]
    yield pl+h+"nd"+low,["POSS_3_PLUR","CASE_LOC"]


def nominal(raw,index):
    w=fold(raw)
    paths=set()
    for n in range(1,len(w)+1):
        stem=w[:n]
        if (stem,"NOUN") not in index:
            continue
        for tail,tags in endings(stem):
            if tail!=w[n:]:
                continue
            events=[[t,{"COP_PAST":"VERB","REL_KI_ADJ":"ADJ"}.get(t,"-")] for t in tags]
            end=next((k for _,k in reversed(events) if k!="-"),"NOUN")
            paths.add(key([stem,"NOUN",events,end]))
    return sorted(paths)


def spellings(raw,paths):
    w=fold(raw)
    upper=str.maketrans("iı","İI")
    first=w[:1].translate(upper).upper()+w[1:]
    forms={w,first,w.translate(upper).upper()}
    import json
    for encoded in paths:
        stem=json.loads(encoded)[0]
        if len(stem)<len(w):
            forms.add(first[:len(stem)]+"'"+w[len(stem):])
    return sorted(forms-{raw})
