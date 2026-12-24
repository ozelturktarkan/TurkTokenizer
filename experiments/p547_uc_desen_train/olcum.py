"""Kaynak etiketlerini ancak iki öneri geçişi kapandıktan sonra aç."""
from collections import Counter,defaultdict
from itertools import groupby,chain
import json
from experiments.p543_kontrollu_a3.dosya import atomic
from experiments.p545_p185_kabul_denetimi.incele import write_table
from .hazirla import (read,table,require,digest,stream,save,HERE,RUN,P545,OLD,FLAGS,PARTS,OUTPUTS,
                      RULES,LEDGER,FOCUS,HIST,PANELS)
from .tarama import verify_trace
from .bag import path
from .tani import focus_rows,markdown

TRAIN_FIELDS="address document role raw context kind result new_root both_new base_root other_root reason before after reference ids_before ids_after id_change evidence facts".split()
KNOWN={"unique","multiple"}
GAPS={"empty","root_gap","pos_gap","path_gap"}


def compare_keys(a,b,gold,state):
    if state not in KNOWN:
        return "gap" if state in GAPS else "outside"
    if a==gold:
        return "kept" if b==gold else "loss"
    return "gain" if b==gold else "other" if a!=b else "miss"


def add(counts,result,changed):
    counts["n"]+=1
    counts[result]+=1
    counts["changed"]+=int(changed)


def total(c):
    keys="n changed kept loss gain other miss gap outside".split()
    p={k:c[k] for k in keys}
    p.update(before=c["kept"]+c["loss"],after=c["kept"]+c["gain"],present=c["n"]-c["gap"]-c["outside"])
    require(c["n"]==sum(c[k]for k in keys[2:]) and p["after"]-p["before"]==p["gain"]-p["loss"],"Geçiş toplamı")
    return p


def evaluate_panel(out):
    incoming=read(out/"panel.json")
    old=table(RUN/"karsilastirma_515.tsv")
    base=read(P545/"p185.json")
    before=read(RUN/"oneriler.json")
    require(len(old)==515 and {w["address"]for w in old}==base.keys()==incoming.keys()==before.keys(),"Panel adresleri")
    rows=[]
    for w in old:
        k=w["address"]
        d=incoming[k]["decision"]
        ids=d["ids"]
        a,b,c=d["base"],w["proposed_P546"],d["selected"]
        prev_ids=json.loads(w["ids_P546"])
        gold=w["reference"]
        variants={x["key"]:x["ids"]for x in base[k]["candidates"]}
        require(a==w["selected_P185"]==base[k]["chosen"] and d["before_ids"]==base[k]["ids"] and
                ids in variants[c] and b==before[k]["selected"] and prev_ids==before[k]["ids"]
                and d["facts"]==before[k]["facts"],k+" P546 bağlamı ve adayları")
        def hit(key,seq):
            return key==gold and (w["panel"]=="DEV" or seq==json.loads(w["web_reference_ids"]))
        prior=hit(b,prev_ids)
        ok=hit(c,ids)
        require(prior==(w["after"]=="True"),k+" P546 eşleşmesi")
        outcome=("loss" if prior and not ok else "kept" if prior else "gain" if ok
                 else "other" if b!=c else "miss")
        rows.append(dict(panel=w["panel"],address=k,raw=w["raw"],context=w["context"],kind=d["kind"],
              subset=w["subset"],near=w["near"]=="True",reason=d["reason"],result=outcome,
              P185=a,P546=b,P547=c,reference=gold,ids_P185=d["before_ids"],ids_P546=prev_ids,ids_P547=ids,
              prior_match=prior,match=ok,prior_changed=c!=b,prior_ids_changed=prev_ids!=ids,
              base_changed=c!=a,base_ids_changed=d["before_ids"]!=ids))
    def panel_totals(part):
        def num(key):return sum(r[key]for r in part)
        return dict(n=len(part),before=num("prior_match"),after=num("match"),
              protected=sum(r["prior_match"] and r["match"] for r in part),
              exact_preserved=sum(r["prior_match"] and not r["prior_changed"] and not r["prior_ids_changed"] for r in part),
              losses=sum(r["result"]=="loss"for r in part),gains=sum(r["result"]=="gain"for r in part),
              other=sum(r["result"]=="other"for r in part),changed=num("prior_changed"),
              id_change=num("prior_ids_changed"),vs185=num("base_changed"),ids_vs185=num("base_ids_changed"))
    sections={"all":rows,"near":[w for w in rows if w["near"]],"original":[w for w in rows if w["subset"]=="protected"],
              "five":[w for w in rows if w["subset"]=="reachable" and w["prior_match"]],
              "absent":[w for w in rows if w["subset"]=="absent"]}
    sections.update({panel:[w for w in rows if w["panel"]==panel] for panel in PANELS})
    stats={k:panel_totals(v) for k,v in sections.items()}
    require([stats[k]["n"] for k in ("all","original","five","near","absent","DEV","P225")]==[515,484,5,25,15,412,103]
            and [stats[k]["before"]for k in ("all","DEV","P225")]==[489,390,99],"P546 tabanı")
    write_table(out/"panel_515.tsv",rows,list(rows[0]))
    focus=focus_rows(incoming,rows)
    save(out/"uc_ornek.json",focus)
    atomic(out/"UC-ORNEK.md",markdown(focus))
    return stats,{k:v["finding"] for k,v in focus.items()}


