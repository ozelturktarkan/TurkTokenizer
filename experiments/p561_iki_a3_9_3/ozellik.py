"""A3-B'nin dört bağlam ailesi. Altın etiket, belge, adres veya komşu çözümlemesi almaz."""
import hashlib
import json
from collections import defaultdict
from functools import lru_cache
from a23.runtime import Scores
from path_ranker_p21 import lower,features,DIMENSIONS,BASE_DIMENSIONS
from experiments.p559_cogul_ve_yuklem.bag import distribution
from experiments.p543_kontrollu_a3.dosya import require,read,digest
from .hazirla import A1,HERE,ARMS

BLOCKS=(("VN_MA",0,3,5),("POSS_ACC",15,2,6),("PART_DIK",27,2,5),("PASSIVE_FUT",37,3,5))
END={".","!","?","…"}
PUNCT=END|{",",":",";","—","(",")",'"',"“","”"}
TAILS=(("NUMBER_PL","POSS_3_SING"),("NUMBER_PL","POSS_3_PLUR"),("POSS_3_PLUR",))


@lru_cache(maxsize=100000)
def shape(k):
    root,pos,events,end=json.loads(k)
    chain=tuple(map(tuple,events))
    tags=tuple(x[0] for x in chain)
    return root,pos,chain,end,tags


def gen(s):
    return sum(ch.isalpha() for ch in s)>=3 and s.endswith(("ın","in","un","ün"))


def cue(f,left,right):
    if f==0:
        if distribution(left): return 0
        if "onların" in left: return 1
        if any(left[j]=="ve" and left[j-1].isalpha() and gen(left[j+1]) for j in range(1,len(left)-1)): return 2
        if "onun" in left or any(map(gen,left)): return 3
        return 4
    if f==1:
        if any(t in {"onun","onların"} for t in left[-4:]): return 0
        if any(map(gen,left[-4:])): return 1
        if left and left[-1] in ("bu","şu","o"): return 2
        if left and left[-1]=="bir": return 3
        return 4 if not right or right in PUNCT else 5
    r=lower(right) if right else ""
    if f==2:
        if r in ("takdirde","halinde","hâlinde","durumunda"): return 0
        if r in ("sürece","zaman","anda","sırada"): return 1
        if r in ("için","gibi","kadar","üzere"): return 2
        return 3 if not right or right in PUNCT else 4
    if not right or right in END: return 0
    if right in (",",":",";"): return 1
    if r in ("ve","ama","fakat","ancak"): return 2
    return 3 if right[:1].isupper() else 4


def columns(words,index,keys):
    result=[[] for _ in keys]
    if len(keys)<2:
        return result
    pools=defaultdict(list)
    for i,k in enumerate(keys):
        root,pos,chain,end,tags=shape(k)
        if not chain:
            continue
        if end=="NOUN":
            if tags.count("VN_MA")==1:
                n=tags.index("VN_MA")+1
                if chain[n-1][1]=="NOUN" and tags[n:] in TAILS:
                    pools[0,root,pos,chain[:n]].append((i,TAILS.index(tags[n:])))
            if tags[-1] in ("POSS_3_SING","CASE_ACC"):
                pools[1,root,pos,chain[:-1]].append((i,int(tags[-1]=="CASE_ACC")))
        if (pos=="VERB" and end in ("NOUN","ADJ") and len(tags)>=2 and
                chain[-2]==("PART_DIK",end) and tags[-1].startswith("POSS_") and chain[-1][1]=="-"):
            pools[2,root,pos,chain[:-2],chain[-1]].append((i,int(end=="ADJ")))
        if "VOICE_PASS" in tags:
            if end=="VERB" and tags[-2:]==("TAM_FUT","AGR_3_SING"):
                pools[3,root,pos,chain[:-2]].append((i,0))
            elif end in ("ADJ","NOUN") and chain[-1]==("PART_FUT",end):
                pools[3,root,pos,chain[:-1]].append((i,1 if end=="ADJ" else 2))
    if not pools:
        return result
    left=[]
    for j in range(index-1,max(-1,index-17),-1):
        if words[j] in PUNCT:
            break
        left.append(lower(words[j]))
    left.reverse()
    right=words[index+1] if index+1<len(words) else ""
    for group,pairs in pools.items():
        family=group[0]
        kinds={k for _,k in pairs}
        if len(kinds)<2 or (family==3 and 0 not in kinds):
            continue
        _,base,_,width=BLOCKS[family]
        c=cue(family,left,right)
        for j,kind in pairs:
            result[j].append(base+kind*width+c)
    return [sorted(v) for v in result]


def identity(info):
    fields=("arm","preparation","a1_contract_id","feature_code","weights","schema","fit_partition")
    payload=json.dumps([info[k] for k in fields],ensure_ascii=False,separators=(",",":"))
    return "P561:"+info["arm"]+":"+hashlib.sha256(payload.encode("utf8")).hexdigest()


class Scorer:
    a1_contract_id=A1

    def __init__(self,folder,tag):
        import numpy as np
        info=read(folder/"manifest.json")
        self.arm=folder.name
        require(self.arm in ARMS and info["arm"]==self.arm and info["a1_contract_id"]==A1
                and info["preparation"]==tag==digest(HERE/"preparation.json") and
                info["feature_code"]==digest(HERE/"ozellik.py") and
                info["schema"]==digest(HERE/"plan.json") and info["model_id"]==identity(info)
                and info["weights"]==digest(folder/"weights.npy")==digest(folder/"best.npy")
                and not info["gate_calibrated"],"A3 kimliği")
        self.model_id=info["model_id"]
        self.w=np.load(folder/"weights.npy",allow_pickle=False)
        require(self.w.dtype==np.float32 and np.isfinite(self.w).all() and
                self.w.shape==(DIMENSIONS+(52 if self.arm=="B" else 0),),"Ağırlık şekli")

    def score(self,words,index,keys):
        extras=columns(words,index,keys) if self.arm=="B" else [[] for _ in keys]
        totals=[];local=[];context=[]
        for k,add in zip(keys,extras,strict=True):
            indices=features(words,index,{"key":k},"split")+[DIMENSIONS+x for x in add]
            totals.append(float(self.w[indices].sum()))
            local.append(float(self.w[[x for x in indices if x<BASE_DIMENSIONS]].sum()))
            context.append(float(self.w[[x for x in indices if x>=BASE_DIMENSIONS]].sum()))
        out=Scores(tuple(totals),tuple(local),tuple(context))
        out.validate(len(keys))
        return out
