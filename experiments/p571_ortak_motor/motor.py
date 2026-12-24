"""Ham metinden çalışan P185 seçicisi ve P564–P568 kabul kuralları."""
from copy import deepcopy
from pathlib import Path
from threading import RLock
from a23.runtime import BoundGate,checked_ranker
from context_p21 import MORPH_KINDS,prepare_text
from pipeline_p21 import propose,emit
from candidates_p21 import encode_path,encodable
from stable_p21 import verify_lock
from experiments.p543_kontrollu_a3.dosya import digest,read,require
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p564_kabul_ve_ret import izler as p564
from experiments.p565_baglam_kaniti import izler as p565
from experiments.p566_turemis_tamlayan import izler as p566
from experiments.p567_dort_grup_kabul import izler as p567
from experiments.p568_ikileme_ve_ozel_ad import izler as p568

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ARMS=("P185","A","B")
LIMIT=345127

class CandidatePool:
    """Bir çağrı için ortak fiziksel yollar. Her sıralayıcı kendi kopyasını alır."""
    def __init__(self,provider):
        self.provider=provider
        self.rows={}
        self.order={}

    def candidates(self,raw):
        if raw not in self.rows:
            record=self.provider.candidates(raw)
            self.rows[raw]=record
            self.order[raw]=sha([(p["key"],p["parts"]) for p in record["paths"]])
        r=self.rows[raw]
        return dict(paths=deepcopy(r["paths"]),search_complete=r["search_complete"])

class Physical(p567.Physical):
    def __init__(self,pool,codec):
        self.engine=pool
        self.codec=codec
        self.cache={}

def flatten(plan,proposals,spans,pool,codec):
    rows=[]
    for i,(u,s) in enumerate(zip(plan.units,spans,strict=True)):
        p=proposals.get(i)
        d=s["proposal"]
        path=d["path"] if d else None
        raw=s["raw"]
        require((u.start,u.end,plan.text[u.start:u.end])==(s["start"],s["end"],raw)
                and (p is not None)==(u.kind in MORPH_KINDS),"P571 birim sınırı")
        physical=list(map(int,encode_path(path,codec,raw))) if path and encodable(path,codec) else None
        ids=list(map(int,s["input_ids"]))
        keys=p["candidate_keys"] if p else []
        require(not path or path["key"] in keys,"P571 kanonik yol")
        admission=s["admission"] or {}
        require((s["route"]=="MORPH")==bool(s["accepted_path"])==bool(admission.get("accepted")),
                "P571 kabul ve gösterim")
        if s["route"]=="MORPH":
            require(p["boundary"]["allowed"] and p["search_complete"] and s["accepted_path"]==path
                    and physical==ids and ids,"P571 morfolojik kimlik")
        else:
            lo,hi=codec.ranges["bpe"]
            require(s["route"]=="BPE" and all(lo<=v<hi for v in ids),"P571 BPE aralığı")
        rows.append(dict(start=u.start,end=u.end,kind=u.kind,route=s["route"],ids=ids,
            chosen=path["key"] if path else None,chosen_ids=physical,reason=s["reason"],
            prob=admission.get("calibrated_probability"),risk=admission.get("risk_score"),keys=keys,
            complete=p["search_complete"] if p else None,boundary=p["boundary"]["allowed"] if p else None,
            physical_order=pool.order[raw] if p else None))
    return rows

def fingerprint(spans):
    return sha([{k:v for k,v in s.items() if k not in ("prob","risk")} for s in spans])

def policy(text,pred,freq,physical):
    base=pred["P185"]["spans"]
    actions=p564.sentence(text,pred,freq)
    prior=p565.sentence(text,base,actions)
    past=p566.sentence(text,base,prior,freq["words"])
    last=p567.sentence(text,pred,past,freq["words"],physical)
    final=p568.sentence(text,pred,past,last,physical.codec)
    routes={}
    stages={}
    for j,d in final.items():
        i=int(j)
        actual=p568.output(pred,i,past[j],last[j],d)
        s=base[i]
        require(actual["chosen"]==s["chosen"] and actual["chosen_ids"]==s["chosen_ids"],
                "P571 A3 seçimi değişti")
        if s["route"]!=actual["route"]:
            require(s["boundary"] and s["complete"] and s["chosen_ids"] and s["chosen"] in s["keys"],
                    "P571 kararsız sınır")
            if actual["route"]=="MORPH":
                require(s["reason"]=="P180_BPE" and s["chosen_ids"]==actual["ids"],"P571 kabul yetkisi")
        routes[i]=actual
        stages[i]=dict(routes=[s["route"],actions[j]["baglam"],prior[j]["route"],past[j]["route"],
                                last[j]["route"],d["route"]],
                       reasons=[s["reason"],actions[j]["why"],prior[j]["reason"],past[j]["reason"],
                                last[j]["reason"],d["reason"]])
    return routes,stages

class Admission:
    """Yalnız önceden seçilmiş yolu kabul et veya BPE kullan."""
    def __init__(self,key,accept):
        self.key=key
        self.accept=accept

    def decide(self,raw,decision,search_complete,can_encode):
        require(decision["path"]["key"]==self.key,"P571 yabancı yol")
        return dict(accepted=self.accept,reason="P571_P568_ADMIT" if self.accept else "P571_P568_BPE",
                    risk_score=None,calibrated_probability=None)