def evaluate_train(out,tick):
    roots={path(c["key"]).root for w in read(P545/"p185.json").values()for c in w["candidates"]}
    allrows,exposed=Counter(),Counter()
    roles=defaultdict(Counter)
    by={k:Counter()for k in RULES}
    fresh={k:Counter()for k in RULES}
    docs=defaultdict(set)
    seen=defaultdict(set)
    cases=[]
    token_count=0
    written=chain.from_iterable(stream(out/name)for name in PARTS)
    ledger=groupby(stream(LEDGER),key=lambda w:w["address"].rsplit("/",1)[0])
    traces=stream(HIST/"izler.jsonl.gz")
    sources=zip(written,ledger,traces,strict=True)
    for n,((sid,document,records),(label,refs),trace) in enumerate(sources,1):
        batch=list(refs)
        token_count+=len(batch)
        require(label==sid==trace[0] and document==trace[1] and len(trace[3])==len(batch) and
                [r[0]for r in records]==[i for i,t in enumerate(trace[3])if isinstance(t,list)],sid+" TRAIN adresleri")
        for i,a,d in records:
            ref=batch[i]
            code=f"{sid}/{i}"
            require(ref["address"]==code and ref["signature"]==trace[2] and ref["document"]==document
                    and ref["complete"] and ref["candidates"]==trace[3][i][2],code+" P435")
            state=ref["status"]
            gold=ref["gold_key"]
            role=ref["role"] if ref["group"]!=-1 else "excluded"
            b=d["selected"] if d else a
            result=compare_keys(a,b,gold,state)
            changed=a!=b
            add(allrows,result,changed)
            add(roles[role],result,changed)
            if not d:
                continue
            kind=d["kind"]
            require(d["base"]==a and kind in RULES and d["links"] and all(x["kind"]==kind for x in d["links"]),code)
            if changed:
                require(d["reason"]=="unique" and b==d["proposal"] and d["variants"][b]==[d["ids"]]
                        and d["before_ids"] and any(t["key"]==b and t["offer"] for t in d["links"]),code+" fiziksel yol")
            add(exposed,result,changed)
            add(by[kind],result,changed)
            r=path(a).root
            r2=path(b).root
            new=r not in roots
            docs[kind].add(document)
            seen[kind].add(r)
            if new:
                add(fresh[kind],result,changed)
            context=" ".join(("["+w["raw"]+"]") if j==i else w["raw"]
                          for j,w in enumerate(batch) if i-6<=j<=i+9)
            cases.append(dict(address=code,document=document,role=role,raw=ref["raw"],context=context,
                kind=kind,result=result,new_root=new,both_new=new and r2 not in roots,base_root=r,other_root=r2,
                reason=d["reason"],before=a,after=b,reference=gold,ids_before=d["before_ids"],ids_after=d["ids"],
                id_change=d["ids"]!=d["before_ids"],evidence=" | ".join(dict.fromkeys(v["why"]for v in d["links"])),
                facts=json.dumps(d["facts"],ensure_ascii=False)))
        if n%9000==0:
            tick(f"TRAIN kaynak denetimi · {n} cümle")
    require(n==27512 and token_count==364498 and allrows["n"]==295907,"TRAIN kapsamı")
    for w in table(HIST/"roller.tsv"):
        summary=total(roles[w["role"]])
        require(all(summary[k]==int(w[col])for k,col in (("n","eligible"),("present","present"),
            ("gap","gap"),("outside","outside"))),w["role"]+" kapsamı")
    require(len(cases)==exposed["n"]==sum(c["n"]for c in by.values()) and
            exposed["changed"]==allrows["changed"],"Üç desen toplamı")
    for file,kind in (("train_karsilastirma",None),("kazanimlar","gain"),("kayiplar","loss")):
        write_table(out/(file+".tsv"),[c for c in cases if kind is None or c["result"]==kind],TRAIN_FIELDS)
    metrics={}
    for k in RULES:
        sub=[v for v in cases if v["kind"]==k]
        changed=[v for v in sub if v["before"]!=v["after"]]
        metrics[k]=dict(counts=total(by[k]),new=total(fresh[k]),roots=len(seen[k]),documents=len(docs[k]),
            new_roots=len(seen[k]-roots),new_documents=len({v["document"]for v in sub if v["new_root"]}),
            gain_roots=len({v["base_root"]for v in sub if v["result"]=="gain"}),
            gain_documents=len({v["document"]for v in sub if v["result"]=="gain"}),
            loss_documents=len({v["document"]for v in sub if v["result"]=="loss"}),
            id_changes=sum(v["id_change"]for v in changed),same_id_changes=sum(not v["id_change"]for v in changed),
            reasons=dict(Counter(v["reason"]for v in sub)))
    return dict(all=total(allrows),exposed=total(exposed),rules=metrics,root_reference_size=len(roots),
               roles={k:total(v) for k,v in roles.items()},sentences=n,tokens=token_count)


