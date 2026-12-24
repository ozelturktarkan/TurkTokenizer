"""Öneri makbuzundan sonra P545 referanslarıyla birebir karşılaştırma."""
from collections import Counter
import json
from experiments.p545_p185_kabul_denetimi.incele import write_table
from .hazirla import HERE,OLD,RUN,FLAGS,OUTPUTS,PANELS,require,read,digest,table
from .tarama import verify_trace

SETS={"karsilastirma_515":"all","inceleme_16":"reachable","aday_eksikleri_15":"absent",
      "koruma_484":"protected","benzer_25":"near","degisimler":"changes"}


def match(key,ids,gold,gold_ids):
    return key==gold and (gold_ids is None or gold_ids==ids)


def transition(before,after,changed):
    if before:
        return "retained" if after else "loss"
    return "gain" if after else "other_mismatch" if changed else "unchanged_mismatch"


def reference():
    labels=table(RUN/"uyusmazlik_31.tsv")+table(RUN/"koruma_484.tsv")
    index={r["address"]:r for r in labels}
    themes={r["address"]:r["group"] for r in table(OLD/"desenler_31.tsv")}
    near={r["control"] for r in table(OLD/"benzer_kontroller_25.tsv")}
    require(len(index)==len(labels)==515 and set(themes)=={k for k,w in index.items()if w["status"]!="ok"}
            and near<={k for k,w in index.items()if w["status"]=="ok"} and len(near)==25,"P545 kümeleri")
    return index,themes,near


def evaluate(code,d,rec,ref,theme,near):
    pool=rec["candidates"]
    bykey={v["key"]:v for v in pool}
    key=d["selected"]
    ids=d["ids"]
    start=rec["chosen"]
    wanted=ref["gold_key"]
    web=ref["panel"]=="P225"
    expected=json.loads(ref["gold_ids"]) if web else None
    state=ref["status"]
    available=wanted in bykey
    require(state in ("choice","absent","ok") and available==(state!="absent")
            and (not web or not available or expected in bykey[wanted]["ids"]),code+" erişim")
    require(d["base"]==start==ref["selected_key"] and rec["ids"]==json.loads(ref["selected_ids"])
            and key in bykey and ids in bykey[key]["ids"] and len(pool)==d["examined"],code+" yol")
    offers=[x for x in d["links"] if x["offer"]]
    proposed=offers[0]["key"] if len(offers)==1 else start
    blocked=proposed!=start and len(bykey[proposed]["ids"])!=1
    require(all(x["key"] in bykey and x["key"]!=start and x["rule"] in ("A","B","C","D")
                for x in d["links"]) and d["proposal"]==proposed and d["physical_deferred"]==blocked
            and key==(start if blocked else proposed) and (key!=start or ids==rec["ids"]),code+" öneri izi")
    before=match(start,rec["ids"],wanted,expected)
    after=match(key,ids,wanted,expected)
    changed=key!=start
    require(before==(state=="ok") and bool(theme)==(not before) and
            ((theme in ("A","B","C","D"))==(state=="choice")),code+" kaynak durumu")
    refids=[expected] if web else bykey[wanted]["ids"] if available else []
    return dict(panel=ref["panel"],address=code,raw=ref["raw"],context=ref["context"],
        subset={"ok":"protected","absent":"absent","choice":"reachable"}[state],review_group=theme,
        near=near,changed=changed,id_change=ids!=rec["ids"],same_ids_change=changed and ids==rec["ids"],
        before=before,after=after,outcome=transition(before,after,changed),
        ids_before_match=rec["ids"] in refids if refids else None,ids_after_match=ids in refids if refids else None,
        canonical_after=key==wanted,reason=d["reason"],physical_deferred=blocked,
        active_rules=",".join(sorted({x["rule"] for x in d["links"]})),
        offered_rules=",".join(sorted({x["rule"] for x in offers})),
        explanation=" | ".join(dict.fromkeys(x["why"]for x in (offers or d["links"]))),
        candidate_count=len(pool),reference_rank=ref["gold_rank"],
        proposal_rank=next(i for i,t in enumerate(pool,1) if t["key"]==key),
        selected_P185=start,proposed_P546=key,reference=wanted,ids_P185=rec["ids"],ids_P546=ids,
        web_reference_ids=expected,P185_reason=rec["reason"])


