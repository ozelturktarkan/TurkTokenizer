"""P543 A ilk seçimini, her iki yönü ve P546/P547 koruma kayıtlarını denetle."""
from collections import Counter
import json
from experiments.p545_p185_kabul_denetimi.incele import write_table
from .hazirla import (HERE,RUN,P544,P545,P546,ROLES,FLAGS,OUTPUTS,read,table,require,digest,stream,source_rows)
from .bag import pair_for,side,TYPES
from .tarama import verify_trace
from .etiket import review


def transition(a,b,gold):
    if a==gold:
        return "kept" if b==a else "loss"
    return "gain" if b==gold else ("other" if a!=b else "miss")


def stats(rows):
    n=len(rows)
    c=Counter(r["result"]for r in rows)
    before=c["kept"]+c["loss"]
    after=c["kept"]+c["gain"]
    pairs=[r for r in rows if r["pairs"]]
    return dict(n=n,documents=len({r["document"]for r in rows}),both=sum(r["both"]for r in rows),
        paired=len(pairs),pair_count=sum(v["pairs"] for v in rows),
        first_outside=sum(v["initial_type"]=="other"for v in pairs),
        before=before,after=after,gain=c["gain"],loss=c["loss"],other=c["other"],
        changed=c["gain"]+c["loss"]+c["other"],net=after-before,
        gain_docs=len({r["document"]for r in rows if r["result"]=="gain"}),
        loss_docs=len({r["document"]for r in rows if r["result"]=="loss"}))


def breakdown(rows):
    result=dict(all=stats(rows),pairs=stats([w for w in rows if w["pairs"]]))
    for first,target in (("NOUN","ADJ"),("ADJ","NOUN")):
        block=[v for v in rows if v["initial_type"]==first]
        result[first]=dict(stats(block),opportunity=sum(w["reference_type"]==target for w in block),
            gold_elsewhere=sum(w["reference_type"]=="other"for w in block))
    result["signals"]=dict(Counter(w["signal"]for w in rows if w["pairs"]))
    return result


def inner_eval(out,obs):
    rows={}
    details=[]
    for row,old in zip(stream(P544/"izler.jsonl.gz"),source_rows(),strict=True):
        k=row["address"]
        v=obs[k]
        keys=row["keys"]
        values=row["values"]["A"]
        first=v["first"]
        selected=v["selected"]
        gold=old["gold"]
        require(k==old["address"] and k not in rows and v["role"]==old["role"] and
            v["raw"]==old["raw"] and v["doc"]==old["document"] and
            first==old["A"]==keys[row["wins"]["A"]] and gold==keys[row["target"]] and
            (first==gold)==bool(int(old["hit_A"])) and selected in keys,k+" P543 A")
        p=pair_for(first,v["pool"])
        require(first==selected or (p and selected in p),k+" ikili dışı geçiş")
        ev=v.get("evidence") or {}
        rows[k]=dict(address=k,role=v["role"],document=v["doc"],raw=v["raw"],context=v.get("context",""),
             both=v["both"],pairs=len(v["pool"]),initial_type=side(first,p),reference_type=side(gold,p),
             result=transition(first,selected,gold),signal=ev.get("group",""),why=ev.get("why",""),
             support=ev.get("support",""),head=ev.get("head",""),A=first,proposal=selected,gold=gold,
             projected=old["aligned"]!="1")
        for a,b in v["pool"]:
            x,y=values[keys.index(a)],values[keys.index(b)]
            details.append(dict(address=k,document=v["doc"],role=v["role"],raw=v["raw"],
                noun=a,adjective=b,noun_score=x,adjective_score=y,adj_minus_noun=y-x,
                pair_top=side(min(((-x,a),(-y,b)))[1],(a,b)),overall_top=side(first,(a,b)),
                reference_type=side(gold,(a,b)),proposal_type=side(selected,(a,b)),context=v["context"]))
    seq=list(rows.values())
    require(Counter(r["role"]for r in seq)==ROLES and rows.keys()==obs.keys(),"Ayrılmış roller")
    fields=list(seq[0])
    write_table(out/"iki_yon.tsv",[w for w in seq if w["both"]],fields)
    write_table(out/"degisimler.tsv",[w for w in seq if w["A"]!=w["proposal"]],fields)
    cols="address document role raw noun adjective noun_score adjective_score adj_minus_noun pair_top overall_top reference_type proposal_type context".split()
    write_table(out/"aday_ciftleri.tsv",details,cols)
    results={k:breakdown([w for w in seq if w["role"]==k])for k in ROLES}
    results["all"]=breakdown(seq)
    require(len(details)==results["all"]["all"]["pair_count"],"Çift sayısı")
    return rows,results


