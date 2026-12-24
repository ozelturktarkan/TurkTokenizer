"""Yerel izler kapandıktan sonra P504 hedeflerini ve ajan yorumlarını aç."""
from collections import Counter,defaultdict
import csv
import gzip
import io
import json
from .bag import compact,comparison
from .dosya import atomic,save
from .hazirla import HERE,RUN,read,require,table
from .tdk import assess,distinct


def export(out,name,rows):
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    atomic(out/name,"\ufeff"+s.getvalue())


def review(v,info):
    if v["pos"]=="PROPN":
        return "özel ad kaynağı"
    if info["special_review"]:
        return "özel ad ve tür"
    if info["state"]=="bekliyor":
        return "TDK bekliyor"
    if info["state"]=="tür destekli":
        return "kök sınırı" if v["lexicon"]=="missing" else "rakip tür"
    return {"yazım farklı":"yazım karşılaştırması","sonuç yok":"yazım veya kapsam",
            "eşleme yok":"tür eşlemesi","tür farklı":"kaynak türü"}[info["state"]]


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    notes=read(HERE/"inceleme.json")
    evidence={v["query"]:v for v in notes["entries"]}
    snapshot=read(out/"tdk.json")
    answers=snapshot["answers"]
    meta=read(out/"girdiler.json")
    lex,probes=meta["lexicon"],meta["probes"]
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        traces={v["address"]:v for v in map(json.loads,f)}
    old={v["address"]:v for v in table("konumlar_635.tsv")}
    focus,contrast,variants=[],[],[]
    for addr,t in traces.items():
        v=old[addr]
        root,pos=v["root"],v["pos"]
        target=v["target"]
        data=assess(root,pos,evidence[root])
        require(data["state"]==v["state"] and data["ids"]==v["ids"] and pos not in lex[root],addr)
        group,note=notes["rows"].get(addr,("sıfat kontrolü","Kaynak ADJ yolunu ayrı tut."))
        base=probes[t["raw"]]
        tests={}
        for label,form in t["forms"].items():
            probe=probes[form]
            diff=comparison(probe["keys"],target)
            tests[label]=diff
            variants.append(dict(address=addr,raw=t["raw"],variant=label,form=form,
                changed=form!=t["raw"],complete=probe["complete"],n=len(probe["keys"]),
                **diff,keys=compact(probe["keys"])))
        found=json.loads(target) in t["nominal"]
        row=dict(address=addr,raw=t["raw"],root=root,pos=pos,context=t["context"],group=group,
                 note=note,case=t["case"],initial=t["initial"],apostrophe=t["apostrophe"],
                 p21_types=distinct(lex[root]),tdk_flag=data["flags"],tdk_id=data["ids"],tdk_state=data["state"],
                 status=v["status"],target=target,previous=v["previous"],old_visible=bool(v["previous"])
                 and v["previous"] in base["keys"],probe_complete=base["complete"],
                 raw_proper=tests["ham"]["has_proper"],raw_exact=tests["ham"]["exact"],
                 quote_test="kesme" in tests,quote_suffix=tests.get("kesme",{}).get("same_suffix",False),
                 draft_match=found,paths=len(t["nominal"]),draft=compact(t["nominal"]))
        (focus if addr in goal["focus"] else contrast).append(row)
    pairs=[]
    positions=[]
    groups=defaultdict(list)
    for v in old.values():
        if v["state"]=="sorgulanmadı":
            groups[v["root"],v["pos"]].append(v)
    for v in table("on_sozluk.tsv"):
        if v["state"]!="sorgulanmadı":
            continue
        word,pos=v["root"],v["pos"]
        batch=groups[word,pos]
        info=assess(word,pos,answers.get(word))
        kind="typed" if pos in lex[word] else "other_pos" if lex[word] else "missing"
        require(len(batch)==int(v["count"]) and kind==v["lexicon"] and
                len({x["document"] for x in batch})==int(v["docs"]),word)
        hist=Counter(x["status"] for x in batch)
        extra=dict(p21_types=distinct(lex[word]),**info,review=review(v,info))
        pairs.append(dict(root=word,pos=pos,lexicon=kind,count=len(batch),docs=int(v["docs"]),
            forms=int(v["forms"]),example=v["example"],address=v["address"],**extra,
            empty=hist["empty"],pos_gap=hist["pos_gap"],root_gap=hist["root_gap"]))
        positions.extend(dict(**{k:x[k] for k in ("address","document","raw","root","pos","lexicon",
                         "status","target","previous")},**extra) for x in batch)
    active={r["address"] for r in focus+contrast+positions}
    residual=sorted(set(old)-active)
    controls=dict(checks=checks,excluded=goal["excluded"],typed=sorted(v["address"] for v in table("yol_132.tsv")),
                  other=residual,contrast=sorted(goal["contrast"]),applied=False)
    require([len(x) for x in (focus,contrast,pairs,positions,residual,active)]==[18,10,416,573,34,601]
            and not active.intersection(controls["excluded"]+controls["typed"]),"Kapsam")
    save(out/"kontroller.json",controls)
    for name,rows in (("odak_18",focus),("sifat_10",contrast),("yazimlar",variants),
                      ("toplu_416",pairs),("konumlar_573",positions)):
        export(out,name+".tsv",rows)
    totals=dict(focus=len(focus),contrast=len(contrast),positions=len(positions),pairs=len(pairs),
                roots=len(answers)+len(snapshot["pending"]),answered=len(answers),pending=len(snapshot["pending"]),
                empty=sum(v["status"]=="empty" for v in focus),matched=sum(v["draft_match"] for v in focus),
                ambiguous=sum(v["paths"]>1 for v in focus),proper=sum(v["raw_proper"] for v in focus),
                quoted=sum(v["quote_test"] for v in focus),quote_suffix=sum(v["quote_suffix"] for v in focus),
                control_match=sum(v["draft_match"] for v in contrast),
                before=sum(bool(v["previous"]) for v in focus+contrast),
                preserved=sum(v["old_visible"] for v in focus+contrast),
                incomplete=sum(not v["complete"] for v in probes.values()),variants=len(variants))
    def breakdown(field):
        return {key:dict(pairs=len(sub),positions=sum(x["count"] for x in sub),
                proper=sum(x["pos"]=="PROPN" for x in sub),
                flagged=sum(x["special_review"] for x in sub),
                multi_doc=sum(x["docs"]>1 for x in sub))
                for key in sorted({v[field] for v in pairs})
                for sub in [[v for v in pairs if v[field]==key]]}
    return dict(phase="P505",source_run=RUN.name,checks=checks,totals=totals,
        states=breakdown("state"),review=breakdown("review"),local=breakdown("lexicon"),
        network={k:snapshot[k] for k in ("online","cached","added","stop")},
        groups=dict(Counter(r["group"] for r in focus)),applied=False,production_changed=False,
        training_applied=False,calibration_applied=False,sealed_test_used=False,independent_evaluation=False,
        agent_draft=True)