class SentenceGate:
    """emit çağrılarını aynı cümlenin P185 önerileriyle sırayla eşleştir."""
    def __init__(self,spans,routes,layers):
        self.spans=spans
        self.rows=iter(sorted(routes.items()))
        self.layers=layers

    def decide(self,raw,decision,search_complete,can_encode):
        i,r=next(self.rows)
        old=self.spans[i]
        require(old["raw"]==raw and old["proposal"] is decision and
                (decision["path"]["key"] if decision else None)==r["chosen"],"P571 kapı sırası")
        if old["route"]==r["route"]:
            return old["admission"]
        gate=BoundGate(Admission(r["chosen"],r["route"]=="MORPH"),scorer_id=self.layers["a3"],
                       a1_contract_id=self.layers["a1"],model_id=self.layers["a2"])
        return gate.decide(raw,decision,search_complete,can_encode)

def verify_emission(raw,ids,spans,codec):
    start=pos=0
    for s in spans:
        end=s["id_end"]
        require(s["id_start"]==pos and s["start"]==start and s["end"]>start and
                raw[start:s["end"]]==s["raw"] and ids[pos:end]==s["input_ids"],"P571 çıkış aralığı")
        start,pos=s["end"],end
    require(pos==len(ids) and start==len(raw) and all(0<=v<LIMIT for v in ids)
            and codec.decode(ids)==raw,"P571 kayıpsız geri çözüm")

class Engine:
    def __init__(self):
        from experiments.p185_plural_owner.model import tokenizer
        from experiments.p562_iki_a2_kalibrasyon.kalibrasyon import load_pair
        spec=read(HERE/"motor.json")
        require(spec["phase"]=="P571" and spec["arms"]==list(ARMS),"P571 sürümü")
        for k,v in spec["files"].items():
            require(digest(ROOT/k)==v,k)
        lock=verify_lock()
        self.a1_contract_id=lock["a1_contract_id"]
        rt=tokenizer()
        self.codec=rt.codec
        self.analyzer=rt.analyzer
        require(len(self.codec.entries)==LIMIT and self.analyzer.manifest()==lock["native_manifest"],
                "P571 P21 sözleşmesi")
        self.components={"P185":(rt.ranker,rt.gate)}
        self.models=spec["models"]
        self.thresholds=spec["thresholds"]
        for arm in ARMS:
            if arm=="P185":
                scorer,gate=rt.scorer,rt.gate
            else:
                scorer,gate=load_pair(ROOT/spec["pairs"],arm)
                self.components[arm]=(checked_ranker(scorer),gate)
            require(self.a1_contract_id==scorer.a1_contract_id==gate.a1_contract_id and
                    gate.scorer_id==scorer.model_id and
                    dict(a1=self.a1_contract_id,a3=scorer.model_id,a2=gate.model_id)==self.models[arm],
                    arm+" model bağı")
        self.freq=read(ROOT/spec["frequency"])
        require(self.freq["scope"]=="P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL" and
                not self.freq["authored_counts"],"P21 doğal sıklıkları")
        self.layers=dict(self.models["P185"],a2="P571:"+digest(HERE/"motor.json"))
        self._lock=RLock()

    def decode(self,ids):
        return self.codec.decode(ids)

    def encode(self,text):
        return self.analyze_sentence(text)["input_ids"]

    def analyze_sentence(self,text):
        return self.inspect_sentence(text)[0]

    def inspect_sentence(self,text):
        with self._lock:
            plan=prepare_text(text)
            pool=CandidatePool(self.analyzer)
            pred={}
            for arm,(ranker,gate) in self.components.items():
                proposals=propose(plan,ranker,pool,self.codec)
                ids,spans=emit(plan,proposals,gate,self.codec)
                verify_emission(text,ids,spans,self.codec)
                rows=flatten(plan,proposals,spans,pool,self.codec)
                if arm=="P185":
                    original,primary=spans,proposals
                else:
                    threshold=self.thresholds[arm]
                    for s in rows:
                        require((s["route"]=="MORPH")==(s["prob"] is not None and threshold is not None and
                                s["prob"]>=threshold),arm+" P562 eşiği")
                pred[arm]=dict(spans=rows)
            routes,stages=policy(text,pred,self.freq,Physical(pool,self.codec))
            gate=SentenceGate(original,routes,self.layers)
            ids,spans=emit(plan,primary,gate,self.codec)
            require(next(gate.rows,None) is None,"P571 eksik kapı kararı")
            verify_emission(text,ids,spans,self.codec)
            final=flatten(plan,primary,spans,pool,self.codec)
            for i,s in enumerate(final):
                v=routes.get(i,pred["P185"]["spans"][i])
                require(all(s[k]==v[k] for k in ("chosen","chosen_ids","ids","route")),"P571 çıktı yolu")
                if i in stages:
                    spans[i]["p571"]=stages[i]
            result=dict(raw=text,input_ids=ids,spans=spans,tokenizer_version="P571-P185-P568",
                        layers=dict(self.layers),production_selected=False,release_channel="experiment",
                        lossless=True,components=deepcopy(self.models))
            return result,dict(spans=final,arms={k:fingerprint(v["spans"]) for k,v in pred.items()},
                               stages={str(i):v for i,v in stages.items()})
