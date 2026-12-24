"""Mühürden sonra özgün kaynaklarla karşılaştır. İki kol da öneri düzeyinde."""
from collections import Counter,defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one,web_one,archived_web
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.denetim import records
from experiments.p568_ikileme_ve_ozel_ad.olcum import replay
from .hazirla import RUN,ARMS,GROUPS,TABLES,read,pack,require,stream
from .izler import batches,baseline,signature,project,closed
from .kural import pair,ACC,P3

def label(state,relation):
    if state=="correct" and relation=="wrong":
        return "koruma"
    if state=="wrong" and relation=="match":
        return "fırsat"
    if state=="wrong" and relation=="wrong":
        return "üçüncü"
    if state==relation=="unknown":
        return "belirsiz"
    raise ValueError(f"Tanımsız kaynak çifti {state} / {relation}")

def matches(key,ids,row):
    return bool(ids and key and key==row["reference"] and
                (row["full_ids"] is None or ids==row["full_ids"]))

def transition(before,after,changed):
    if not changed:
        return "aynı"
    if before=="correct":
        return "kayıp" if after!="correct" else "farklı doğru"
    if before=="wrong":
        return "kazanım" if after=="correct" else "farklı yanlış"
    return "belirsiz değişim"

def snapshot(v):
    return dict(state=v["state"],root=v["root"] or "",ids=pack(v["ids"]),route=v["route"])

def record(row,d,old):
    a=row["address"]
    ref=row["states"]["p568"]
    require((row["panel"],row["document"],row["raw"],row["reference"] or "",row["a1"],ref["choice"] or "")==
            tuple(old[k] for k in ("panel","document","raw","reference","a1","p185")),a+" P569 kaynak")
    require(all(old["p569_"+k]==v for k,v in snapshot(ref).items()) and
            bool(d)==pair(old["p185"],old["alt"]),a+" P569 kapsam")
    item=dict(old)
    group=""
    third=False
    if d:
        require((ref["choice"],ref["ids"],old["alt"],old["alt_ids"],row["raw"])==
                (d["key"],d["ids"],d["alt"],pack(d["alt_ids"]),d["raw"]),a+" P567 aday çifti")
        matched=matches(d["alt"],d["alt_ids"],row)
        relation=("unknown" if not row["known"] else "match" if matched else "wrong")
        require(relation==old["alternative"] and (ref["state"]=="correct")==matches(d["key"],d["ids"],row),
                a+" aday karşılaştırması")
        group=label(ref["state"],relation)
        third=any(matches(x["key"],x["ids"],row) for x in d["third"])
    item.update(group=group,direction=d.get("direction",""),evidence=d.get("reason",""),
                left_cues=pack(d.get("left",[])),right_cues=pack(d.get("right",[])),
                plural_paths=pack(d.get("third",[])),plural_match=third,
                reference_ids=pack(row["full_ids"]))
    for arm in ARMS:
        s=row["states"][arm]
        changed=bool(d and d[arm])
        require((s["choice"],s["ids"],s["route"])==
            (d["alt"] if changed else ref["choice"],d["alt_ids"] if changed else ref["ids"],ref["route"]),
            a+" "+arm+" öneri kimliği")
        require(changed or snapshot(s)==snapshot(ref),a+" "+arm+" beklenmeyen değişim")
        for field,v in snapshot(s).items():
            item[arm+"_"+field]=v
        item[arm+"_choice"]=s["choice"] or ""
        item[arm+"_changed"]=changed
        item[arm+"_effect"]=transition(ref["state"],s["state"],changed)
    return item

def groups(rows):
    focus=[r for r in rows if r["group"]]
    g=dict(all=rows,focus=focus,outside=[r for r in rows if not r["group"]],
        protected=[r for r in rows if r["p569_state"]=="correct"],
        blocked=[r for r in rows if r["P185_state"]=="wrong" and r["p569_state"]=="bpe"],
        panel=[r for r in rows if r["subset"]],gained=[r for r in rows if r["previous"]=="gained"],
        restored=[r for r in rows if r["previous"]=="lost"])
    for k in GROUPS:
        g[k]=[r for r in focus if r["group"]==k]
    for k in (ACC,P3):
        g[k]=[r for r in g["fırsat"] if r["direction"]==k]
    for k in ("DEV","P225"):
        g[k]=[r for r in focus if r["panel"]==k]
    g["changed"]=[r for r in focus if r["genis_changed"]]
    g["wins"]=[r for r in focus if r["genis_effect"]=="kazanım"]
    g["losses"]=[r for r in focus if r["genis_effect"]=="kayıp"]
    g["remaining"]=[r for r in g["fırsat"] if r["dar_effect"]!="kazanım"]
    return g

