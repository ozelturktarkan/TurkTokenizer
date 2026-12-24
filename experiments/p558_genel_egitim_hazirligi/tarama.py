"""Mevcut TRAIN kayıtlarından adres ve satır dizini üret. Yeni puan veya etiket üretme."""
from collections import Counter,defaultdict
import csv
import gzip
from itertools import groupby
from experiments.p543_kontrollu_a3.dosya import read,stream,require,export,table,save,digest
from .hazirla import HERE,ROLES,arch,FLAGS,A1,ROOT,rel,prev
from .kontrol import contracts,split,protect,prior_scores,labels,check_block,auxiliary,role_of

KNOWN={"unique","multiple"}
GAPS={"empty","root_gap","pos_gap","path_gap"}
A3=("address","role","example","row_start","row_stop","origin","scope","protected","draft_fit")
A2=("address","role","status","protected","stage")


def sid(record):
    return record["address"].rsplit("/",1)[0]


def matrix_for_sentence(cursor,sid,batch):
    wanted={j for j,w in enumerate(batch) if w["metadata"]}
    group=[(next(cursor)) for _ in range(len(wanted))]
    require({v["token"] for v in group}==wanted and all(v["id"]==sid for v in group),sid+" matris hizası")
    return group


def inner(ref,v,role,scores,blocked):
    require(ref["role"]==role and ref["document"]==v["document"] and ref["gold"]==v["gold_key"]
            and ref["raw"]==v["raw"],ref["address"]+" kayıtlı iç karar")
    for k in ("A","B"):
        require(ref[k] in v["keys"] and int(ref["hit_"+k])==int(ref[k]==ref["gold"]),ref["address"]+" "+k)
    groups=["all","protected" if blocked else "screened"]
    groups.extend(k for k in ("new_surface","new_root") if ref[k]=="1")
    a,b=int(ref["hit_A"]),int(ref["hit_B"])
    for kind in groups:
        q=scores[role,kind]
        q.update(n=1,A=a,B=b,gain=int(b>a),loss=int(a>b))


def gate_stage(role,hold,status):
    if role not in arch.ROLES:
        return "unused"
    if hold:
        return "regression"
    if status not in KNOWN|GAPS:
        return "unknown"
    return role


def scan(out,tick,lock,tag):
    plan=read(HERE/"plan.json")
    required=contracts(plan,lock)
    sentences=split(out)
    targets,blocked=protect(sentences,required)
    history=prior_scores()
    helper=auxiliary(out,sentences,blocked)
    data=labels(arch.NATIVE,"matrix-split",210096,944360)
    tick("P21 matris sırası, 576 yardımcı kayıt ve koruma adresleri")
    counts={k:Counter() for k in ROLES}
    kinds=Counter()
    docs=defaultdict(set)
    guards=[]
    scores=defaultdict(Counter)
    meta=iter(stream(arch.NATIVE/"example-metadata.jsonl.gz"))
    records=groupby(stream(arch.LEDGER),sid)
    joined=zip(sentences.values(),records,stream(arch.RUN/"izler.jsonl.gz"),strict=True)
    index=0
    with (gzip.open(out/"a3_dizin.tsv.gz","wt",encoding="utf8",newline="") as m,
          gzip.open(out/"a2_havuz.tsv.gz","wt",encoding="utf8",newline="") as g):
        m3=csv.writer(m,delimiter="\t",lineterminator="\n")
        g2=csv.writer(g,delimiter="\t",lineterminator="\n")
        m3.writerow(A3)
        g2.writerow(A2)
        for n,(s,(key,refs),trace) in enumerate(joined,1):
            role=role_of(s)
            require(key==s["id"] and trace[:3]==[key,s["document"],s["signature"]],key)
            c=counts[role]
            docs[role].add(s["document"])
            guard=key in blocked
            c.update(sentences=1,reserved_sentences=int(guard))
            batch=list(refs)
            for i,(w,t) in enumerate(zip(batch,trace[3],strict=True)):
                addr=f"{key}/{i}"
                require(w["address"]==addr and all(w[f]==s[f] for f in ("document","signature","role","group")),addr)
                c["tokens"]+=1
                in_scope=isinstance(t,list)
                status=w["status"]
                if addr in targets:
                    require(guard,addr)
                    guards.append(dict(address=addr,role=role,sets=",".join(sorted(targets[addr])),
                          in_scope=int(in_scope),matrix=int(w["metadata"]),original_fit=int(role=="ranker_fit" and w["metadata"]),
                          draft_fit=0,draft_calibration=0))
                if not in_scope:
                    c["held"]+=int(t=="kontrol")
                    continue
                require(len(t)==5 and w["complete"] and t[2]==w["candidates"]>0,addr+" P542 kapsamı")
                kind="present" if status in KNOWN else "gap" if status in GAPS else "outside"
                kinds[role,status,kind]+=1
                stage=gate_stage(role,guard,status)
                c.update(eligible=1)
                c[kind]+=1
                c["stage_"+stage]+=1
                g2.writerow((addr,role,status,int(guard),stage))
            # P21 matris sırası 68 cümlede yüzey sırasından farklı. Hiçbir satırı yeniden sıralama.
            for v in matrix_for_sentence(meta,key,batch):
                i=v["token"]
                w=batch[i]
                addr=w["address"]
                require(v["document"]==s["document"] and v["context_signature"]==s["signature"]
                        and v["inner_group"]==s["group"] and v["gold_key"]==w["gold_key"] and
                        v["unit"]==w["unit"] and v["label_origin"]==w["origin"],addr+" P21 örneği")
                lo,hi=check_block(data,index,v)
                visible=isinstance(trace[3][i],list)
                learn=role=="ranker_fit" and not guard
                if role in arch.ROLES:
                    inner(history.pop(addr),v,role,scores,guard)
                m3.writerow((addr,role,index,lo,hi,w["origin"],int(visible),int(guard),int(learn)))
                c.update(examples=1,rows=hi-lo,projected=int(w["origin"]=="PROJECTED_WORD"),
                         aligned=int(visible),aligned_rows=(hi-lo)*int(visible),
                         draft_fit=int(learn),draft_rows=(hi-lo)*int(learn),
                         protected_examples=int(guard))
                index+=1
            if n%5000==0 or n==27512:
                tick(f"TRAIN · {n} cümle · {index} P21 örneği")
    require(next(meta,None) is None and index==210096 and not history,"Matris ve P543 kapsamı")
    require(len(guards)==len(targets) and {w["address"] for w in guards}==targets.keys(),"Tüm koruma adresleri")
    export(out/"korumalar.tsv",guards)
    for role,c in counts.items():
        c["documents"]=len(docs[role])
    counts['ranker_fit']['helper']=helper
    return summarize(out,counts,kinds,scores,plan,tag,len(guards),len(blocked))


