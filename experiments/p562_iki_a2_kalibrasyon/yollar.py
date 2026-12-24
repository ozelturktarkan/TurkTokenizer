"""A2'nin karar girdisi ve çıkışı, ürünle aynı P21 öneri ve kodlama adımlarından geçer."""
import math
from time import perf_counter
from a23.runtime import checked_ranker,BoundGate
from pipeline_p21 import propose,emit
from experiments.p543_kontrollu_a3.dosya import require,read
from experiments.p561_iki_a3_9_3.ozellik import lower
from .hazirla import A1,RUN,ARMS,COUNTS,fingerprint
from .kalibrasyon import accepted,choose,score_row
from .veri import PRESENT,GAPS,tsv

class Probe:
    def decide(self,raw,decision,search_complete,can_encode):
        return dict(accepted=False,reason="ELIGIBLE",risk_score=None,calibrated_probability=None)

def eligibility(raw,p,guard):
    if not p["boundary"]["allowed"]:
        return False,p["boundary"]["reason"]
    v=guard.decide(raw,p["decision"],p["search_complete"],p["encodable"])
    return v["reason"]=="ELIGIBLE",v["reason"]

def attach(item,p,guard):
    a=item["address"]
    keys=p["candidate_keys"]
    dec=p["decision"]
    choice=dec["path"]["key"] if dec else None
    gold=item["gold"]
    require(keys==sorted(set(keys)) and len(keys)==item["candidates"] and
            (choice is None or choice in keys),a+" adaylar")
    if gold is not None:
        require((gold in keys)==(item["status"] in PRESENT),a+" P435 hedefi")
    ok,reason=eligibility(item["raw"],p,guard)
    return dict(item,decision=dec,chosen=choice,eligible=ok,reason=reason,
                correct=None if gold is None else choice==gold,
                key_hash=fingerprint(keys),path_hash=fingerprint(dec["path"]) if dec else None)

def collect(role,jobs,scorer,cache,codec,tick,gate=None):
    require(role in ("fit","threshold","assessment") and (role=="assessment")==bool(gate),"A2 aşaması")
    if gate:
        require(gate.scorer_id==scorer.model_id and gate.a1_contract_id==A1,"Çapraz A2")
    guard=BoundGate(Probe(),scorer_id=scorer.model_id,a1_contract_id=A1,model_id="P562:eligibility")
    ranker=checked_ranker(scorer)
    rows=[]
    seconds=0.
    for n,(ctx,items) in enumerate(jobs,1):
        start=perf_counter()
        proposed=propose(ctx,ranker,cache,codec)
        if gate:
            ids,spans=emit(ctx,proposed,gate,codec)
            require(len(spans)==len(ctx.units) and codec.decode(ids)==ctx.text,"Kod çözme")
        seconds+=perf_counter()-start
        for item in items:
            j=item["unit"]
            require(item["role"]==role and j in proposed,item["address"]+" öneri")
            row=attach(item,proposed[j],guard)
            if gate:
                span=spans[j]
                admission=span["admission"]
                ok=admission["accepted"]
                require(span["raw"]==item["raw"] and ok==(span["route"]=="MORPH") and
                        span["accepted_path"]==(row["decision"]["path"] if ok else None)
                        and row["eligible"]==(admission["calibrated_probability"] is not None)
                        and (row["eligible"] or row["reason"]==admission["reason"]),item["address"]+" çalışma zamanı")
                row.update(route=span["route"],reason=admission["reason"],accepted=ok,
                           ids=len(span["input_ids"]),id_hash=fingerprint(span["input_ids"]),
                           split=False,**{k:admission.get(k) for k in ("p0","p","logit","calibrated_logit")})
                del row["decision"]
            rows.append(row)
        if n%400==0 or n==len(jobs):
            tick(f"{scorer.arm} · {role} · {n}/{len(jobs)} cümle · {len(rows)} konum")
    require(len(rows)==len({v["address"] for v in rows})==sum(COUNTS[role]),role+" adresler")
    return rows,round(seconds,6)

def threshold(rows,freq,trained,rule):
    for row in rows:
        require(row["role"]=="threshold","Eşik rolü")
        if row["eligible"]:
            row.update(score_row(row["raw"],row["decision"],freq,trained))
        else:
            row.update(logit=None,calibrated_logit=None,p0=None,p=None)
    cut=choose(rows,rule)
    for row in rows:
        row["accepted"]=accepted(row["p"],cut["value"])
    return cut

def label(r):
    if r["accepted"]:
        return "belirsiz kabul" if r["correct"] is None else "doğru kabul" if r["correct"] else "yanlış kabul"
    if r["correct"] is None:
        return "belirsiz ret"
    if r["correct"]:
        return "gereksiz ret" if r["eligible"] else "sabit koruma doğruyu engelledi"
    return "eksik aday" if r["status"] in GAPS else "uyuşmazlık reddi"

def pair(rows,seen):
    reference={w["address"]:w for w in tsv(RUN/"degerlendirme.tsv.gz") if w["protected"]=="0"}
    require(len(reference)==3347,"P561 ana kesiti")
    result=[]
    for a,b in zip(rows["A"],rows["B"],strict=True):
        addr=a["address"]
        fields=("address","document","raw","signature","unit","status","gold","candidates","key_hash")
        require(all(a[k]==b[k] for k in fields),addr+" A/B adayları")
        if a["route"]==b["route"]=="BPE" or (a["accepted"] and b["accepted"] and a["chosen"]==b["chosen"]):
            require(a["id_hash"]==b["id_hash"],addr+" fiziksel kimlik")
        v=reference.get(addr)
        if v:
            require(v["gold"]==a["gold"] and v["raw"]==a["raw"] and v["A"]==a["chosen"]
                    and v["B"]==b["chosen"],addr+" P561 ilk seçim")
        fresh=lower(a["raw"]) not in seen.forms
        new_root=None
        if a["gold"]:
            fresh,out_target,out_pool=seen.flags(a["raw"],a["gold"])
            new_root=fresh and out_target and out_pool
        if v:
            require(int(v["new_surface"])==fresh and int(v["new_root"])==new_root,addr+" kök ve yazım")
        shared={k:a[k] for k in fields}
        shared.update(new_surface=fresh,new_root=new_root,p561=v["result"] if v else "")
        for arm,w in zip(ARMS,(a,b),strict=True):
            w.update(new_surface=fresh,new_root=new_root,p561=shared["p561"],label=label(w))
            for k in ("chosen","path_hash","correct","eligible","logit","calibrated_logit","p0","p","accepted",
                      "reason","route","label","ids","id_hash","split"):
                shared[arm+"_"+k]=w[k]
        shared.update(changed=(a["chosen"],a["route"])!=(b["chosen"],b["route"]))
        result.append(shared)
    require(len(result)==sum(COUNTS["assessment"]),"İç değerlendirme kapsamı")
    return result