def counts(items,arm):
    def state(r):
        return r[arm+"_state"]
    def same(r):
        return not r[arm+"_changed"]
    effects=Counter(r[arm+"_effect"] for r in items)
    stats=Counter(state(r) for r in items)
    wins=effects["kazanım"]
    losses=effects["kayıp"]
    return dict(n=len(items),changed=sum(not same(r) for r in items),wins=wins,losses=losses,
        net=wins-losses,different_wrong=effects["farklı yanlış"],unresolved_change=effects["belirsiz değişim"],
        retained=sum(same(r) and r["p569_state"]=="correct" for r in items),
        kept_blocks=sum(same(r) and r["P185_state"]=="wrong" and state(r)=="bpe" for r in items),
        historical_kept=sum(same(r) and r["subset"] in ("original","additional") and
                            r["shadow_hit"]=="True" for r in items),
        accepted_panel=sum(r["subset"] in ("original","additional") and state(r)=="correct" and
                           r[arm+"_ids"]==r["expected_ids"] for r in items),
        **{k:stats[k] for k in ("correct","wrong","bpe","split","unknown")})

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    old={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    logs=stream(out/"izler.jsonl.gz")
    by=defaultdict(list)
    refs={}
    web={}
    rows=[]
    for panel,item,pred,actions,prior,past,last,trace,stamp in batches(data):
        if panel not in refs:
            tick(panel+" · P569 kimlikleri, iki öneri ve özgün kaynaklar")
            if panel=="DEV":
                refs[panel]=dev_reference()
            else:
                refs[panel],web=web_reference()
        sid=item["sentence"]
        log=next(logs)
        require((panel,sid,stamp)==(log["panel"],log["sentence"],log["base"]),"İz sırası")
        base=baseline(pred,past,last,trace,stamp)
        copies={k:project(base,log["trace"],k) for k in ARMS}
        require(all(signature(ss)==log["hashes"][k] for k,ss in copies.items()),"Öneri dizisi")
        compact={k:archived_web(ss) for k,ss in copies.items()} if panel=="P225" else {}
        probes={(d["start"],d["end"]):d for d in log["trace"].values()}
        require(len(probes)==len(log["trace"]),"Aynı konuma iki öneri")
        words=refs[panel].pop(sid)
        base_rows=replay(panel,item,pred,words,web.pop(sid,None),actions,prior,past,last,trace)
        for w,(r,_,ctx) in zip(words,base_rows,strict=True):
            for arm,ss in copies.items():
                if panel=="DEV":
                    v=dev_one(w,ss,arm)
                else:
                    v,_=web_one(w,ss,compact[arm],arm)
                r["states"][arm]=v
            pr=old.pop(r["address"])
            require(ctx==pr["context"],r["address"]+" bağlam")
            d=probes.pop((r["start"],r["end"]),{})
            rows.append(record(r,d,pr))
            by[panel].append(r)
        require(not probes,sid+" eşleşmeyen öneri")
    require(next(logs,None) is None and not old and not any(refs.values()) and not web,"Arşiv sırası")
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    levels={}
    for panel,level in LEVELS:
        where=panel+"_"+level
        levels[where]={}
        for arm in ("p568",*ARMS):
            m=measure(by[panel],arm,level)
            m["threshold_rejected"]=None
            if arm=="p568":
                require(m==before[where],where+" P569 ölçümü")
            levels[where]["p569" if arm=="p568" else arm]=m
    g=groups(rows)
    for k,n in dict(all=28450,focus=165,outside=28285,protected=22021,blocked=27,panel=515,
                    gained=46,restored=42,**GROUPS,**cfg["targets"]).items():
        require(len(g[k])==n,k+" kapsam")
    for file,k in TABLES.items():
        write_table(out/file,g[k],list(rows[0]))
    totals={k:{arm:counts(rr,arm) for arm in ARMS} for k,rr in g.items()}
    write_table(out/"karsilastirma.tsv",[dict(group=k,arm=a,**c) for k,d in totals.items() for a,c in d.items()])
    write_table(out/"kaynak_olcumleri.tsv",[dict(dataset=k,arm=a,**m) for k,d in levels.items() for a,m in d.items()])
    why=defaultdict(list)
    for r in g["focus"]:
        why[r["evidence"]].append(r)
    write_table(out/"gerekceler.tsv",[dict(evidence=k,arm=a,**counts(rr,a)) for k,rr in sorted(why.items()) for a in ARMS])
    extra=g["üçüncü"][0]
    return dict(counts=totals,levels=levels,baseline=dict(Counter(r["p569_state"] for r in rows)),
        third={k:extra[k] for k in ("address","raw","reference","p185","alt","plural_paths",
                                    "plural_match","evidence","dar_effect","genis_effect")})
