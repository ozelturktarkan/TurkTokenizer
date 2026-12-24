"""Tamamlanan P520 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p520_yinelemeli_denetim.hazirla import (
    A1, HERE, ROOT, RUN, PREV, BASE, table, SPLIT, digest, read, require,
)


from experiments.p511_bulunma_iyelik.olcum import cell


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P520" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'girdiler.json', 'turlar.tsv', 'SONUC.md', 'dallar_18.tsv', 'izler.jsonl.gz', 'kontroller.json', 'degisimler.tsv', 'kisi.tsv', 'sureler.tsv', 'koruma.tsv', 'result.json'}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    inputs=read(out/"girdiler.json")
    require(inputs["source_run"]==BASE.name and not result["model_scored"] and not result["labels_changed"]
            and ctrl["traces_equal"] and ctrl["rollback"] and not ctrl["applied"] and not ctrl["labels_changed"]
            and not inputs["applied"] and not inputs["model_scored"],"Kapsam")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Kaynak sayıları")
    require(all(totals[k]==inputs[k] for k in ("traced","eligible","linked","shared","outside_mask"))
            and totals["traced"]==inputs["overlap"]+inputs["outside_mask"],"Alanlar")
    def same(name,rows):
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in rows],name)
    same("turlar.tsv",result["groups"])
    same("koruma.tsv",result["protection"])
    same("kisi.tsv",result["persons"])
    timing=inputs["timing"]
    require(timing["rollback"] and timing["repeats"]==3 and len(timing["steps"])==6,"Zamanlar")
    same("sureler.tsv",[{k:v for k,v in s.items() if not k.endswith("_samples")} for s in timing["steps"]])
    codes="ABCDEF"
    require("".join(r["mode"] for r in result["groups"])==codes and
            "".join(r["mode"] for r in result["protection"])==codes,"Koşul sırası")
    decisions={k:Counter() for k in codes}
    linked=Counter()
    old_rows={}
    steps=Counter()
    changed=0
    with gzip.open(out/"izler.jsonl.gz","rb") as fp:
        for n,batch in enumerate(map(json.loads,fp),1):
            for row in batch["records"]:
                if not row["eligible"]:
                    require("results" not in row,"Kapsam dışı")
                    continue
                linked.update(row["votes"].keys())
                paths=row["results"]
                require(list(paths)==list(codes),"Karar sırası")
                for k,p in paths.items():
                    decisions[k]["silent" if not p else "conflict" if p==["!"] else "single" if len(p)==1 else "multi"]+=1
                for k,j in zip(codes,"BCDEFA"):
                    steps[k]+=int(paths[k]!=paths[j])
                if any(p!=paths["A"] for p in paths.values()):
                    a=f"{batch['sid']}/{row['i']}"
                    require(a not in old_rows,a)
                    old_rows[a]=paths
                    changed+=1
    require(n==totals["sentences"] and changed==totals["changes"],"Öneri izi")
    branch=read_tsv("dallar_18.tsv")
    require(len(branch)==18 and sorted(linked)==goal["branches"] and
            linked=={r["branch"]:int(r["linked"]) for r in branch},"18 dal")
    for row in read_tsv("degisimler.tsv"):
        require({k:json.loads(row[k]) for k in codes}==old_rows.pop(row["address"]),"Değişen yollar")
    require(not old_rows,"Eksik değişiklik")
    for g,p,k,j,s in zip(result["groups"],result["protection"],codes,"BCDEFA",timing["steps"],strict=True):
        c=decisions[k]
        c["silent"]+=totals["empty"]
        require(sum(c.values())==totals["eligible"] and all(g[f]==c[f] for f in ("silent","conflict","single","multi"))
                and g["active"]==g["single"]+g["multi"]==g["present"]+g["gap"]+g["outside"]
                and g["single_hit"]+g["wrong_single"]<=g["single"],k+" kararlar")
        require(g["single_hit"]==result["groups"][0]["single_hit"]+g["gain"]-g["loss"] and
                g["wrong_single"]==result["groups"][0]["wrong_single"]+g["new_wrong"]-g["fixed_wrong"],k+" farklar")
        require(s["start"]==k and s["end"]==j and s["different"]==0 and
                steps[k]==s["changed"]<=s["revisit"]<=s["all"]==totals["eligible"] and
                all(len(s[f+"_samples"])==3 and sorted(s[f+"_samples"])[1]==s[f+"_s"]>=0
                    for f in ("full","delta")),k+" süre")
        require(p["person_loss"]<=p["persons"]<=totals["protected"] and
                p["adv_loss"]<=p["adverbs"]<=totals["adverbs"] and p["old_risk"]<=p["old_panel"]<=totals["matched_panel"]
                and (k in "AB" or p["person_loss"]==0),k+" koruma")
    require([r["stage"] for r in result["persons"]]==["P514","P515","P516","P517"] and
            all(r["right"]+r["wrong"]+r["silent"]==totals["paired"] for r in result["persons"])
            and result["persons"][-1]["right"]==totals["protected"],"Kişi tablosu")
    print("P520 · Kayıtlar doğrulandı",flush=True)
