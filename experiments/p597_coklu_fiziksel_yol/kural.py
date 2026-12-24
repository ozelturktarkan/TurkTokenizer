"""Bağlam kararı yalnız mevcut anahtarlarla alınır. ID sırası oy sayılmaz."""
from dataclasses import dataclass
from functools import lru_cache
import json
from .hazirla import ARMS


@dataclass(frozen=True)
class Word:
    raw: str = ""
    key: str = ""
    keys: tuple = ()

    @property
    def end(self):
        return parse(self.key)[3] if self.key else ""

    @property
    def tags(self):
        return parse(self.key)[2] if self.key else ()

    @property
    def finite3(self):
        return (self.end=="VERB" and "AGR_3_SING" in self.tags
                and any(t.startswith("TAM_") for t in self.tags)
                and not any(t.startswith(("CONV_","PART_","VN_")) for t in self.tags))


@lru_cache(maxsize=8192)
def parse(key):
    root,pos,chain,end = json.loads(key)
    return root,pos,tuple(x[0] for x in chain),end


def rival(t,paths):
    """Aynı yalın kökte tek bir işlevsel rakip ve en az iki ayrı fiziksel dizi."""
    if not t.key or t.key not in paths:
        return ""
    root,pos,tags,end = parse(t.key)
    other = {"DET":"PRON","ADJ":"PROPN"}.get(pos)
    if tags or not other or end!=pos:
        return ""
    options = [k for k in paths if parse(k)==(root,other,(),other)]
    if len(options)!=1 or len({tuple(p) for p in paths[options[0]] if p})<2:
        return ""
    return options[0]


def evidence(t,left,right):
    """Sıfır erteleme, bir geniş kol, iki her iki kol."""
    l = left[0] if left else Word()
    r,s,u = (list(right[:3])+[Word()]*3)[:3]
    if t.end=="DET":
        if r.finite3:
            return 2,"yüklem","bitişik üçüncü tekil çekimli fiil"
        if (r.end in ("NOUN","ADV") and r.tags[-3:]==("PART_DIK","POSS_3_SING","CASE_LOC")
                and (not left or l.end=="CONJ" or l.raw in {",",";",":"})):
            return 1,"zaman","öbek başında üçüncü tekil iyelikli zaman yan cümlesi"
        # Belirtme adayı, sağdaki başın olası nesne okumasını destekler.
        # Belirleyici okuması da mümkün olduğundan yalnız geniş kolda denenir.
        if (r.end=="NOUN" and any(parse(k)[3]=="NOUN" and parse(k)[2][-1:]==("CASE_ACC",)
                                    for k in r.keys) and s.end in ("NOUN","PRON","PROPN")
                and "CASE_DAT" in s.tags and u.finite3 and (not left or l.raw in {",",";",":"})):
            return 1,"nesne","öbek başı, belirtme adayı, yönelme ve üçüncü tekil yüklem"
        if r.end in ("NOUN","PROPN","ADJ"):
            return 0,"ad","sağda ad öbeği olası, zamir için bağımsız kanıt yok"
        return 0,"sınır","bağlı bir yüklem bulunmadı"
    if not t.raw.istitle():
        return 0,"yazım","özel ad için baş harf koşulu sağlanmadı"
    if r.raw.istitle() and r.end=="PROPN" and l.end=="PROPN" and l.raw.istitle():
        return 2,"ad dizisi","iki yanda büyük harfli özel ad"
    if (r.end=="NOUN" and not r.tags and r.raw.islower() and s.raw.istitle()
            and s.end in ("NOUN","PROPN") and "POSS_3_SING" in s.tags
            and l.key and l.end=="ADJ" and any(x.startswith("PART_") for x in l.tags)):
        return 1,"terim","sıfat-fiilden sonra yalın ad ve büyük harfli iyelikli baş, özel ad yorumu tartışmalı"
    if r.end=="PRON":
        return 0,"niceleme","sağdaki zamirle niceleme olası, özel ad kanıtı yetersiz"
    return 0,"niteleme","baş harf tek başına özel adı doğrulamıyor"


def decide(t,paths,left,right,lock):
    alt = rival(t,paths)
    level,signal,why = evidence(t,left,right) if alt else (0,"","uygun çoklu yol rakibi yok")
    return dict(alt=alt,level=level,signal=signal,reason=why,arms=[
        k for k in ARMS if not lock and level>=(2 if k=="dar" else 1)])


def membership(ids,options):
    """Tekil doğruluk puanından ayrı, olası yollara tam ve sıralı üyelik."""
    return ids in options if ids and options else None
