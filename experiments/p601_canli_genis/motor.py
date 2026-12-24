"""P571 tabanında, mevcut adaylara uygulanan puansız P597 geniş bağlam seçimi."""
from copy import deepcopy
from pathlib import Path
from a23.runtime import BoundGate
from name_safety_p11s import annotate
from candidates_p21 import encodable, encode_path
from context_p21 import prepare_text
from pipeline_p21 import propose, emit
from experiments.p543_kontrollu_a3.dosya import read, require, digest
from experiments.p571_ortak_motor import motor as base
from .zincir import select, p597

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def baseline(plan,components,thresholds,layers,freq,pool,codec):
    """P571 politikasının ara P567 rakiplerini aynı geçişte tut."""
    pred = {}
    for arm,(ranker,gate) in components.items():
        proposals = propose(plan,ranker,pool,codec)
        ids,spans = emit(plan,proposals,gate,codec)
        base.verify_emission(plan.text,ids,spans,codec)
        rows = base.flatten(plan,proposals,spans,pool,codec)
        pred[arm] = dict(spans=rows)
        if arm=="P185":
            primary,original = proposals,spans
        else:
            threshold = thresholds[arm]
            for s in rows:
                require((s["route"]=="MORPH")==(s["prob"] is not None and threshold is not None
                        and s["prob"]>=threshold),arm+" · P562 eşiği")
    text = plan.text
    initial = pred["P185"]["spans"]
    physical = base.Physical(pool,codec)
    actions = base.p564.sentence(text,pred,freq)
    prior = base.p565.sentence(text,initial,actions)
    past = base.p566.sentence(text,initial,prior,freq["words"])
    rivals = base.p567.sentence(text,pred,past,freq["words"],physical)
    final = base.p568.sentence(text,pred,past,rivals,codec)
    routes = {}
    for j,d in final.items():
        i = int(j)
        actual = base.p568.output(pred,i,past[j],rivals[j],d)
        s = initial[i]
        require(actual["chosen"]==s["chosen"] and actual["chosen_ids"]==s["chosen_ids"],
                "P571 öneri kimliği")
        if s["route"]!=actual["route"]:
            require(s["boundary"] and s["complete"] and s["chosen_ids"] and s["chosen"] in s["keys"],
                    "P571 sınır ve aday")
            if actual["route"]=="MORPH":
                require(s["reason"]=="P180_BPE" and s["chosen_ids"]==actual["ids"],"P571 kabul yetkisi")
        routes[i] = actual
    gate = base.SentenceGate(original,routes,layers)
    ids,spans = emit(plan,primary,gate,codec)
    require(next(gate.rows,None) is None,"P571 eksik karar")
    base.verify_emission(text,ids,spans,codec)
    rows = base.flatten(plan,primary,spans,pool,codec)
    for i,s in enumerate(rows):
        wanted = routes.get(i,initial[i])
        require(all(s[k]==wanted[k] for k in ("chosen","chosen_ids","ids","route")),"P571 rota")
    return primary,spans,rows,rivals,physical


def physical_path(raw,paths,key,ids,codec):
    """P21'in aynı kanonik anahtardaki kodlanabilir temsilci sırasını koru."""
    candidates = [p for p in paths if p["key"]==key and encodable(p,codec)]
    require(candidates,"P601 · kodlanabilir temsilci yok")
    path = max(candidates,key=lambda p:p597.preference(p.get("parts",[])))
    require(list(map(int,encode_path(path,codec,raw)))==ids and codec.decode(ids)==raw,
            "P601 · temsilci ve dizi uyuşmazlığı")
    return path


class RuleAdmission:
    """Bağlam seçicisinin tek önerisine ikili karar. Öğrenilmiş güven puanı yok."""
    def decide(self,raw,decision,search_complete,can_encode):
        cue = decision["context_evidence"]
        ok = (cue["previous_route"]=="MORPH" and cue["selected_key"]==decision["path"]["key"]
              and bool(cue["steps"]) and decision["path"]["key"]!=cue["previous_key"])
        return dict(accepted=ok,reason="P601_RULE_ACCEPT" if ok else "P601_NO_CHANGE",
                    risk_score=None,calibrated_probability=None)


