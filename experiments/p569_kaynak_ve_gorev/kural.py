"""İki yüzey öbeği için kaynak etiketinden bağımsız bağlam kanıtları."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import lower,path
from .hazirla import pack

PLACE="yer alan"
FREQ="sık sık"
NOUN=pack(["alan","NOUN",[],"NOUN"])
PART=pack(["al","VERB",[["PART_AN","ADJ"]],"ADJ"])
ADJ=pack(["sık","ADJ",[],"ADJ"])
ADV=pack(["sık","ADV",[],"ADV"])
READINGS={PLACE:(NOUN,PART),FREQ:(ADJ,ADV)}
BOUND={".","?","!",";",":","…","(",")","—"}
LINKS={",","ve","veya","yahut","ya da"}

@dataclass(frozen=True)
class Word:
    raw:str
    start:int
    end:int
    index:int
    key:str|None
    keys:tuple

    @property
    def form(self):
        return lower(self.raw)

    @property
    def p(self):
        return path(self.key) if self.key and self.key in self.keys else None

def separated(text,a,b):
    gap=text[a.end:b.start]
    return bool(gap) and all(c in " \t\u00a0" for c in gap)

def finite(p):
    return bool(p and p.pos==p.end=="VERB" and any(t.startswith("TAM_") for t in p.tags)
                and any(t.startswith("AGR_") for t in p.tags))

def participle(p):
    return bool(p and p.pos=="VERB" and any(t.startswith("PART_") for t in p.tags))

def nominal(p):
    return bool(p and p.pos in ("NOUN","PROPN") and (p.end in ("NOUN","PROPN")
                or any(t.startswith("COP_") for t in p.tags)))

def noun_head(right):
    if not right:
        return None,"sağ bağlam yok"
    coordinated=right[0].form in LINKS
    modified=False
    for i,w in enumerate(right[:12]):
        if w.form in BOUND or finite(w.p):
            break
        if w.form in LINKS:
            if not coordinated:
                break
            continue
        if participle(w.p) or (w.p and w.p.end=="ADJ"):
            modified=True
            continue
        if nominal(w.p) and (not coordinated or modified):
            head=w.raw
            if (i+2<len(right) and right[i+1].form in {"ve","veya"} and nominal(right[i+2].p)):
                head+=" "+right[i+1].raw+" "+right[i+2].raw
            return (head,w),("ortak baş" if coordinated else "ad başı")
    return None,"açık ad başı yok"

def event(right):
    for w in right[:6]:
        if w.form in BOUND or w.form in LINKS:
            break
        if finite(w.p):
            return (w.raw,w),"çekimli fiil"
        if participle(w.p):
            return (w.raw,w),"sıfat-fiil"
    return None,"eylem bağı açık değil"

def evidence(phrase,prior,right):
    if phrase==PLACE:
        locative=bool(prior and prior.p and "CASE_LOC" in prior.p.tags)
        head,kind=noun_head(right)
        supported=bool(locative and head)
        role="adı niteleyen sıfat-fiil öbeği" if supported else "ertelendi"
        left=prior.raw if locative else ""
    else:
        head,kind=event(right)
        supported=bool(head)
        role="sıklık bildiren zarf öbeği" if supported else "ertelendi"
        left=""
    return dict(role=role,link=kind,locative=left,head=head[0] if head else "",
                head_key=head[1].key if head else None,head_start=head[1].start if head else None,
                supported=supported)

def find(text,words):
    # Her ikilemede iki sözcük ama tek bir öbek bağı vardır.
    for i,(first,last) in enumerate(zip(words,words[1:])):
        phrase=first.form+" "+last.form
        if phrase not in READINGS or not separated(text,first,last):
            continue
        prior=words[i-1] if i and separated(text,words[i-1],first) else None
        right=words[i+2:i+15]
        if phrase==FREQ and ((prior and prior.form==first.form) or
            (right and right[0].form==last.form and separated(text,last,right[0]))):
            continue
        info=evidence(phrase,prior,right)
        info.update(phrase=phrase,begin=first.start,finish=last.end)
        targets=(last,) if phrase==PLACE else (first,last)
        for w in targets:
            yield w,info