def summarize(out,tag,tick):
    verify_trace(out,tag)
    panels,findings=evaluate_panel(out)
    tick("P435 kaynakları · TRAIN kazanım, kayıp, kök ve belge sayıları")
    train=evaluate_train(out,tick)
    return dict(phase="P547",source_run=RUN.name,components=read(HERE/"plan.json")["models"],
                train=train,panels=panels,findings=findings,
                preserves_489=panels["all"]["exact_preserved"]==489,**FLAGS)


def audit(out,tag):
    rc=read(out/"receipt.json")
    checks=read(out/"kontroller.json")["checks"]
    result=read(out/"sonuclar.json")
    require(rc["phase"]==result["phase"]=="P547" and rc["preparation"]==tag and
        result["components"]==rc["components"]==read(HERE/"plan.json")["models"] and
        rc["checks"]==len(checks)==len(set(checks))==read(HERE/"preparation.json")["checks"] and
        all(rc[k]==result[k]==v for k,v in FLAGS.items()) and
        rc["outputs"]=={k:digest(out/k)for k in OUTPUTS},"P547 makbuzu")
    verify_trace(out,tag)
    panel=table(out/"panel_515.tsv")
    p=result["panels"]["all"]
    require(len(panel)==515 and {v["address"]for v in panel}==read(OLD/"girdiler.json").keys() and
            sum(v["prior_match"]=="True"for v in panel)==489 and
            sum(v["match"]=="True"for v in panel)==p["after"] and
            sum(v["prior_match"]=="True" and v["P546"]==v["P547"] and v["ids_P546"]==v["ids_P547"]
                for v in panel)==p["exact_preserved"] and set(read(out/"uc_ornek.json"))==set(FOCUS),"Panel denetimi")
    rows=table(out/"train_karsilastirma.tsv")
    train=result["train"]
    require(len({w["address"]for w in rows})==len(rows)==train["exposed"]["n"] and train["all"]["n"]==295907,
            "TRAIN denetimi")
    for name,key in (("kazanimlar","gain"),("kayiplar","loss")):
        part=[r for r in rows if r["result"]==key]
        require(part==table(out/(name+".tsv")) and len(part)==train["all"][key],name)
    for kind in RULES:
        totals=Counter()
        for w in rows:
            if w["kind"]==kind:
                add(totals,w["result"],w["before"]!=w["after"])
        require(total(totals)==train["rules"][kind]["counts"],kind+" ölçümü")
