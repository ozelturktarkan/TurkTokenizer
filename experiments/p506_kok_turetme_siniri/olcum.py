"""Hazırlanmış izlere kaynak anahtarı, önceki öneri ve dört grubu bağla."""
from collections import Counter,defaultdict
import csv
import gzip
import io
import json
from .hazirla import HERE,RUN,read,require,rows,group
from .bag import fold,key,features
from .dosya import atomic,save

GROUPS=("sinir","uyusmazlik","tur","bos")
FILES=dict(zip(GROUPS,("sinir_52.tsv","uyusmazlik_6.tsv","tur_12.tsv","bos_21.tsv")))


def export(out,name,records,fields=None):
    buf=io.StringIO(newline="")
    writer=csv.DictWriter(buf,fieldnames=fields or list(records[0]),delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    atomic(out/name,"\ufeff"+buf.getvalue())


def classify(encoded,goal):
    w,t,events,end=json.loads(encoded)
    root,pos,wanted,last=json.loads(goal)
    if (w,t)==(root,pos):
        if events==wanted and end==last:
            return "tam"
        return "kalan ek veya son tür farklı"
    return "başka madde veya tür"


def difference(old,goal):
    if not old:
        return "aday yok"
    a=json.loads(old)
    b=json.loads(goal)
    if a[0]==b[0] and a[1]!=b[1]:
        return a[1]+" → "+b[1]
    x,y=features(old),features(goal)
    for label,prefix in (("sayı","NUMBER_"),("iyelik","POSS_"),("hâl","CASE_"),
                         ("kişi","AGR_"),("ek fiil","COP_")):
        if [v for v in x if v.startswith(prefix)]!=[v for v in y if v.startswith(prefix)]:
            return label
    return "türetme veya kök sınırı"


def one(r,ctx,item,lex,conflict):
    addr=r["address"]
    raw=r["raw"]
    goal,old=r["target"],r["previous"]
    root,pos,events,end=json.loads(goal)
    nodes=item["nodes"]
    # Önbellek ve canlı P21 görünümü farklılaşırsa eşdeğerlik iddiasını dışla.
    valid=(item["complete"] and len(nodes)==int(r["p21_candidates"])
           and (old in nodes if old else not nodes) and goal not in nodes)
    evidence=lex[root,pos]
    require(set(evidence["ids"])<=set(r["tdk_id"].split(" | ")),addr)
    alternatives=[]
    same=0
    for candidate,record in nodes.items():
        for hit in record["links"]:
            verdict=classify(hit["view"],goal)
            alternatives.append(dict(address=addr,raw=raw,old=candidate==old,original=candidate,
                tier=hit["tier"],stem=hit["stem"],rest=hit["rest"],change=hit["change"],
                consumed="+".join(hit["consumed"]),view=hit["view"],verdict=verdict,
                ids=" | ".join(hit["ids"]),routes=record["routes"]))
            if candidate==old and hit["lemma"]==root and hit["pos"]==pos:
                same+=1
    matches=[v for v in alternatives if v["verdict"]=="tam"]
    narrow=any(v["old"] and v["tier"]=="dar" for v in matches)
    extended=any(v["old"] and v["tier"]=="geniş" for v in matches)
    other={v["original"] for v in matches if not v["old"] and v["tier"]!="özel"}
    accepted=valid and (narrow or extended)
    if not valid:
        reason="P21 karşılaştırılamadı"
    elif not nodes:
        reason="aday yok"
    elif json.loads(old)[0]==root:
        reason="aynı kökte tür rakibi"
    elif narrow:
        reason="dar sınır"
    elif extended:
        reason="geniş sınır"
    elif same:
        reason="sınır var, kalan yol farklı"
    else:
        reason="uygun türetme sınırı yok"
    rawpaths=item["nominal"]
    spell=item["variants"]
    forms=[f for f,k in spell.items() if k["complete"] and goal in k["keys"]]
    right_root=[f for f,k in spell.items() if k["complete"] and
                any(json.loads(x)[0]==root for x in k["keys"])]
    same_events=[f for f,k in spell.items() if k["complete"] and
                 any(json.loads(x)[0]==root and json.loads(x)[2:]==[events,end] for x in k["keys"])]
    result=dict(group=group(r),address=addr,raw=raw,document=r["document"],context=r["context"],
        root=root,pos=pos,tdk_id=r["tdk_id"],flags=" | ".join(evidence["flags"]),source=r["source"],
        old=r["old"],category=r["category"],old_prefix=r["previous_prefix"],candidates=len(nodes),
        complete=item["complete"],valid=valid,old_visible=bool(old) and old in nodes,
        original_exact=goal in nodes,reason=reason,narrow=valid and narrow,aligned=accepted,
        old_views=len({v["view"] for v in alternatives if v["old"]}),
        other_matches=len(other) if valid else 0,other_only=valid and bool(other) and not accepted,
        difference=difference(old,goal),context_conflict=conflict,cues=" | ".join(ctx["cues"]),
        nominal_count=len(rawpaths),nominal_match=goal in rawpaths,nominal=key(rawpaths),
        spelling_count=len(spell),spelling_incomplete=sum(not val["complete"] for val in spell.values()),
        spelled_root=key(right_root),spelled_events=key(same_events),spelled_exact=key(forms),
        target=goal,previous=old)
    return result,alternatives


def totals(batch):
    def count(field):
        return sum(bool(v[field]) for v in batch)
    return dict(n=len(batch),roots=len({v["root"] for v in batch}),docs=len({v["document"] for v in batch}),
        forms=len({v["raw"] for v in batch}),valid=count("valid"),exact=count("original_exact"),
        before=count("previous"),preserved=count("old_visible"),narrow=count("narrow"),
        aligned=count("aligned"),other_only=count("other_only"),
        competing=sum(v["old_views"]>1 for v in batch),conflict=count("context_conflict"),
        nominal=count("nominal_match"),ambiguous=sum(v["nominal_count"]>1 for v in batch),
        sole=sum(v["nominal_match"] and v["nominal_count"]==1 for v in batch),
        spelling_root=sum(v["spelled_root"]!="[]" for v in batch),
        spelling_events=sum(v["spelled_events"]!="[]" for v in batch),
        spelling_exact=sum(v["spelled_exact"]!="[]" for v in batch),
        spelling_incomplete=sum(v["spelling_incomplete"]>0 for v in batch),
        reasons=dict(Counter(v["reason"] for v in batch)))


def summarize(out,checks):
    data=read(out/"girdiler.json")
    lex={(e["root"],e["pos"]):e for e in data["lexicon"]}
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        traces={q["address"]:q for q in map(json.loads,f)}
    records=rows()
    require(set(traces)=={r["address"] for r in records} and len(records)==91,"Konum eşlemesi")
    def signature(r):
        return fold(r["raw"]),fold(traces[r["address"]]["right"])
    pairs=defaultdict(set)
    for r in records:
        pairs[signature(r)].add(r["target"])
    merged=[]
    candidates=[]
    for r in records:
        ctx=traces[r["address"]]
        require(ctx["raw"]==r["raw"],r["address"])
        v,details=one(r,ctx,data["forms"][r["raw"]],lex,len(pairs[signature(r)])>1)
        merged.append(v)
        candidates.extend(details)
    export(out,"konumlar_91.tsv",merged)
    export(out,"adaylar.tsv",candidates,["address","raw","old","original","tier","stem","rest","change",
                                     "consumed","view","verdict","ids","routes"])
    grouped={}
    for label in GROUPS:
        batch=[v for v in merged if v["group"]==label]
        require(len(batch)==read(HERE/"hedefler.json")["expected"][label],label)
        export(out,FILES[label],batch)
        grouped[label]=totals(batch)
    counts=totals(merged)
    counts["links"]=len(candidates)
    counts["dictionary_queries"]=data["queries"]
    counts["probes"]=data["probes"]
    counts["guards"]=sum(v["aligned"] for v in merged if v["group"]!="sinir")
    ctrl=read(RUN/"kontroller.json")
    save(out/"kontroller.json",dict(checks=checks,applied=False,excluded=ctrl["excluded"],
         contrast=ctrl["contrast"],typed=ctrl["typed"],
         conflicts=[v["address"] for v in merged if v["context_conflict"]],
         unstable=[v["address"] for v in merged if not v["valid"]],
         guards=[v["address"] for v in merged if v["aligned"] and v["group"]!="sinir"]))
    return dict(phase="P506",source_run=RUN.name,checks=checks,totals=counts,groups=grouped,
        conflicts=[dict(address=v["address"],raw=v["raw"]) for v in merged if v["context_conflict"]],
        focus=[{k:v[k] for k in ("address","raw","reason","other_only","difference","cues",
                    "nominal_match","nominal_count","valid")} for v in merged if v["group"] in ("uyusmazlik","tur")],
        empty={root:totals([v for v in merged if v["root"]==root and v["group"]=="bos"])
               for root in sorted({v["root"] for v in merged if v["group"]=="bos"})},
        boundary=[dict(address=v["address"],raw=v["raw"],reason=v["reason"],difference=v["difference"])
                  for v in merged if v["group"]=="sinir" and not v["aligned"]],
        independent_evaluation=False,agent_draft=True,applied=False,model_scored=False,network_used=False,
        labels_changed=False,production_changed=False,training_applied=False,calibration_applied=False,sealed_test_used=False)
