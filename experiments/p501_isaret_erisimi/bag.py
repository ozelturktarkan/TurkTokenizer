"""Bağımsız ham metin geçişi ve A3 girişini kaydeden puansız denetim."""
from a23.runtime import checked_ranker, Scores
from context_p21 import MORPH_KINDS
from experiments.p417_baglam_isaretleri_archive.gozlem import (
    SURFACE,CONSENSUS,PAIR,endings,_paths,_common,_opposites,
)

FLAGS=SURFACE+CONSENSUS+PAIR
BITS={key:1<<i for i,key in enumerate(FLAGS)}
DIRECT=sum(BITS[k] for k in SURFACE)
ALL=sum(BITS.values())
EMPTY=dict(candidate_keys=(),search_complete=False)


def mask(keys):
    return sum(BITS[k] for k in set(keys))


def words(plan):
    return {j:plan.text[u.start:u.end] for j,u in enumerate(plan.units) if u.kind in MORPH_KINDS}


def adjacent(plan,a,b):
    left,right=plan.units[a],plan.units[b]
    gap=plan.text[left.end:right.start]
    return (left.group is not None and left.group==right.group and
            left.index is not None and right.index==left.index+1 and bool(gap)
            and not gap.strip(" \t") and all(u.kind=="LAYOUT" for u in plan.units[a+1:b]))


def prepare(plan,batch):
    """Yalnız ham aralıklar ve önceden toplanmış, puansız aday alanları."""
    result={}
    last=None
    for j,raw in words(plan).items():
        paths=_paths(batch.get(j))
        result[j]=mask(endings(raw)|_common(paths))
        if last is not None:
            i,prior=last
            if prior and paths and adjacent(plan,i,j) and _opposites(prior,paths):
                result[i]|=BITS[PAIR[0]]|BITS[PAIR[1]]
                result[j]|=BITS[PAIR[0]]|BITS[PAIR[2]]
        last=j,paths
    return result


class CachedProvider:
    def __init__(self,cache):
        self.cache=cache

    def candidates(self,raw):
        v=self.cache.get(raw,EMPTY)
        return dict(paths=[{"key":k} for k in v["candidate_keys"]],search_complete=v["search_complete"])


class SurfaceProbe:
    """A3 sözleşmesinde ulaşılabilen yüzey işaretlerini gözle. Model yükleme."""
    def score(self,words,index,keys):
        self.result=mask(endings(words[index])),keys
        zeros=(0.0,)*len(keys)
        return Scores(zeros,zeros,zeros)


class InputCheck:
    def __init__(self):
        self.probe=SurfaceProbe()
        self.adapter=checked_ranker(self.probe)
        self.observations=[]

    def choose(self,words,i,paths,codec=None):
        # Önbellek tekilleştirilmiş kanonik anahtarları sıralı verir.
        if paths:
            self.adapter.score(words,i,paths)
            self.observations.append((words[i],*self.probe.result))
        else:
            self.observations.append((words[i],None,()))
        # Seçim ve kodlama yapılmıyor. Sabit sıfırlar hiçbir karara girmez.
        return None
