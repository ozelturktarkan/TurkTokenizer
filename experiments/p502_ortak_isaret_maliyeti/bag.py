"""Bağlama bağlı karşılaştırma önerileri. Kaynak tercihleri bu katmana gelmez."""
from functools import lru_cache
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import matches
from experiments.p417_baglam_isaretleri_archive.gozlem import _common,_parse,_opposites
from experiments.p501_isaret_erisimi.bag import BITS,DIRECT,mask
from experiments.p453_arac_adi.bag import lower
from experiments.p468_zaman_eylem_zinciri.bag import inspect as ken
from experiments.p469_madan_zaman_kosul.bag import inspect as madan,event,window,predicate_keys
from experiments.p471_derece_kapsam.bag import feature
from experiments.p472_yuklem_niteleme.bag import inspect as future

MODES=("yuzey","bicim","ortak","yol")
THIRD={"POSS_3_SING","POSS_3_PLUR"}
NOM={"NOUN","PRON","PROPN"}


@lru_cache(maxsize=65536)
def data(key):
    value=_parse(key)
    return value,mask(_common((value,)))


def has_owner(key):
    _,_,tags,end=data(key)[0]
    return end in NOM and tags[-1:]==("CASE_GEN",)


def poss(key):
    _,_,tags,end=data(key)[0]
    if end not in NOM:
        return None
    if tags and tags[-1].startswith("CASE_"):
        tags=tags[:-1]
    return tags[-1] if tags and tags[-1] in THIRD else None


def adjacent(seq,i,j):
    return (0<=j<len(seq) and abs(i-j)==1 and seq[j]["word"] and
            seq[i]["group"] is not None and seq[i]["group"]==seq[j]["group"] and
            seq[max(i,j)].get("joined",True))


def partner(seq,i,key,code):
    j=i+(1 if code=="K11.1" else -1)
    if not adjacent(seq,i,j):
        return False
    own=(data(key)[0],)
    for candidate in seq[j]["keys"]:
        pair=(own,(data(candidate)[0],))
        if _opposites(*(pair if i<j else pair[::-1])):
            return True
    return False


class Forms:
    def __init__(self,branches):
        self.specs={v["id"]:(mask(f for f in v["requires"] if f in BITS),v["match"])
                    for v in branches if any(f in BITS for f in v["requires"])}
        self.memo=lru_cache(maxsize=65536)(self.compatible)

    def compatible(self,key):
        (_,root,tags,end),_=data(key)
        return tuple(code for code,(_,spec) in self.specs.items() if matches((root,tags,end),spec))

    def collect(self,seq,i,bits):
        whole={}
        possible={}
        for n,k in enumerate(seq[i]["keys"]):
            one=(bits&DIRECT)|data(k)[1]
            for code in self.memo(k):
                need=self.specs[code][0]
                if bits&need==need:
                    whole.setdefault(code,[]).append(n)
                if (partner(seq,i,k,code) if code in ("K11.1","K11.2") else one&need==need):
                    possible.setdefault(code,[]).append(n)
        return whole,possible


def anchors(seq,i,possible,rules):
    """Her dalın bağlam varsayımını ayrı tut. Bir dalın işaretini diğerine geçirme."""
    unit=seq[i]
    keys=unit["keys"]
    out={}
    before=seq[i-1] if adjacent(seq,i,i-1) else None
    after=seq[i+1] if adjacent(seq,i,i+1) else None
    def add(code,anchor,allowed=None):
        if code not in possible or not anchor:
            return
        ix=[n for n in possible[code] if allowed is None or keys[n] in allowed]
        if ix:
            out[code]=dict(ix=ix,anchor=anchor)
    def take(row,codes):
        if row["branch"] in codes:
            add(row["branch"],row["anchor"],set(row["supported"]))
    if before and "K02.2" in possible and unit["raw"][:1].islower():
        if any(t[3]=="DET" and not t[2] for t in (data(k)[0] for k in before["keys"])):
            add("K02.2",before["address"])
    if before and possible.keys() & {"K04.2","K05.1","K05.2","K08.4"}:
        for g in before["keys"]:
            if not has_owner(g):
                continue
            word,start,tags,_=data(g)[0]
            if start=="PRON" and lower(word) in {"ben","sen","biz","siz"}:
                continue
            owner=before["address"]
            add("K04.2",owner,{k for k in keys if poss(k)})
            # Çoğul ad tamlayanı tek başına çoğul iyeliği gerektirmez.
            if start=="PRON" and lower(word)=="o":
                if tags==("CASE_GEN",):
                    add("K05.1",owner)
                if tags==("NUMBER_PL","CASE_GEN"):
                    add("K05.2",owner)
            if after and "K08.4" in possible and any(data(k)[0][3]=="ADP" for k in after["keys"]):
                add("K08.4",owner,{k for k in keys if poss(k)=="POSS_3_SING"})
    if after and "K05.4" in possible and any(poss(k) for k in after["keys"]):
        add("K05.4",after["address"],{k for k in keys if has_owner(k)})
    for code in ("K11.1","K11.2"):
        if code in possible:
            end=i+1 if code=="K11.1" else i
            j,_=event(seq,window(seq,end,end+1,8))
            if j is not None:
                add(code,seq[j]["address"])
    if "K12.1" in possible:
        take(ken(seq,i,rules),{"K12.1"})
    if possible.keys() & {"K13.3","K13.4","K13.5"}:
        take(madan(seq,i,rules),{"K13.3","K13.4","K13.5"})
    if "K13.6" in possible:
        j,_=event(seq,window(seq,i,i+1))
        if j is not None:
            add("K13.6",seq[j]["address"])
    if after and possible.keys() & {"K15.2","K15.3","K15.4"}:
        noun=any(data(k)[0][3] in NOM for k in after["keys"])
        verb=bool(predicate_keys(after))
        if noun and not verb:
            add("K15.3",after["address"])
        if verb and not noun:
            add("K15.2",after["address"])
        if "K15.4" in possible and feature(seq,i+1):
            allowed=set()
            for k in keys:
                tags=data(k)[0][2]
                if tags[-3:]==("PART_DIK","POSS_3_SING","CASE_EQU") and (
                        "ABILITY" in tags or (before and lower(before["raw"])=="mümkün")):
                    allowed.add(k)
            add("K15.4",after["address"],allowed)
    if possible.keys() & {"K16.2","K16.3"}:
        take(future(seq,i,rules),{"K16.2","K16.3"})
    return out


def combine(votes):
    pools=[set(v) for v in votes.values() if v]
    conflict=bool(pools and not set.intersection(*pools))
    # Çelişkiyi say, çelişen konumda seçim bildirme. Diğerlerinde seçenekleri sakla.
    return dict(paths=[] if conflict else sorted(set().union(*pools)),conflict=conflict)


def compare(full,context):
    surface={k:v for k,v in full.items() if k.startswith(("K13.","K15."))}
    linked={code:r["ix"] for code,r in context.items()}
    strict={code:[n for n in ix if n in full.get(code,())] for code,ix in linked.items()}
    return {name:combine(votes) for name,votes in zip(MODES,(surface,full,strict,linked))}
