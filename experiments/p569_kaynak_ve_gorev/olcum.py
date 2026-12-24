"""Kaynağı yalnız kapalı bağlam izleriyle karşılaştır. P568 çıkışı sabit."""
from collections import Counter,defaultdict
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.denetim import records
from experiments.p568_ikileme_ve_ozel_ad.olcum import replay
from .hazirla import RUN,COHORT,GROUPS,TABLES,read,pack,require,stream,table
from .izler import batches,closed,output
from .kural import PLACE,FREQ,READINGS

def check_projection(case,entry):
    return entry["status"]=="doğrulandı" and bool(entry["ids"]) and entry["key"]==case["reference"] and (
        case["full_ids"] is None or entry["ids"]==case["full_ids"])

def review_note(phrase,supported,verified,lex,ctx):
    if not supported:
        return "bağlam yetersiz"
    if not verified:
        return "aday veya kimlik incelemesi"
    if not (lex or ctx):
        return "diğer kaynak yolu"
    if phrase==FREQ:
        return "sözcük türü ve öbek işlevi ayrı"
    return "ad etiketini gözden geçir" if lex else "sıfat-fiil ile uyumlu"

def compare(row,d,case,text):
    a=row["address"]
    first,second=d["lexical"],d["contextual"]
    phrase=d["phrase"]
    lo,hi=d["start"],d["end"]
    require(case["phrase"]==phrase and case["source"]==row["panel"] and
        case["context"]==text[:lo]+"["+row["raw"]+"]"+text[hi:] and
        case["reference"]==row["reference"] and d["raw"]==row["raw"]==text[lo:hi] and
        (first["key"],second["key"])==READINGS[phrase],a+" kaynak ve metin")
    current=row["states"]["p568"]
    require((case["choice"],case["p568_state"],case["p568_ids"])==
            (current["choice"],current["state"],pack(current["ids"])),a+" P568 kararı")
    ok=all(x["status"]=="doğrulandı" and x["ids"] for x in (first,second))
    lex,ctx=(check_projection(row,x) for x in (first,second))
    note=review_note(phrase,d["supported"],ok,lex,ctx)
    group=row["panel"]+"/"+row["sentence"]+"/"+str(d["begin"])+"-"+str(d["finish"])
    data=dict(address=a,phrase_id=group,phrase=phrase,scope=case["scope"],panel=row["panel"],
        document=row["document"],raw=row["raw"],context=case["context"],source_key=row["reference"],
        source_ids=pack(row["full_ids"]),selected=current["choice"],source_result=current["state"],
        route=current["route"],emitted_ids=pack(current["ids"]),role=d["role"],link=d["link"],
        locative=d["locative"],head=d["head"],head_key=d["head_key"],head_start=d["head_start"],
        supported=d["supported"],both_verified=ok,review=note)
    for name,x,match in (("lexical",first,lex),("contextual",second,ctx)):
        data[name+"_key"]=x["key"]
        data[name+"_ids"]=pack(x["ids"])
        data[name+"_status"]=x["status"]
        data[name+"_source"]=match
        data[name+"_output"]=(current["route"]=="MORPH" and current["choice"]==x["key"]
                              and current["ids"]==x["ids"])
    return data

def phrase_table(targets):
    groups=defaultdict(list)
    for r in targets:
        groups[r["phrase_id"]].append(r)
    result=[]
    for key,items in sorted(groups.items()):
        first=items[0]
        need=1 if first["phrase"]==PLACE else 2
        require(len(items)==need and all(all(r[k]==first[k] for k in
            ("phrase","scope","role","link","head","head_key","head_start","supported","locative"))
            for r in items),key+" öbek kapsamı")
        result.append(dict(phrase_id=key,positions=need,addresses=[r["address"] for r in items],
            **{k:first[k] for k in ("phrase","panel","scope","role","link","locative","head","head_key",
            "head_start","supported")},source_keys=[r["source_key"] for r in items],
            verified=all(r["both_verified"] for r in items)))
    return result

def comparisons(targets,phrases):
    result=[]
    for key in GROUPS:
        for dataset in ("DEV","P225","all"):
            part=[r for r in targets if r["phrase"]==key and dataset in ("all",r["panel"])]
            pp=[r for r in phrases if r["phrase"]==key and dataset in ("all",r["panel"])]
            fields=("lexical_source","contextual_source","lexical_output","contextual_output","both_verified")
            result.append(dict(phrase=key,dataset=dataset,positions=len(part),phrases=len(pp),
                supported=sum(r["supported"] for r in pp),**{k:sum(r[k] for r in part) for k in fields},
                **{k:sum(r["source_result"]==k for r in part) for k in ("correct","wrong","bpe","unknown","split")}))
    return result

