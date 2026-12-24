"""Önce tüm TDK kararlarını kapat, sonra aynı 807 adreste P508 ile karşılaştır."""
from collections import Counter,defaultdict
import csv
import io
import json
from .bag import key,evidence,project,contrast
from .dosya import atomic,save
from .hazirla import HERE,RUN,PREV,table,read,require,digest
from .izler import lines
from .sorgu import checksum,validate

COUNT=("pending","supported","available","correct","choice_kept","aligned","added_hit","only_new_hit",
       "mixed","rival","from_choice","rewrite_risk","chosen_hit","other_only","expanded","existing_only",
       "from_gold","rival_count","added_count","multiple_views")


def export(file,records):
    def safe(x):
        if isinstance(x,(list,tuple,dict)):
            return key(x)
        s=str(x).replace("\r"," ").replace("\n"," ").replace("\t"," ")
        return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s
    stream=io.StringIO(newline="")
    writer=csv.writer(stream,delimiter="\t",lineterminator="\n")
    fields=list(records[0])
    writer.writerow(fields)
    for r in records:
        writer.writerow([safe(r[k]) for k in fields])
    atomic(file,"\ufeff"+stream.getvalue())


def stats(items):
    def unique(field=None):
        return len({r["word"] for r in items if not field or r[field]})
    counts={field:sum(int(r[field]) for r in items) for field in COUNT}
    return dict(n=len(items),words=unique(),forms=len({r["raw"] for r in items}),
                documents=len({r["document"] for r in items}),supported_words=unique("supported"),
                matched_words=unique("aligned"),rival_words=unique("rival"),pending_words=unique("pending"),
                states=dict(Counter(r["state"] for r in items)),**counts)


def classify(out):
    requested=read(out/"girdiler.json")["queries"]
    tdk=read(out/"tdk.json")
    rows=tdk["answers"]
    require(tdk["preparation"]==digest(HERE/"preparation.json") and
            tdk["checksum"]==checksum(rows) and tdk["pending"]==[w for w in requested if w not in rows],
            "TDK yanıt kayıtları")
    validate(requested,rows)
    byword={w:evidence(w,rows.get(w)) for w in requested}
    forms={}
    trace_rows=[]
    for info in lines(out/"izler.jsonl.gz"):
        raw=info["raw"]
        entry=byword[info["word"]]
        edges=project(info,entry)
        require(raw not in forms and bool(edges)==entry["supported"],raw)
        forms[raw]=(info,edges)
        for t in info["traces"]:
            trace_rows.append(dict(raw=raw,word=info["word"],state=entry["state"],
                         enabled=(t["original"],t["candidate"]) in edges,**t))
    require(len(forms)==538 and len(trace_rows)==1363,"Fiziksel iz sayısı")
    export(out/"ek_izleri.tsv",trace_rows)
    return tdk,byword,forms


