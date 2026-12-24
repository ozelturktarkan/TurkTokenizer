"""Tamamlanan P505 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p505_tdk_toplu_denetim.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out,receipt):
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P505" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","tdk.json","odak_18.tsv","sifat_10.tsv","yazimlar.tsv","toplu_416.tsv","konumlar_573.tsv","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    from experiments.p505_tdk_toplu_denetim.hazirla import table
    from experiments.p505_tdk_toplu_denetim.sorgu import checksum
    snap=read(out/"tdk.json")
    answers=snap["answers"]
    require(snap["preparation"]==rc["preparation"] and snap["checksum"]==checksum(answers)
            and set(answers)<=set(goal["queries"]) and len(answers)==snap["cached"]+snap["added"]==totals["answered"]
            and snap["pending"]==[w for w in goal["queries"] if w not in answers]
            and len(snap["pending"])==totals["pending"]==409-len(answers)
            and receipt.name==("receipt.partial.json" if snap["pending"] else "receipt.json")
            and (snap["online"] or not snap["added"]),"Yanıt kapsamı")
    for word,entry in answers.items():
        require(entry["query"]==word and len(entry["sha256"])==64 and
                entry["status"]==("OK" if entry["headwords"] else "NO_RESULT"),word)

    def rows(name):
        with (out/(name+".tsv")).open(encoding="utf-8-sig",newline="") as f:
            return list(csv.DictReader(f,delimiter="\t"))

    focus,contrast,variants,pairs,bulk=[rows(n) for n in ("odak_18","sifat_10","yazimlar","toplu_416","konumlar_573")]
    old={v["address"]:v for v in table("konumlar_635.tsv")}
    require([len(x) for x in (focus,contrast,pairs,bulk)]==[18,10,416,573] and len(variants)==totals["variants"]
            and {x["address"]:x["raw"] for x in focus}==goal["focus"]
            and {x["address"]:x["raw"] for x in contrast}==goal["contrast"]
            and Counter(x["status"] for x in focus)=={"empty":16,"pos_gap":2}
            and Counter(x["root"] for x in focus)=={"mevlevihane":17,"melami":1}
            and all(x["pos"]=="ADJ" and x["draft_match"]=="False" for x in contrast),"Odak konumları")
    active={v["address"] for v in focus+contrast+bulk}
    require(len(active)==601 and sorted(set(old)-active)==ctrl["other"] and len(ctrl["other"])==34
            and sorted(v["address"] for v in table("yol_132.tsv"))==ctrl["typed"]
            and ctrl["excluded"]==goal["excluded"] and not active.intersection(ctrl["typed"]+ctrl["excluded"])
            and not ctrl["applied"],"Ayrı kontroller")
    raw=[v for v in variants if v["variant"]=="ham"]
    require(len(raw)==28 and {x["address"]:x["form"] for x in raw}=={**goal["focus"],**goal["contrast"]},
            "Ham biçimler")
    for x in focus+contrast+bulk:
        before=old[x["address"]]
        require(all(x[k]==before[k] for k in ("raw","root","pos","status","target","previous")),x["address"])
    for x in focus+contrast:
        paths=json.loads(x["draft"])
        require(int(x["paths"])==len(paths) and (x["draft_match"]=="True")==
                (json.loads(x["target"]) in paths),x["address"])
    require(sum(x["draft_match"]=="True" for x in focus)==totals["matched"]
            and sum(int(x["paths"])>1 for x in focus)==totals["ambiguous"]
            and sum(x["old_visible"]=="True" for x in focus+contrast)==totals["preserved"],"Yol sayımı")
    freq=Counter((v["root"],v["pos"]) for v in bulk)
    require(len(freq)==416 and freq=={(v["root"],v["pos"]):int(v["count"]) for v in pairs}
            and {v["root"] for v in pairs}==set(goal["queries"])
            and sum(v["pos"]=="PROPN" for v in pairs)==88 and sum(v["pos"]=="PROPN" for v in bulk)==149
            and all((v["state"]=="bekliyor")== (v["root"] not in answers) for v in pairs+bulk),"Çiftler")
    for field,group in (("state","states"),("review","review"),("lexicon","local")):
        for items,column in ((pairs,"pairs"),(bulk,"positions")):
            require(Counter(v[field] for v in items)=={k:r[column] for k,r in result[group].items()},field)
    print("P505 · Konumlar, ayrılan gruplar, TDK kapsamı, makbuz ve sayımlar doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out,out/("receipt.json" if (out/"receipt.json").is_file() else "receipt.partial.json"))