def restore_row(row,pr):
    a=row["address"]
    require((pr["panel"],pr["document"],pr["reference"],pr["raw"],pr["a1"])==
        (row["panel"],row["document"],row["reference"] or "",row["raw"],row["a1"]),a+" adres")
    out=dict(pr)
    for arm in ("P185","p566","p567","p568"):
        v=row["states"][arm]
        require((v["choice"] or "")==pr["p185"],a+" A3 kimliği")
        for k in ("state","root","ids","route"):
            value=pack(v[k]) if k=="ids" else (v[k] or "")
            require(pr[arm+"_"+k]==value,a+" "+arm+" "+k)
            if arm=="p568":
                out["p569_"+k]=value
    out["p569_right_bpe"]=row["states"]["p568"]["correct_rejected"]
    out["p568_changed"]=out["changed"]
    out["changed"]=False
    return out

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    cases={r["address"]:r for r in table(COHORT)}
    old={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    require(len(cases)==15 and len(old)==28450,"Kaynak kapsamı")
    traces=stream(out/"izler.jsonl.gz")
    refs={}
    web={}
    by_panel=defaultdict(list)
    rows=[]
    targets=[]
    extras=[]
    for panel,item,pred,actions,prior,past,last,trace in batches(data):
        if panel not in refs:
            tick(panel+" · kaynak yolları ve P568 kimlikleri")
            if panel=="DEV":
                refs[panel]=dev_reference()
            else:
                refs[panel],web=web_reference()
        sid=item["sentence"]
        line=next(traces)
        require((panel,sid)==(line["panel"],line["sentence"]),"İz sırası")
        projected=[]
        for i,s in enumerate(pred["P185"]["spans"]):
            j=str(i)
            v=output(pred,i,past[j],last[j],trace[j]) if j in trace else s
            projected.append((v["start"],v["end"],v["route"],v["ids"]))
        require(sha(projected)==line["output_hash"],sid+" kimlik dizisi")
        probes={(d["start"],d["end"]):d for d in line["probes"]}
        require(len(probes)==len(line["probes"]),sid+" tekil gözlem")
        for r,_,ctx in replay(panel,item,pred,refs[panel].pop(sid),web.pop(sid,None),actions,prior,past,last,trace):
            a=r["address"]
            entry=restore_row(r,old.pop(a))
            by_panel[panel].append(r)
            rows.append(entry)
            if a in cases:
                span=r["start"],r["end"]
                require(span in probes,a+" öbek hizası")
                targets.append(compare(r,probes.pop(span),cases.pop(a),item["text"]))
        extras.extend(f"{panel}/{sid}/{lo}:{hi}" for lo,hi in probes)
    require(next(traces,None) is None and not any(refs.values()) and not web and not old and not cases,
            "Tekil kaynak adresleri")
    require(Counter(r["phrase"] for r in targets)==GROUPS and
            Counter(r["scope"] for r in targets)=={"P568":14,"ek kontrol":1},"15 hedef")
    phrases=phrase_table(targets)
    require(len(phrases)==cfg["phrases"],"Öbek sayısı")
    comp=comparisons(targets,phrases)
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    levels={}
    for panel,level in LEVELS:
        name=panel+"_"+level
        m=measure(by_panel[panel],"p568",level)
        m["threshold_rejected"]=None
        require(m==before[name]["p568"],name+" P568 ölçümü")
        levels[name]=m
    groups=dict(all=rows,correct=[r for r in rows if r["p568_state"]=="correct"],
        blocked=[r for r in rows if r["P185_state"]=="wrong" and r["p568_state"]=="bpe"],
        panel=[r for r in rows if r["subset"]],gained=[r for r in rows if r["previous"]=="gained"],
        restored=[r for r in rows if r["previous"]=="lost"])
    for name,group in TABLES.items():
        write_table(out/name,groups[group],list(rows[0]))
    write_table(out/"inceleme_15.tsv",targets)
    write_table(out/"yer_alan_5.tsv",[d for d in targets if d["phrase"]==PLACE])
    write_table(out/"sik_sik_10.tsv",[d for d in targets if d["phrase"]==FREQ])
    write_table(out/"obekler_10.tsv",phrases)
    write_table(out/"okuma_karsilastirma.tsv",comp)
    write_table(out/"kaynak_olcumleri.tsv",[dict(dataset=k,**v) for k,v in levels.items()])
    counts={k:len(v) for k,v in groups.items()}
    counts.update(states=dict(Counter(r["p569_state"] for r in rows)),
        original=sum(r["subset"]=="original" and r["p569_state"]=="correct" and r["p569_ids"]==r["expected_ids"]
                     for r in groups["panel"]),
        additional=sum(r["subset"]=="additional" and r["p569_state"]=="bpe" for r in groups["panel"]),
        historical=sum(r["subset"] in ("original","additional") and r["shadow_hit"]=="True" for r in groups["panel"]),
        older=sum(r["previous"]=="blocked" for r in groups["blocked"]),
        newer=sum(r["p566_state"]=="wrong" for r in groups["blocked"]))
    return dict(counts=counts,comparisons=comp,review=phrases,levels=levels,extra_probes=extras,
                candidates=[r["address"] for r in targets if r["review"]=="ad etiketini gözden geçir"])
