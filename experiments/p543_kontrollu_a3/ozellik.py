"""A3 için yalnız çağrıda görülen aday, sözcük ve ham komşu bilgisi."""
import json
from functools import lru_cache
from pathlib import Path

from a23.runtime import Scores
from experiments.p417_baglam_isaretleri_archive.gozlem import endings
from path_ranker_p21 import lower,features,DIMENSIONS,BASE_DIMENSIONS
from .hazirla import A1,SIGNALS
from .dosya import require,digest,read


@lru_cache(maxsize=65536)
def structure(key):
    _,root,events,final=json.loads(key)
    return root,tuple(e[0] for e in events),final


def family(raw):
    hit=endings(raw).intersection(SIGNALS)
    require(len(hit)<=1,"Sözcük sonu çakışması")
    return next(iter(hit),"")


def names(words,index,keys):
    """Sözcük sonu bütün adaylarda sabittir. Yalnız farklı yapılara sütun ekle."""
    flag=family(words[index])
    if not flag or len(keys)<2 or len({structure(k) for k in keys})<2:
        return [()]*len(keys)
    left=lower(words[index-1]) if index>0 else None
    right=lower(words[index+1]) if index+1<len(words) else None
    result=[]
    for k in keys:
        core=(flag,*structure(k))
        result.append(tuple(json.dumps(z,ensure_ascii=False,separators=(",",":"))
            for z in (("local",core),("left",core,left),("right",core,right))))
    return result


def columns(vocab):
    require(vocab==sorted(set(vocab)),"Tekil özellikler")
    return {k:DIMENSIONS+i for i,k in enumerate(vocab)}


def extra_rows(words,index,keys,lookup):
    if not lookup:
        return [[] for _ in keys]
    return [sorted(lookup[k] for k in row if k in lookup) for row in names(words,index,keys)]


class Scorer:
    """Üretim seçimini ve kabul kararını değiştirmeyen deneysel puanlayıcı."""
    a1_contract_id=A1

    def __init__(self,folder,preparation):
        import numpy as np
        info=read(folder/"manifest.json")
        require(info["a1_contract_id"]==A1 and info["preparation"]==preparation and
                info["arm"]==folder.name and info["feature_code"]==digest(Path(__file__)) and
                info["weights"]==digest(folder/"weights.npy") and
                info["vocabulary"]==digest(folder/"vocabulary.json"),"Model kimliği")
        self.model_id=identity(info)
        require(self.model_id==info["model_id"],"Model imzası")
        self.lookup=columns(read(folder/"vocabulary.json"))
        self.local_cols={v for k,v in self.lookup.items() if json.loads(k)[0]=="local"}
        self.w=np.load(folder/"weights.npy",allow_pickle=False)
        require((folder.name=="A" and not self.lookup or folder.name=="B" and self.lookup) and
                self.w.shape==(DIMENSIONS+len(self.lookup),) and np.isfinite(self.w).all(),"Ağırlık şekli")

    def score(self,words,index,keys):
        t=[];l=[];c=[]
        for key,additional in zip(keys,extra_rows(words,index,keys,self.lookup),strict=True):
            orig=features(words,index,{"key":key},"split")
            local=[i for i in orig if i<BASE_DIMENSIONS]+[i for i in additional if i in self.local_cols]
            context=[i for i in orig if i>=BASE_DIMENSIONS]+[i for i in additional if i not in self.local_cols]
            t.append(float(self.w[orig+additional].sum()))
            l.append(float(self.w[local].sum()))
            c.append(float(self.w[context].sum()))
        result=Scores(tuple(t),tuple(l),tuple(c))
        result.validate(len(keys))
        return result


def identity(info):
    return "P543:"+":".join(info[k] for k in ("arm","preparation","feature_code","vocabulary","weights"))
