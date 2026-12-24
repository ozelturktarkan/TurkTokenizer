"""P182 chooses between two existing full noun paths, leaving all other competitors intact."""
import json
import math
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate, Scores, Tokenizer, checked_ranker
from candidates_p21 import encodable
from experiments.p176_poss_acc_refit.model import ACC, POSS, parse, reference_id, surface
from experiments.p180_bulk_admission.run import read
from experiments.p181_path_support import combined
from path_ranker_p21 import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p182_pair"


@lru_cache(maxsize=32768)
def pair(key):
    if not key:
        return None
    root,pos,events,end = parse(key)
    if (pos!=end or pos!="NOUN" or not events or events[-1] not in ((ACC,"-"),(POSS,"-"))
            or events[:-1] not in ((),(("NUMBER_PL","-"),))):
        return None
    return tuple(json.dumps([root,pos,[*events[:-1],(side,"-")],end],ensure_ascii=False,
                            separators=(",",":")) for side in (POSS,ACC))


class Observations:
    def __init__(self,provider,codec):
        self.provider,self.codec = provider,codec

    @lru_cache(maxsize=16384)
    def ids(self,raw,keys):
        native = self.provider.candidates(raw)
        if not native["search_complete"]:
            return None
        ids = tuple(reference_id(native,k,self.codec,raw) for k in keys)
        return ids if None not in ids and ids[0]!=ids[1] else None

    @lru_cache(maxsize=24000)
    def hints(self,raw):
        native = self.provider.candidates(raw)
        paths = [parse(k) for k in {p["key"] for p in native["paths"]}] if native["search_complete"] else []
        tags = {p[3] for p in paths}
        verbs = {p[0] for p in paths if p[1]=="VERB"}
        gen = any(p[2] and p[2][-1][0]=="CASE_GEN" for p in paths)
        return sorted(tags),sorted(verbs),gen

    def features(self,words,index,key):
        root,_,events,_ = parse(key)
        fs = {"bias","plural="+str(len(events)>1)}
        left = []
        for dist in range(1,4):
            j = index-dist
            if j<0 or not words[j].replace("'","").replace("’","").isalpha():
                break
            raw = words[j]
            tags,_,gen = self.hints(raw)
            w = lower(raw)
            left.extend(f"L{dist}={tag}" for tag in tags)
            if gen:
                left.append(f"L{dist}=GEN")
            if dist==1:
                fs.update(("leftword="+w,"compound="+w+"|"+root))
        if not left:
            left.append("left=boundary_or_unknown")
        fs.update(left)
        found_verb = False
        for j in range(index+1,min(len(words),index+9)):
            raw = words[j]
            if not raw.isalpha():
                break
            tags,verbs,_ = self.hints(raw)
            if j==index+1:
                fs.update("right="+tag for tag in tags)
            if verbs:
                found_verb = True
                dist = str(min(j-index,4))
                fs.add("predicate-distance="+dist)
                fs.update("left/predicate="+cue+"|"+dist for cue in left)
                for verb in verbs:
                    fs.add("predicate="+verb)
                    fs.update("left/verb="+cue+"|"+verb for cue in left)
                break
        if not found_verb:
            fs.add("no-verb-in-window")
        return sorted(fs)


class Scorer:
    def __init__(self,parent,obs,path):
        m = read(path)
        if (m["parent"]!=parent.model_id or m["a1"]!=parent.a1_contract_id or m["code"]!=digest(BASE/"model.py")):
            raise ValueError("P182 A3 sözleşmesi uyuşmuyor")
        self.parent,self.obs,self.weights = parent,obs,m["weights"]
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P182:"+digest(path)+":"+parent.model_id

    def prediction(self,words,i,key):
        return sum(self.weights.get(f,0.) for f in self.obs.features(words,i,key))

    def score(self,words,index,keys):
        before = self.parent.score(words,index,keys)
        winner = min(range(len(keys)),key=lambda j:(-before.total[j],keys[j]))
        paths = pair(keys[winner])
        if not paths or not set(paths).issubset(keys) or not self.obs.ids(words[index],paths):
            return before
        z = self.prediction(words,index,keys[winner])
        target = keys.index(paths[int(z>0)])
        if target==winner or abs(z)<math.log(4.):
            return before
        total,context = list(before.total),list(before.context)
        delta = total[winner]-total[target]+min(abs(z),8.)
        total[target] += delta
        context[target] += delta
        return Scores(tuple(total),before.local,tuple(context))


class Ranker:
    def __init__(self,parent,scorer):
        self.parent,self.scorer = parent,scorer
        self.ranker = checked_ranker(scorer)

    def update(self,words,i,paths,codec,old):
        if not old:
            return old
        key = old["path"]["key"]
        keys = pair(key)
        if not keys or not self.scorer.obs.ids(words[i],keys):
            return old
        if not set(keys).issubset(p["key"] for p in paths):
            raise ValueError("Kanonik çift canlı adaylarda eksik")
        new = self.ranker.choose(words,i,paths,codec)
        if new["path"]["key"] not in keys:
            raise ValueError("A3 çift dışına çıktı")
        return dict(new,**{MARK:dict(log_odds=self.scorer.prediction(words,i,key),
                                      switched=key!=new["path"]["key"])})

    def choose(self,words,i,paths,codec):
        old = self.parent.choose(words,i,paths,codec)
        return self.update(words,i,paths,codec,old)


def gate_inputs(d):
    mark = d[MARK]
    acc = parse(d["path"]["key"])[2][-1][0]==ACC
    support = mark["log_odds"]*(1 if acc else -1)
    return [1.,min(d["margin"] or 0.,12.)/4.,d["model_probability"],float(acc),
            max(-8.,min(8.,support))/4.,float(mark["switched"]),math.log1p(d["candidate_paths"])]


def confidence(d,weights):
    z = sum(x*w for x,w in zip(gate_inputs(d),weights,strict=True))
    return 1/(1+math.exp(-max(-40.,min(40.,z))))


class Gate:
    def __init__(self,parent,m):
        self.parent,self.m = parent,m

    def decide(self,raw,d,complete,can):
        if not d or MARK not in d:
            return self.parent.decide(raw,d,complete,can)
        p = confidence(d,self.m["weights"])
        cut = self.m["threshold"]
        accepted = cut is not None and p>=cut
        return dict(accepted=accepted,risk_score=p,calibrated_probability=None,
                    reason="P182_ACCEPT" if accepted else "P182_BPE")


def tokenizer(directory):
    directory = Path(directory)
    parent = combined.tokenizer()
    obs = Observations(parent.analyzer,parent.codec)
    scorer = Scorer(parent.scorer,obs,directory/"scorer.json")
    file = directory/"admission-model.json"
    m = read(file)
    if (m["scorer_id"],m["a1"],m["parent_gate"])!=(scorer.model_id,scorer.a1_contract_id,parent.gate.model_id):
        raise ValueError("P182 A2/A3 kimliği uyuşmuyor")
    gate = BoundGate(Gate(parent.gate,m),scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                     model_id="P182-A2:"+digest(file))
    result = Tokenizer(scorer,gate)
    result.ranker = Ranker(parent.ranker,scorer)
    return result