class FixedAdmissions:
    """Yolun belirlenmesinden sonra emit yalnız bu yolun kabul kararını okur."""
    def __init__(self,proposals,spans,admissions):
        self.rows = iter((spans[i]["raw"],proposals[i]["decision"],admissions[i]) for i in sorted(proposals))

    def decide(self,raw,decision,search_complete,can_encode):
        token,expected,admission = next(self.rows)
        require(raw==token and decision is expected,"P601 · karar sırası")
        return admission


def bind(plan,primary,spans,rows,chosen,changes,pool,codec,gate):
    proposals = dict(primary)
    admissions = {i:spans[i]["admission"] for i in primary}
    applied = {}
    veto = {}
    for i,(s,t) in enumerate(zip(rows,chosen,strict=True)):
        if (s["chosen"],s["ids"])==(t["chosen"],t["ids"]):
            continue
        j = str(i)
        p = primary[i]
        require(j in changes and s["route"]==t["route"]=="MORPH" and t["chosen"] in s["keys"]
                and p["boundary"]["allowed"] and p["search_complete"],j+" · öneri sınırı")
        raw = spans[i]["raw"]
        paths = pool.candidates(raw)["paths"]
        path = physical_path(raw,paths,t["chosen"],t["ids"],codec)
        cue = dict(steps=changes[j],previous_route=s["route"],previous_key=s["chosen"],
                   selected_key=path["key"],same_ids=s["ids"]==t["ids"])
        decision = annotate(raw,dict(path=path,score=None,margin=None,model_probability=None,
                            calibrated_probability=None,candidate_paths=len(s["keys"]),
                            context_evidence=cue),paths,codec)
        admission = gate.decide(raw,decision,p["search_complete"],encodable(path,codec))
        if not admission["accepted"]:
            # Mevcut kabul güvenli kaldığında veto edilen yeni adaya geçme.
            veto[j] = dict(key=path["key"],reason=admission["reason"])
            continue
        proposals[i] = dict(p,decision=decision,encodable=True)
        admissions[i] = admission
        applied[j] = cue
    frozen = FixedAdmissions(proposals,spans,admissions)
    ids,output = emit(plan,proposals,frozen,codec)
    require(next(frozen.rows,None) is None,"P601 · eksik kapı kararı")
    base.verify_emission(plan.text,ids,output,codec)
    result = base.flatten(plan,proposals,output,pool,codec)
    for i,(s,t) in enumerate(zip(rows,result,strict=True)):
        desired = chosen[i] if str(i) in applied else s
        require(all(t[k]==s[k] for k in ("route","start","end","keys","physical_order","boundary","complete"))
                and all(t[k]==desired[k] for k in ("ids","chosen","chosen_ids")),"P601 · son fiziksel yol")
        if str(i) in applied:
            require(t["prob"] is None and t["risk"] is None,"P601 · önceki güven puanı")
    return ids,output,result,applied,veto


class Engine(base.Engine):
    def __init__(self):
        spec = read(HERE/"motor.json")
        require(spec["phase"]=="P601" and spec["base"]=="P597/genis","P601 motor sürümü")
        for name,value in spec["files"].items():
            require(digest(ROOT/name)==value,name)
        super().__init__()
        require(self.models==spec["models"] and self.a1_contract_id==spec["a1_contract_id"],
                "P601 · model ve A1 bağları")
        self.baseline_layers = dict(self.layers)
        self.layers = dict(self.layers,selector=spec["selector"],rule_gate=spec["gate"])
        self.rule_gate = BoundGate(RuleAdmission(),scorer_id=spec["selector"],
                                   a1_contract_id=self.a1_contract_id,model_id=spec["gate"])

    def inspect_sentence(self,text):
        with self._lock:
            plan = prepare_text(text)
            pool = base.CandidatePool(self.analyzer)
            primary,spans,rows,rivals,physical = baseline(
                plan,self.components,self.thresholds,self.baseline_layers,self.freq,pool,self.codec)
            chosen,changes,options = select(plan,rows,rivals,physical,self.freq["words"])
            ids,output,live,applied,veto = bind(plan,primary,spans,rows,chosen,changes,pool,self.codec,self.rule_gate)
            result = dict(raw=text,input_ids=ids,spans=output,tokenizer_version="P601-P597-genis",
                          layers=dict(self.layers),production_selected=False,release_channel="experiment",
                          lossless=True,components=deepcopy(self.models))
            candidates = {j:{x["key"]:x["paths"] for x in row["choices"]} for j,row in options.items()}
            return result,dict(spans=live,baseline=rows,steps=changes,applied=applied,veto=veto,
                               candidates=candidates,slots=len(primary))
