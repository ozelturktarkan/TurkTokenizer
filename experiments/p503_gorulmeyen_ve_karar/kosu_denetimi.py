"""Tamamlanan P503 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p503_gorulmeyen_ve_karar.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, ARCH, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P503" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","gruplar.tsv","kok_ve_zincir.tsv","roller.tsv","etki.tsv","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    meta=read(out/"girdiler.json")
    require(not any(z["applied"] for z in (meta,ctrl,cmp,goal)) and not meta["model_scored"]
            and not result["model_scored"] and result["archive"]==goal["archive"]==ARCH.name,"Ölçüm sınırı")
    require(meta["counts"]==goal["expected"] and all(totals[k]==prep["inventory"][k]==n
            for k,n in meta["counts"].items()) and meta["excluded"]==11 and meta["excluded_words"]==21
            and not meta["authored_hits"] and len(meta["shared"])==6 and
            not any(y for x in meta["shared"].values() for y in x.values()),"Bölüm örtüşmesi")
    require(ctrl["excluded"]==goal["excluded"] and len(set(ctrl["excluded"]))==55 and
            set(ctrl["controls"]).isdisjoint(ctrl["excluded"]) and sorted(ctrl["controls"])==meta["control_overlap"]
            and len(ctrl["controls"])==totals["control_overlap"],"Kontrol konumları")
    seen=set()
    counts=Counter()
    fresh=Counter()
    effects={m:Counter() for m in goal["modes"]}
    groups=Counter()
    with gzip.open(out/"izler.jsonl.gz","rb") as data,gzip.open(ARCH/"bicimler.jsonl.gz","rb") as source:
        for x,y in zip(data,source,strict=True):
            r,v=json.loads(x),json.loads(y)
            k=r["address"]
            require(k not in seen and k not in ctrl["excluded"] and
                    all(r[field]==v[field] for field in ("address","raw","signature","slot","role","document",
                    "gold_key","proposal_key","selector","status","comparable","surface")),k)
            seen.add(k)
            groups[r["group"]]+=1
            counts["valid"]+=int(v["comparable"])
            counts["narrow"]+=int(r["narrow"])
            counts["new"]+=int(r["surface"]=="new")
            require(r["control"]==(k in ctrl["controls"]) and list(r["modes"])==goal["modes"],k)
            if v["surface"]=="new" and v["comparable"]:
                require(not v["feature"] and not v["positive"]["form"],k)
                fresh[r["family"]+"/"+r["chain"]]+=1
            for m,(n,hit,change) in r["modes"].items():
                require(n>=-1 and (not hit or (n>0 and v["status"] in ("unique","multiple"))) and
                        (r["eligibility"]=="uygun" or n==0),k)
                if n==1 and v["selector"] in ("match","different"):
                    expected_change=("koru" if hit else "boz") if v["selector"]=="match" else ("duzelt" if hit else "yanlis")
                    effects[m][change]+=1
                else:
                    expected_change="ertele" if n==-1 else "yok"
                require(change==expected_change,k)
    require(len(seen)==totals["positions"]==32385 and counts["valid"]==totals["valid"]==31231 and
            counts["narrow"]==totals["narrow"]==223 and counts["new"]==totals["new"]==6024 and
            sum(fresh.values())==totals["fresh"]==5733,"İç kayıt sayıları")
    panel={r["group"]:r for r in result["rows"]}
    require(len(panel)==len(result["rows"])==16 and all(panel[k]["n"]==v for k,v in groups.items())
            and panel["dar"]["matched"]==198 and panel["dar"]["present"]==216
            and panel["yeni"]["matched"]==4620 and panel["yeni"]["absent"]==767
            and panel["yeni"]["different"]==346 and panel["yeni_kok_yok"]["valid"]==383,"Kaynak karşılaştırması")
    require(len(cmp["cells"])==16 and all(r["valid"]==fresh[r["group"]] for r in cmp["cells"])
            and sum(r["valid"] for r in cmp["roles"])==totals["fresh"],"Alt gruplar")
    for r in result["rows"]+cmp["roles"]+cmp["cells"]:
        require(r["matched"]+r["different"]+r["no_choice"]==r["present"]==r["valid"]-r["absent"]
                and r["matched"]<=r["typed_hit"]<=r["root_hit"]<=r["valid"],r["group"])
    require({(r["group"],r["mode"]) for r in cmp["risks"]}=={(g,m) for g in panel for m in effects},"Koşullar")
    for r in cmp["risks"]:
        require(r["net"]==r["corrected"]-r["harmed"] and r["valid"]==panel[r["group"]]["valid"]
                and r["tracked"]==r["corrected"]+r["harmed"]+r["preserved"]+r["still_wrong"]
                and r["tracked"]<=r["single"]<=r["active"]<=r["valid"],r["group"])
        if r["group"]=="tumu":
            x=effects[r["mode"]]
            require((r["tracked"],r["corrected"],r["harmed"])==(sum(x.values()),x["duzelt"],x["boz"]),r["mode"])
    for name,rows in (("gruplar.tsv",result["rows"]),("kok_ve_zincir.tsv",cmp["cells"]),
                      ("roller.tsv",cmp["roles"]),("etki.tsv",cmp["risks"])):
        with (out/name).open(encoding="utf-8-sig",newline="") as stream:
            require(list(csv.DictReader(stream,delimiter="\t"))==[{k:str(v) for k,v in r.items()} for r in rows],name)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        addresses=[r["address"] for r in csv.DictReader(stream,delimiter="\t")]
    require(len(addresses)==len(set(addresses))==totals["traced"] and set(addresses)<=seen,"İnceleme")
    print("P503 makbuzu, P436 ve P502 kayıtları, kök ve zincir grupları doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