def stats(rows):
    c=Counter(r["outcome"] for r in rows)
    n=len(rows)
    def total(k):
        return sum(bool(x[k])for x in rows)
    data=dict(n=n,before=total("before"),after=total("after"),gain=c["gain"],loss=c["loss"],
        retained=c["retained"],changed=total("changed"),id_change=total("id_change"),
        same_ids_change=total("same_ids_change"),other_mismatch=c["other_mismatch"],
        unchanged_mismatch=c["unchanged_mismatch"],physical_deferred=total("physical_deferred"),
        conflicts=sum(x["reason"]=="conflict" for x in rows),compared=total("active_rules"),
        canonical_after=total("canonical_after"),ids_evaluable=sum(x["ids_before_match"] is not None for x in rows),
        ids_before_match=total("ids_before_match"),ids_after_match=total("ids_after_match"))
    require(data["before"]==c["retained"]+c["loss"] and data["after"]==c["retained"]+c["gain"]
            and data["changed"]==data["id_change"]+data["same_ids_change"]
            and data["changed"]==c["gain"]+c["loss"]+c["other_mismatch"]
            and n==sum(c.values()),"Geçiş toplamı")
    return data


def split(rows):
    parts={"all":rows,"near":[w for w in rows if w["near"]],"changes":[w for w in rows if w["changed"]]}
    for k in ("protected","absent","reachable"):
        parts[k]=[w for w in rows if w["subset"]==k]
    for k in "ABCDEFG":
        parts[k]=[w for w in rows if w["review_group"]==k]
    return parts


def aggregate(rows):
    parts=split(rows)
    counts={name:stats(items)for name,items in parts.items()}
    panels={panel:{name:stats([t for t in items if t["panel"]==panel])for name,items in parts.items()}
            for panel in PANELS}
    for panel,n,m,a,near in (("DEV",12,388,12,22),("P225",4,96,3,3)):
        p=panels[panel]
        require(p["reachable"]["n"]==n and p["protected"]["n"]==m and p["absent"]["n"]==a
                and p["near"]["n"]==near and p["all"]["before"]==m,panel+" denetimi")
    require([counts[k]["n"]for k in "ABCDEFG"]==[3,4,6,3,3,7,5] and counts["absent"]["after"]==0
            and sum(r["candidate_count"]for r in rows)==1813,"Gruplar ve adaylar")
    return dict(phase="P546",source_run=RUN.name,components=read(HERE/"plan.json")["models"],
        counts=counts,panels=panels,all_protected=counts["protected"]["loss"]==0,
        bpe_returns=0,gate_evaluated=False,analysis_only=True,**FLAGS)


def compare_records(out,tag):
    verify_trace(out,tag)
    base=read(RUN/"p185.json")
    traces=read(out/"oneriler.json")
    labels,themes,near=reference()
    require(base.keys()==traces.keys()==labels.keys(),"İz kapsamı")
    return [evaluate(k,traces[k],base[k],labels[k],themes.get(k,""),k in near)for k in sorted(base)]


def summarize(out,tag):
    rows=compare_records(out,tag)
    parts=split(rows)
    result=aggregate(rows)
    for name,part in SETS.items():
        write_table(out/(name+".tsv"),parts[part],list(rows[0]))
    return result


def audit(out,tag):
    from experiments.p545_p185_kabul_denetimi.incele import cell
    receipt=read(out/"receipt.json")
    checks=read(out/"kontroller.json")["checks"]
    require(receipt["phase"]=="P546" and receipt["preparation"]==tag and receipt["source_run"]==RUN.name
            and receipt["outputs"]=={k:digest(out/k)for k in OUTPUTS}
            and len(checks)==len(set(checks))==receipt["checks"]==read(HERE/"preparation.json")["checks"]
            and all(receipt[k]==v for k,v in FLAGS.items()),"P546 makbuzu")
    rows=compare_records(out,tag)
    result=aggregate(rows)
    require(result==read(out/"sonuclar.json") and result["components"]==receipt["components"],"Sonuç özeti")
    parts=split(rows)
    for name,part in SETS.items():
        actual=table(out/(name+".tsv"))
        expected=[{k:str(cell(v)) for k,v in t.items()} for t in parts[part]]
        require(actual==expected,name+" kayıtları")