def summarize(out,counts,kinds,scores,plan,tag,protected,blocked):
    previous=table(arch.RUN/"roller.tsv")
    rows=[]
    for r in previous:
        role=r["role"]
        c=counts[role]
        for k,v in r.items():
            if k!="role":
                require(c[k]==int(v)==plan["roles"][role][k],(role,k,c[k],v))
        rows.append(dict(role=role,documents=c["documents"],sentences=c["sentences"],eligible=c["eligible"],
            present=c["present"],gap=c["gap"],outside=c["outside"],examples=c["examples"],rows=c["rows"],
            aligned=c["aligned"],projected=c["projected"],reserved_sentences=c["reserved_sentences"],
            protected_examples=c["protected_examples"],draft_fit=c["draft_fit"],draft_rows=c["draft_rows"],
            gate_pool=c["stage_"+role] if role in arch.ROLES else 0,
            gate_regression=c["stage_regression"],gate_unknown=c["stage_unknown"]))
    require(len(rows)==len(ROLES) and {r["role"] for r in rows}==set(ROLES),"5 rol")
    export(out/"roller.tsv",rows)
    totals=sum(counts.values(),Counter())
    require([totals[k] for k in ("tokens","eligible","present","gap","outside","examples","rows")]==
            [364498,295907,287389,8050,468,210096,944360],"TRAIN kapsamı")
    export(out/"aday_kapsami.tsv",[dict(role=role,status=state,kind=kind,n=v)
           for (role,state,kind),v in sorted(kinds.items())])
    results=[]
    for role in arch.ROLES:
        for name in ("all","new_surface","new_root","protected","screened"):
            c=scores[role,name]
            require(c["B"]-c["A"]==c["gain"]-c["loss"],(role,name))
            results.append(dict(role=role,group=name,n=c["n"],A=c["A"],B=c["B"],gain=c["gain"],loss=c["loss"]))
        require(scores[role,"all"]["n"]==counts[role]["examples"]==
                scores[role,"protected"]["n"]+scores[role,"screened"]["n"],role)
    assessment=scores["assessment","all"]
    require([assessment[k] for k in ("n","A","B","gain","loss")]==[7053,6790,6794,5,1],"P543 iç referans")
    export(out/"ic_referans.tsv",results)
    f=counts["ranker_fit"]
    ready=all(counts[k]["stage_"+k]>0 for k in arch.ROLES) and f["draft_fit"]>0
    draft=dict(phase="P558",preparation=tag,a1_contract_id=A1,components=plan["components"],
        historical_model_only=True,screening=plan["control_rule"],features_from=["words","index","keys"],
        forbidden_features=["address","role","group","gold_key","status","protected","past_decision","draft_fit"],
        a3=dict(historical_examples=f["examples"],natural=f["draft_fit"],candidate_rows=f["draft_rows"],
            helper_reference=576,helper_draft=f["helper"],helper_policy="separate_filtered_by_folded_content",
            metadata=rel(arch.NATIVE/"example-metadata.jsonl.gz"),matrix=rel(arch.NATIVE/"matrix-split.npz"),
            labels=rel(arch.NATIVE/"training-labels.npz"),model_id=None,paired_baseline_refit_required=True),
        a2=dict(model_id=None,bound_scorer_id=None,reuse_gate=False,requires_new_scores=True,
            pools={k:counts[k]["stage_"+k] for k in arch.ROLES},candidate_absence_is_selector_error=False,
            policy="fit -> threshold -> assessment. Recheck actual outputs and label eligibility before fit."),
        metrics=plan["metrics"],order=plan["training_order"],policy=plan["policy"],
        files={k:digest(out/k) for k in ("a3_dizin.tsv.gz","a2_havuz.tsv.gz","korumalar.tsv","yardimci_576.tsv")},
        **FLAGS)
    save(out/"egitim_taslagi.json",draft)
    return dict(phase="P558",preparation=tag,components=plan["components"],roles=rows,
        counts=dict(totals),protected=protected,blocked_sentences=blocked,inner=results,
        nonempty_pools=ready,replay=read(prev.HERE/"kosu_incelemesi.json")["replay"],**FLAGS)
