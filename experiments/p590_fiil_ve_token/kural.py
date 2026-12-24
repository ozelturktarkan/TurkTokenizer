"""P589 bağlam desteğini aday düzeyinde tut. Yalnız eşdeğer fiziksel yolların engelini incele."""
from experiments.p546_ortak_baglam.baglam import path
from .hazirla import ARMS


def owners(scores):
    """Her fiziksel diziyi üretebilen farklı kanonik adaylar."""
    result = {}
    for x in scores:
        for ids in x["paths"]:
            if ids:
                result.setdefault(tuple(ids),set()).add(x["key"])
    return result


def noun_pair(a,b):
    """Aynı fiilde PART_DIK → NOUN ve PART_DIK → ADJ → ZERO_NOUN → NOUN.

    Eşitlik yalnız diziyi paylaşan çifti tanımlar. Kanonik anahtarlar birleştirilmez.
    """
    p,q = path(a),path(b)
    if not (p.pos==q.pos=="VERB" and p.root==q.root and p.end==q.end=="NOUN"):
        return False
    if len(p.chain)>len(q.chain):
        p,q = q,p
    if len(q.chain)!=len(p.chain)+1:
        return False
    for i,unit in enumerate(p.chain):
        if unit==("PART_DIK","NOUN"):
            return (q.chain==p.chain[:i]+(("PART_DIK","ADJ"),("ZERO_NOUN","NOUN"))+p.chain[i+1:]
                    and any(t.startswith("POSS_") for t in p.tags[i+1:]))
    return False


def resolve(key,ids,d,arm):
    """İki kolda da tek destekli çözümleme gerekir. Dizi tek başına oy vermez."""
    vote = dict(key=key,arms=[],alt="",ids=[],siblings=[],strength=0,mode="erteleme",
                reason="ayırt edici fiil desteği yok")
    if d["lock"] or d["key"]!=key or d["decisions"]["genis"]["arms"]:
        return dict(vote,mode="koruma",reason="önceki müdahale sabit")
    if path(key).pos!="VERB":
        return dict(vote,mode="kapsam dışı",reason="taban kökü fiil değil")
    scores = d["scores"]
    col = "local" if arm=="dar" else "wide"
    supported = [x for x in scores if x[col]>0]
    if not supported:
        return vote
    if len(supported)!=1:
        return dict(vote,mode="rakip",reason="birden çok destekli çözümleme")
    x = supported[0]
    alt = x["key"]
    vote.update(alt=alt,strength=x[col],reason=x[col+"_reason"])
    if arm=="dar" and x[col]<2:
        return dict(vote,mode="zayıf")
    if alt==key or path(alt).pos!="VERB" or path(alt).root!=path(key).root:
        return dict(vote,mode="kök",reason="aynı fiilin farklı çözümlemesi gerekli")
    if len(x["paths"])!=1 or not x["paths"][0]:
        return dict(vote,mode="yol",reason="önerinin tek bir dizisi yok")
    seq = x["paths"][0]
    siblings = sorted(owners(scores)[tuple(seq)]-{alt})
    vote["siblings"] = siblings
    if ids==seq or key in siblings:
        return dict(vote,mode="tabanla ortak",reason="tabanın fiziksel yoluna dokunma")
    if len(siblings)!=1 or not noun_pair(alt,siblings[0]):
        return dict(vote,mode="ayrı yapı",reason="yalnız aynı fiilin doğrudan ve sıfır ekli adlaşma çifti sınanır")
    rival = next(z for z in scores if z["key"]==siblings[0])
    if rival["local"] or rival["wide"] or rival["paths"]!=[seq]:
        return dict(vote,mode="rakip",reason="eş dizili adayın ayrı desteği veya yolu var")
    return dict(vote,mode="öneri",arms=[arm],ids=seq)


def decide(key,ids,d):
    return {arm:resolve(key,ids,d,arm) for arm in ARMS}
