"""Kapanmış öneri izini P435 kaynakları ve kayıtlı seçici sonuçlarıyla karşılaştır."""
import csv
import gzip
import json
from collections import Counter
from time import perf_counter
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,LEDGER,OPEN,RIVALS,MULTI,OLD_A,OLD_B,read,lines,require
from .dosya import save

PRESENT={"unique","multiple"}
GAP={"empty","root_gap","pos_gap","path_gap"}
FIELDS="active single multi conflict present hit single_hit wrong_single gap outside off_panel off_wrong selector corrected harmed".split()
CHANGE="added removed gain loss one_many many_one changed new_conflict resolved new_wrong fixed_wrong".split()
BRANCH="consensus possible strict linked single present hit wrong_single".split()


def table(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def grid(out,name,rows):
    header=list(rows[0])
    tsv(out/name,header,([r[k] for k in header] for r in rows))


def panels():
    monitors=dict(Rules().controls)
    for path,tag in ((OPEN,"açık"),(RIVALS,"rakip"),(MULTI,"çoklu")):
        for row in table(path):
            pos=row.get("adres") or row["position"]
            require(pos not in monitors,pos)
            monitors[pos]=tag
    require(Counter(monitors.values())=={"yazim":3,"aday_eksigi":52,"açık":6,"rakip":7,"çoklu":10},"Kontrol sayıları")
    previous={(v["position"],v["raw"]) for v in lines(OLD_A) if v["modes"]["context"]}
    other={(v["position"],v["raw"]) for v in read(OLD_B)["rows"] if v["split"]=="TRAIN" and v["paths"]}
    panel={r["left"]:r for r in table(RUN/"p500_423.tsv")}
    require(len({x for x,_ in previous})==293 and len({x for x,_ in other})==254 and len(panel)==423,"Paneller")
    return monitors,previous|other,panel


def score(counter,vote,keys,ref,off):
    paths=tuple(keys[j] for j in vote["paths"])
    single=len(paths)==1
    known=ref["status"] in PRESENT
    hit=known and ref["gold_key"] in paths
    wrong=bool(known and single and not hit)
    old=ref["selector"]
    tracked=known and single and old in ("match","different")
    counter["conflict"]+=int(vote["conflict"])
    if paths:
        gap=ref["status"] in GAP
        counter.update(dict(active=1,single=int(single),multi=int(not single),present=int(known),
            gap=int(gap),outside=int(not known and not gap),hit=int(hit),single_hit=int(single and hit),
            wrong_single=int(wrong),off_panel=int(off),off_wrong=int(off and wrong),selector=int(tracked),
            corrected=int(tracked and old=="different" and hit),harmed=int(tracked and old=="match" and wrong)))
    return dict(paths=paths,hit=hit,wrong=wrong,conflict=vote["conflict"])


def delta(a,b):
    x,y=a["paths"],b["paths"]
    return dict(added=bool(y and not x),removed=bool(x and not y),gain=b["hit"] and not a["hit"],
            loss=a["hit"] and not b["hit"],one_many=len(x)==1 and len(y)>1,
            many_one=len(x)>1 and len(y)==1,changed=bool(x and y and x!=y),
            new_conflict=b["conflict"] and not a["conflict"],resolved=a["conflict"] and not b["conflict"],
            new_wrong=b["wrong"] and not a["wrong"],fixed_wrong=a["wrong"] and b["hit"] and len(y)==1)


def branch_counts(stats,v,ref):
    for code in v["full"].keys()|v["possible"].keys():
        row=stats[code]
        full=v["full"].get(code,[])
        ix=v["context"].get(code,{}).get("ix",[])
        row["consensus"]+=int(bool(full))
        row["possible"]+=int(code in v["possible"])
        row["strict"]+=int(bool(set(full)&set(ix)))
        if not ix:
            continue
        row["linked"]+=1
        row["single"]+=int(len(ix)==1)
        if ref["status"] in PRESENT:
            hit=any(v["keys"][j]==ref["gold_key"] for j in ix)
            row["present"]+=1
            row["hit"]+=int(hit)
            row["wrong_single"]+=int(len(ix)==1 and not hit)


def summarize(out,checks):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    meta=read(out/"girdiler.json")
    modes=goal["modes"]
    counters={m:Counter() for m in modes}
    effects={(a,b):Counter() for a,b in zip(modes,modes[1:])}
    branches={code:Counter() for code in goal["branches"]}
    monitor,previous,panel=panels()
    covered=set()
    control=[]
    changes=[]
    counts=Counter()
    links=Counter()
    with gzip.open(out/"izler.jsonl.gz","rt",encoding="utf8") as tr,gzip.open(LEDGER,"rb") as ledger:
        for prior,line in zip(lines(RUN/"izler.jsonl"),tr,strict=True):
            s=json.loads(line)
            sid=s["sid"]
            require(sid==prior["sid"],sid)
            records={v["i"]:v for v in s["records"]}
            require(len(records)==len(s["records"]),sid)
            for i,mark in enumerate(prior["positions"]):
                addr=f"{sid}/{i}"
                ref=json.loads(next(ledger))
                raw=ref["raw"]
                require(ref["address"]==addr and ref["document"]==prior["document"]
                        and ref["signature"]==prior["signature"],addr)
                counts["tokens"]+=1
                v=records.pop(i,None)
                ok=isinstance(mark,list)
                require(not v or (ok and v["raw"]==raw),addr)
                if addr in monitor:
                    require((mark=="kontrol")== (monitor[addr] in ("yazim","aday_eksigi")),addr)
                    control.append(dict(group=monitor[addr],position=addr,raw=raw,
                        eligibility="uygun" if ok else mark,status=ref["status"],
                        **{m:("çelişki" if v and v["modes"][m]["conflict"] else
                              len(v["modes"][m]["paths"]) if v else 0) for m in modes}))
                if addr in panel:
                    r=panel[addr]
                    require(r["a"]==raw,addr)
                    links["total"]+=1
                    links["eligible"]+=int(ok)
                    links["consensus"]+=int(r["plural_consensus"]=="True")
                    if v:
                        links["possible"]+=int("K05.4" in v["possible"])
                        ctx=v["context"].get("K05.4")
                        if ctx and ctx["anchor"]==r["right"]:
                            links["same"]+=1
                            links["same_strict"]+=int("K05.4" in v["full"])
                            if ref["status"] in PRESENT:
                                links["present"]+=1
                                links["hit"]+=int(any(v["keys"][j]==ref["gold_key"] for j in ctx["ix"]))
                if not ok:
                    continue
                counts["compared"]+=1
                counts["present" if ref["status"] in PRESENT else "gap" if ref["status"] in GAP else "outside"]+=1
                off=(addr,raw) not in previous
                if not off:
                    covered.add(addr)
                if not v:
                    continue
                counts["stored"]+=1
                keys=v["keys"]
                require(len(keys)==ref["candidates"] and len(set(keys))==len(keys),addr)
                if ref["status"] in PRESENT:
                    require(ref["gold_key"] in keys,addr)
                    if ref["selector"] in ("match","different"):
                        require(ref["proposal_key"] in keys and
                                (ref["proposal_key"]==ref["gold_key"])==(ref["selector"]=="match"),addr)
                branch_counts(branches,v,ref)
                states={m:score(counters[m],v["modes"][m],keys,ref,off) for m in modes}
                for (a,b),counter in effects.items():
                    counter.update({k:int(x) for k,x in delta(states[a],states[b]).items()})
                a,b=states["ortak"],states["yol"]
                if (a!=b or b["conflict"] or b["wrong"] or
                    (ref["selector"]=="different" and b["hit"] and len(b["paths"])==1)):
                    changes.append(dict(position=addr,raw=raw,status=ref["status"],old=ref["selector"],
                        off_panel=off,strict=v["modes"]["ortak"]["paths"],linked=v["modes"]["yol"]["paths"],
                        before=a["hit"],after=b["hit"],wrong=b["wrong"],conflict=b["conflict"],
                        reasons=",".join(k for k,f in delta(a,b).items() if f),
                        branches=",".join(sorted(v["context"]))))
            require(not records,sid)
        require(next(ledger,None) is None,"P435 fazla satır")
    require(len(control)==len(monitor)==78 and links["total"]==423 and links["consensus"]==5,"Denetim grupları")
    require(all(counts[k]==meta[k] for k in ("tokens","stored","compared")),"İz sayıları")
    rows=[dict(mode=m,**{k:c[k] for k in FIELDS}) for m,c in counters.items()]
    br=[dict(branch=code,**{k:c[k] for k in BRANCH}) for code,c in branches.items()]
    impact=[dict(before=a,after=b,**{k:c[k] for k in CHANGE}) for (a,b),c in effects.items()]
    grid(out,"kosullar.tsv",rows)
    grid(out,"dallar_18.tsv",br)
    grid(out,"etki.tsv",impact)
    grid(out,"koruma.tsv",control)
    header="position raw status old off_panel strict linked before after wrong conflict reasons branches".split()
    tsv(out/"degisim.tsv",header,([r[k] for k in header] for r in changes))
    save(out/"kontroller.json",dict(checks=checks,excluded=goal["excluded"],rows=control,applied=False))
    totals=dict(counts,sentences=meta["sentences"],branches=len(br),controls=len(control),changes=len(changes),
                prior_panel=len({x for x,_ in previous}),prior_aligned=len(covered),
                monitored_active=sum(r["yol"]!=0 for r in control))
    seconds=dict(meta["seconds"],comparison=perf_counter()-started)
    cmp=dict(totals=totals,branches=br,effects=impact,seconds=seconds,links={k:links[k] for k in
             ("total","eligible","consensus","possible","same","same_strict","present","hit")},applied=False)
    save(out/"karsilastirma.json",cmp)
    return dict(phase="P502",source_run=RUN.name,totals=totals,checks=checks,rows=rows,comparison=cmp,
            agent_draft=True,independent_evaluation=False,applied=False,training_applied=False,
            model_scored=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
