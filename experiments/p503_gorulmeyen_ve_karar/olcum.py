"""Kayıtlı öneriler için kapsam, eşleşme ve zorunlu seçimin olası etkisi."""
from collections import Counter
import csv
import gzip
import io
import json
from .bag import GROUPS,FAMILY,CHAIN,MODES
from .dosya import atomic,save
from .hazirla import read,require,HERE,RUN,ARCH,P436


def table(path,rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v)
                    for k,v in r.items()})
    atomic(path,buf.getvalue().encode("utf-8-sig"))


def stats(label,rows):
    valid=[r for r in rows if r["comparable"]]
    status=Counter(r["status"] for r in valid)
    old=Counter(r["selector"] for r in valid)
    return dict(group=label,n=len(rows),valid=len(valid),documents=len({r["document"] for r in valid}),
        roots=len({r["root"] for r in valid}),forms=len({r["fold"] for r in valid}),
        unique=len({(r["signature"],r["slot"]) for r in valid}),present=status["unique"]+status["multiple"],
        matched=old["match"],different=old["different"],absent=old["absent"],no_choice=old["no_choice"],
        root_hit=sum(r["proposal_root"] for r in valid),typed_hit=sum(r["proposal_typed"] for r in valid),
        positive_shape=sum(r["positive_shape"] for r in valid),eligible=sum(r["eligibility"]=="uygun" for r in valid))


def risk(label,rows,mode):
    vals=[r["modes"][mode] for r in rows if r["comparable"]]
    freq=Counter(x[2] for x in vals)
    return dict(group=label,mode=mode,valid=len(vals),active=sum(n>0 for n,_,_ in vals),
        single=sum(n==1 for n,_,_ in vals),hit=sum(y for _,y,_ in vals),
        conflict=sum(n<0 for n,_,_ in vals),tracked=sum(freq[x] for x in ("koru","duzelt","boz","yanlis")),
        preserved=freq["koru"],corrected=freq["duzelt"],harmed=freq["boz"],still_wrong=freq["yanlis"],
        net=freq["duzelt"]-freq["boz"])


def summarize(out,checks):
    meta=read(out/"girdiler.json")
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        rows=[json.loads(x) for x in f]
    fresh=[r for r in rows if r["surface"]=="new" and r["comparable"]]
    controls=[r for r in rows if r["control"]]
    buckets={g:[r for r in rows if r["group"]==g] for g in GROUPS}
    narrow=[r for r in fresh if r["narrow"]]
    require({v["address"] for v in narrow}=={v["address"] for v in read(P436/"desen_kesisimi.json")["details"]
            if v["seen_pattern"]},"P436 dar kesit")
    special=dict(tumu=rows,yeni=fresh,dar=narrow,
            yeni_sozluk_siki=[r for r in buckets["yeni_kok_sozluk"] if r["family"]=="yeni"],
            yeni_yok_siki=[r for r in buckets["yeni_kok_yok"] if r["family"]=="yeni"],
            kontroller=controls,kontrol_haric=[r for r in rows if not r["control"]])
    samples={**buckets,**special}
    summary=[stats(k,rs) for k,rs in samples.items()]
    index={x["group"]:x for x in summary}
    old=read(ARCH/"result.json")["groups"]
    for k,g in (("tumu","all"),("yeni","new"),("bilinen","seen"),("yeni_kok_sozluk","root_typed"),
                ("yeni_kok_baska_tur","root_other_pos"),("yeni_kok_yok","root_missing")):
        v,w=index[k],old[g]
        require(all(v[t]==w[t] for t in ("valid","present","roots","forms","documents","unique"))
             and v["matched"]==w["choice"].get("match",0) and v["root_hit"]==w["matched_roots"],k)
    require(sum(index[k]["valid"] for k in GROUPS[2:])==len(fresh) and
            sum(index[k]["n"] for k in GROUPS)==len(rows),"Ayrık gruplar")
    cells=[stats(fam+"/"+typ,[r for r in fresh if r["family"]==fam and r["chain"]==typ])
           for fam in FAMILY for typ in CHAIN]
    roles=[stats(role,[r for r in fresh if r["role"]==role]) for role in ("fit","threshold","assessment")]
    risks=[risk(k,rs,m) for k,rs in samples.items() for m in MODES]
    past=read(RUN/"result.json")["rows"]
    for r in past:
        a=next(x for x in risks if x["group"]=="tumu" and x["mode"]==r["mode"])
        require((a["tracked"],a["corrected"],a["harmed"])==(r["selector"],r["corrected"],r["harmed"]),r["mode"])
    table(out/"gruplar.tsv",summary)
    table(out/"kok_ve_zincir.tsv",cells)
    table(out/"roller.tsv",roles)
    table(out/"etki.tsv",risks)
    changes=[]
    for r in rows:
        n,hit,code=r["modes"]["yol"]
        if r["comparable"] and (code in ("boz","duzelt","ertele") or r["narrow"] or
                               (r["surface"]=="new" and r["selector"]!="match")):
            changes.append(dict(address=r["address"],raw=r["raw"],role=r["role"],root=r["root"],
                group=r["group"],family=r["family"],chain=r["chain"],narrow=r["narrow"],control=r["control"],
                status=r["status"],old=r["selector"],count=n,hit=hit,change=code,branches=",".join(r["branches"])))
    table(out/"inceleme.tsv",changes)
    save(out/"kontroller.json",dict(checks=checks,excluded=read(HERE/"hedefler.json")["excluded"],
         controls=[r["address"] for r in controls],applied=False))
    totals=dict(meta["counts"],traced=len(changes),control_overlap=len(controls),pairs=len(meta["shared"]))
    cmp=dict(totals=totals,risks=risks,cells=cells,roles=roles,applied=False)
    save(out/"karsilastirma.json",cmp)
    return dict(phase="P503",source_run=RUN.name,archive=ARCH.name,totals=totals,checks=checks,
        rows=summary,comparison=cmp,agent_draft=True,independent_evaluation=False,applied=False,
        training_applied=False,model_scored=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
