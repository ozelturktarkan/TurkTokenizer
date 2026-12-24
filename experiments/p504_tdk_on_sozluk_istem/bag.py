"""P21 anahtarlarından komşuluk ve dış hâl desteği. Etiket veya seçim yok."""
from functools import lru_cache
import json
import unicodedata

CASES={"-e":"CASE_DAT","-de":"CASE_LOC","-den":"CASE_ABL","-i":"CASE_ACC","-le":"CASE_INS"}
MODES=("genis","ortak")
NOMINAL={"NOUN","PRON","PROPN"}


def fold(w):
    return unicodedata.normalize("NFC",w).translate(str.maketrans("Iİ","ıi")).lower()


@lru_cache(maxsize=65536)
def parts(key):
    lemma,pos,events,end=json.loads(key)
    return fold(lemma),pos,tuple(e for e,_ in events),end


def finite(key):
    stem,start,tags,end=parts(key)
    if start!="VERB" or end!="VERB":
        return None
    if not any(t.startswith("TAM_") for t in tags) or not any(t.startswith("AGR_") for t in tags):
        return None
    if "TAM_IMP" in tags or any(not t.startswith(("TAM_","AGR_","POLARITY_")) for t in tags):
        return None
    return stem


def outer(key):
    _,_,tags,end=parts(key)
    if end in NOMINAL and tags and tags[-1] in CASES.values():
        return tags[-1]
    return None


def possessive(key):
    _,_,tags,end=parts(key)
    return bool(end in NOMINAL and tags and tags[-1].startswith("POSS_"))


def profile(verb):
    sets=[{CASES[k] for k in labels if k in CASES} for labels in verb["senses"].values()]
    nonobj=any("nesnesiz" in labels for labels in verb["senses"].values())
    # Ortaklık yalnız açık kayıtlar içindir. Bilinmeyen anlamlara işaret taşınmaz.
    return dict(any=sorted(set.union(*sets)),common=[] if nonobj else sorted(set.intersection(*sets)),
                nonobj=nonobj,unmarked=verb["n"]-len(sets))


def inspect(left,right,profiles):
    """Soldaki ve sağdaki aday dizileri salt okunur. İki kol da bütün yolları korur."""
    stems=[finite(k) for k in right]
    known=sorted({s for s in stems if s in profiles})
    if not known:
        return None
    unified=len(known)==1 and all(s==known[0] for s in stems)
    possible=set().union(*(profiles[s]["any"] for s in known))
    common=set(profiles[known[0]]["common"]) if unified else set()
    cases=[outer(k) for k in left]
    support={m:[j for j,c in enumerate(cases) if c in pool]
             for m,pool in zip(MODES,(possible,common),strict=True)}
    return dict(stems=known,unified=unified,unknown=any(profiles[s]["unmarked"] for s in known),
                cases=cases,acc_poss="CASE_ACC" in cases and any(possessive(k) for k in left),
                support=support,right_ix=[i for i,s in enumerate(stems) if s in profiles])