def summarize(out,checks):
    tdk,byword,forms=classify(out)
    prior=table(RUN/"konumlar.tsv")
    addresses={a:r["ad_önerisi"] for r in table(PREV/"kanit_318.tsv") for a in r["adresler"].split()}
    merged=[]
    byname=defaultdict(list)
    for r in prior:
        if r["address"] not in addresses:
            continue
        addr,raw=r["address"],r["raw"]
        info,edges=forms[raw]
        word=info["word"]
        entry=byword[word]
        old=r["choice"] or None
        gold=r["gold"]
        require(word==addresses[addr] and [word]==json.loads(r["missing_lemmas"]) and
                r["scope"]=="ana" and r["uncovered"]=="True" and not json.loads(r["views"]),addr)
        target=r["missing_shape"]=="True"
        require(target==any(t["candidate"]==gold for t in info["traces"]),addr+" P508 biçimi")
        change=contrast(info,edges,gold,old)
        require(change["correct"]==(r["selector"]=="match") and
                change["available"]==(r["status"] in ("unique","multiple")) and
                change["supported"]==entry["supported"] and change["aligned"]==(target and entry["supported"])
                and change["added_hit"]==change["aligned"] and not (target and change["available"]),addr)
        item=dict(address=addr,document=r["document"],raw=raw,word=word,
                  group="hedef" if target else "kontrol",state=entry["state"],pending=entry["pending"],
                  status=r["status"],selector=r["selector"],root=r["root"],fresh=r["fresh"]=="True",
                  inner_unseen=r["inner_unseen"]=="True",multiple_views=change["distinct_views"]>1,
                  ids=entry["ids"],flags=entry["flags"],gold=gold,choice=r["choice"],
                  original_keys=info["keys"],**change)
        merged.append(item)
        byname[word].append(item)
    targets=[r for r in merged if r["group"]=="hedef"]
    controls=[r for r in merged if r["group"]=="kontrol"]
    correct=[r for r in controls if r["correct"]]
    fresh=[r for r in targets if r["fresh"]]
    require((len(merged),len(targets),len(controls),len(correct),len(fresh))==(807,90,717,69,17)
            and {r["address"] for r in merged}==set(addresses) and set(byname)==set(byword)
            and all(r["choice_kept"] and r["available"] for r in correct),"Gruplar ve koruma")
    groups={k:stats(xs) for k,xs in (("all",merged),("targets",targets),("controls",controls),
            ("correct",correct),("fresh_targets",fresh),
            ("control_available",[r for r in controls if r["available"]]),
            ("control_absent",[r for r in controls if not r["available"]]),
            ("inner_unseen",[r for r in merged if r["inner_unseen"]]))}
    names=[]
    for w,entry in byword.items():
        batch=byname[w]
        types={r["group"] for r in batch}
        require(len(types)==1,w+" gruplar kesişti")
        hist=stats(batch)
        names.append(dict(**entry,group=batch[0]["group"],positions=hist["n"],forms=hist["forms"],
                          documents=hist["documents"],matched=hist["aligned"],competing=hist["rival"],
                          guards=hist["correct"],guard_rivals=sum(r["correct"] and r["rival"] for r in batch),
                          addresses=[r["address"] for r in batch]))
    require(groups["targets"]["words"]==17 and groups["controls"]["words"]==301 and
            groups["correct"]["words"]==47 and groups["fresh_targets"]["words"]==8 and
            groups["all"]["forms"]==538 and groups["all"]["documents"]==201,"Madde sayımı")
    for file,items in (("adlar_318",names),("konumlar_807",merged),("hedef_90",targets),
                       ("kontrol_717",controls),("dogru_69",correct)):
        export(out/(file+".tsv"),items)
    guard=groups["correct"]
    totals=dict(positions=len(merged),queries=len(names),answered=len(tdk["answers"]),pending=len(tdk["pending"]),
                supported_words=groups["all"]["supported_words"],targets=len(targets),controls=len(controls),
                matched=groups["targets"]["aligned"],unique_hit=groups["targets"]["only_new_hit"],
                mixed=groups["targets"]["mixed"],control_rivals=groups["controls"]["rival"],
                correct=guard["n"],kept=guard["choice_kept"],guard_rivals=guard["rival"],
                guard_direct=guard["from_choice"],guard_rewrite=guard["rewrite_risk"])
    require(totals["matched"]==totals["unique_hit"]+totals["mixed"] and
            groups["controls"]["aligned"]==0 and totals["kept"]==69,"Eşleşme ve risk")
    save(out/"kontroller.json",dict(checks=checks,applied=False,source_run=RUN.name,
        addresses={k:[r["address"] for r in xs] for k,xs in (("targets",targets),("controls",controls),
                   ("correct",correct),("guard_rivals",[r for r in correct if r["rival"]]),
                   ("guard_direct",[r for r in correct if r["from_choice"]]))},
        tdk_hash=digest(out/"tdk.json"),trace_table_hash=digest(out/"ek_izleri.tsv")))
    return dict(phase="P509",source_run=RUN.name,checks=checks,totals=totals,groups=groups,
                states=dict(Counter(r["state"] for r in names)),online=tdk["online"],stop=tdk["stop"],
                cached=tdk["cached"],added=tdk["added"],applied=False,agent_draft=True,
                independent_evaluation=False,production_changed=False,labels_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
