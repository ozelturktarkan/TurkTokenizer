"""Tamamlanan P502 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p502_ortak_isaret_maliyeti.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, P417, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P502" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar_18.tsv","degisim.tsv","etki.tsv","koruma.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    meta=read(out/"girdiler.json")
    inv=prep["inventory"]
    codes=set(goal["branches"])
    modes=goal["modes"]
    require(not any(z["applied"] for z in (ctrl,meta,cmp)) and not meta["model_scored"] and not result["model_scored"]
            and inv["controls"]==len(ctrl["rows"])==totals["controls"]==78 and ctrl["excluded"]==goal["excluded"]
            and len(set(ctrl["excluded"]))==55 and len({x["position"] for x in ctrl["rows"]})==78,"Koruma")
    require(all(x["eligibility"]=="kontrol" and not any(x[m] for m in modes) for x in ctrl["rows"]
                if x["position"] in goal["excluded"]) and
            {x["position"] for x in ctrl["rows"] if x["eligibility"]=="kontrol"}==set(goal["excluded"]),"Dışlamalar")
    require(all(meta[k]==totals[k]==inv[k] for k in ("sentences","tokens","compared"))
            and totals["compared"]==totals["present"]+totals["gap"]+totals["outside"]==295907
            and meta["cache"]==read(RUN/"girdiler.json")["cache"] and totals["stored"]==meta["stored"]
            and all(v>=0 for v in cmp["seconds"].values()),"TRAIN")
    require([x["branch"] for x in cmp["branches"]]==goal["branches"] and inv["branches"]==len(codes)==18
            and [x["mode"] for x in result["rows"]]==modes and len(modes)==4
            and cmp["links"]["total"]==423 and cmp["links"]["consensus"]==5,"Gruplar")
    counts={m:Counter() for m in modes}
    branches={b:Counter() for b in codes}
    seen=set()
    stored=0
    with gzip.open(out/"izler.jsonl.gz","rt",encoding="utf8") as trace:
        for row,old in zip(trace,lines(RUN/"izler.jsonl"),strict=True):
            s=json.loads(row)
            sid=s["sid"]
            require(sid==old["sid"] and sid not in seen,sid)
            seen.add(sid)
            positions=old["positions"]
            indices=set()
            for r in s["records"]:
                i=r["i"]
                require(0<=i<len(positions) and isinstance(positions[i],list) and i not in indices,sid)
                indices.add(i)
                stored+=1
                keys=r["keys"]
                require(keys and len(set(keys))==len(keys) and list(r["modes"])==modes,sid)
                pool=set(range(len(keys)))
                for name,field in (("full","consensus"),("possible","possible")):
                    for code,ix in r[name].items():
                        require(code in codes and ix and set(ix)<=pool and len(ix)==len(set(ix)),sid)
                        branches[code][field]+=1
                for code,v in r["context"].items():
                    parent,j=v["anchor"].rsplit("/",1)
                    j=int(j)
                    require(parent==sid and 0<=j<len(positions) and j!=i and isinstance(positions[j],list)
                            and v["ix"] and set(v["ix"])<=set(r["possible"][code]),sid)
                    branches[code]["linked"]+=1
                for m,v in r["modes"].items():
                    ix=v["paths"]
                    require(ix==sorted(set(ix)) and set(ix)<=pool and not (ix and v["conflict"]),sid)
                    counts[m]["active"]+=int(bool(ix))
                    counts[m]["single"]+=int(len(ix)==1)
                    counts[m]["conflict"]+=int(v["conflict"])
    require(len(seen)==totals["sentences"] and stored==totals["stored"],"İz kapsamı")
    for b in cmp["branches"]:
        require(all(b[k]==branches[b["branch"]][k] for k in ("consensus","possible","linked"))
                and b["strict"]<=b["linked"]<=b["possible"] and b["hit"]<=b["present"]<=b["linked"],b["branch"])
    for r in result["rows"]:
        require(all(r[k]==n for k,n in counts[r["mode"]].items()) and
                r["single"]+r["multi"]==r["active"]==r["present"]+r["gap"]+r["outside"] and
                r["single_hit"]<=r["hit"]<=r["present"] and r["wrong_single"]<=r["present"]-r["hit"] and
                r["corrected"]+r["harmed"]<=r["selector"]<=r["single"],r["mode"])
    for a,b,x in zip(result["rows"][:-1],result["rows"][1:],cmp["effects"],strict=True):
        require(x["before"]==a["mode"] and x["after"]==b["mode"] and
                a["active"]+x["added"]-x["removed"]==b["active"] and a["hit"]+x["gain"]-x["loss"]==b["hit"] and
                a["conflict"]+x["new_conflict"]-x["resolved"]==b["conflict"],a["mode"])
    for name,n in (("kosullar.tsv",4),("dallar_18.tsv",18),("degisim.tsv",totals["changes"]),
                   ("etki.tsv",3),("koruma.tsv",78)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            reader=csv.reader(f,delimiter="\t")
            width=len(next(reader))
            size=0
            for row in reader:
                require(len(row)==width,name)
                size+=1
            require(size==n,name)
    print("P502 makbuzu, TRAIN izleri, dört koşul, 18 dal ve 78 kontrol doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