def panel_eval(out,obs):
    source={w["address"]:w for w in table(RUN/"panel_515.tsv")}
    prior={w["address"]:w for w in table((P546/"runs/20261223T042144430688Z")/"karsilastirma_515.tsv")}
    candidates=read(P545/"p185.json")
    require(len(source)==515 and source.keys()==obs.keys()==prior.keys()==candidates.keys(),"515 panel")
    rows=[]
    for k,w in source.items():
        r=obs[k]
        q=prior[k]
        prev=w["P547"]
        gold=w["reference"]
        oldids=json.loads(w["ids_P547"])
        selected=r["selected"]
        ids=r["ids"]
        def hit(key,seq):
            return key==gold and (w["panel"]=="DEV" or seq==json.loads(q["web_reference_ids"]))
        before=hit(prev,oldids)
        after=hit(selected,ids)
        same=selected==prev and oldids==ids
        require(r["anchor"]==prev and before==(w["match"]=="True")==(q["after"]=="True") and
                (not before or (prev==q["proposed_P546"] and oldids==json.loads(q["ids_P546"]))) and
                any(t["key"]==selected and ids in t["ids"]for t in candidates[k]["candidates"]),k+" panel")
        status=("kept" if before and after else "loss" if before else "gain" if after else
                "miss" if same else "other")
        e=r["evidence"] or {}
        rows.append(dict(address=k,panel=w["panel"],raw=w["raw"],context=w["context"],subset=w["subset"],
          near=w["near"]=="True",start=r["first"],signal=e.get("group",""),why=e.get("why",""),
          P185=w["P185"],P547=prev,proposal=selected,reference=gold,ids_before=oldids,ids_after=ids,
          cold=r["cold"],cold_ids=r["cold_ids"],cold_hit=hit(r["cold"],r["cold_ids"]),
          cold_preserved=before and r["cold"]==prev and r["cold_ids"]==oldids,
          physical_defer=r["deferred"],before=before,after=after,same=same,id_change=oldids!=ids,
          preserved=before and same,result=status))
    write_table(out/"panel_515.tsv",rows,list(rows[0]))
    groups={"all":rows,"original":[w for w in rows if w["subset"]=="protected"],
            "near":[w for w in rows if w["near"]],"absent":[w for w in rows if w["subset"]=="absent"],
            "five":[w for w in rows if w["subset"]=="reachable" and w["before"]],
            "three":[w for w in rows if w["subset"]=="reachable" and w["before"]
                     and w["P185"]!=w["P547"] and "PART_DIK" in w["P547"]]}
    groups.update({k:[w for w in rows if w["panel"]==k]for k in ("DEV","P225")})
    result={}
    for k,subset in groups.items():
        c=Counter(w["result"]for w in subset)
        result[k]=dict(n=len(subset),before=sum(w["before"]for w in subset),after=sum(w["after"]for w in subset),
            exact=sum(w["preserved"]for w in subset),cold_hits=sum(w["cold_hit"]for w in subset),
            cold_exact=sum(w["cold_preserved"]for w in subset),gain=c["gain"],loss=c["loss"],other=c["other"],
            id_change=sum(w["id_change"]for w in subset),changed=sum(not w["same"]for w in subset))
    require([result[k]["n"]for k in ("original","five","three","near","absent")]==[484,5,3,25,15]
            and [result[k]["before"]for k in ("all","DEV","P225")]==[489,390,99],"489 koruma grubu")
    return result


def summarize(out,tag,tick):
    verify_trace(out,tag)
    obs=read(out/"oneriler.json")
    rows,inner=inner_eval(out,obs["inner"])
    panel=panel_eval(out,obs["panel"])
    tick("P15 ve P435 · 403 eski kayıp ve aynı yazımlı karşıt kayıtlar")
    losses=review(out,obs["prior"],rows)
    return dict(phase="P548",source_run=RUN.name,components=read(HERE/"plan.json")["components"],
                inner=inner,panel=panel,losses=losses,preserves_489=panel["all"]["exact"]==489,
                review="agent_draft",**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    result=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P548" and proof["preparation"]==tag
        and proof["components"]==result["components"]==read(HERE/"plan.json")["components"]
        and all(proof[k]==result[k]==v for k,v in FLAGS.items()) and
        len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"]
        and proof["outputs"]=={f:digest(out/f)for f in OUTPUTS},"P548 makbuzu")
    verify_trace(out,tag)
    panel=table(out/"panel_515.tsv")
    losses=table(out/"kayip_403.tsv")
    queue=table(out/"etiket_inceleme.tsv")
    require(len(panel)==len({w["address"] for w in panel})==515 and
        sum(w["before"]=="True" for w in panel)==489 and
        sum(w["before"]=="True" and w["P547"]==w["proposal"] and w["ids_before"]==w["ids_after"]
            for w in panel)==result["panel"]["all"]["exact"],"Panel anahtarları")
    require(len(losses)==len({w["address"] for w in losses})==403 and
        sum(w["reference"]!=w["proposal"] for w in losses)==result["losses"]["repeat"] and
        len(queue)==result["losses"]["flagged"] and all(w["source_changed"]=="False"for w in losses),
        "Etiket incelemesi")
    both=table(out/"iki_yon.tsv")
    pairs=table(out/"aday_ciftleri.tsv")
    changes=table(out/"degisimler.tsv")
    require([w for w in both if w["A"]!=w["proposal"]]==changes,"Yön değişimleri")
    for role in ROLES:
        subset=[w for w in both if w["role"]==role]
        group=result["inner"][role]
        require(len(subset)==group["all"]["both"] and sum(int(w["pairs"])for w in subset)==
            sum(w["role"]==role for w in pairs)==group["all"]["pair_count"] and
            sum(w["result"]=="loss" for w in subset)==group["all"]["loss"]
            and sum(w["result"]=="gain" for w in subset)==group["all"]["gain"],role)
        for side_name in TYPES:
            require(sum(w["initial_type"]==side_name for w in subset)==group[side_name]["n"],side_name)
