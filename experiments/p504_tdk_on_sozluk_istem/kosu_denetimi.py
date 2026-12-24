"""Tamamlanan P504 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p504_tdk_on_sozluk_istem.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, P502_CTR, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P504" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","on_sozluk.tsv","konumlar_635.tsv","yol_132.tsv","istemler.tsv","baglar.tsv","etki.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    meta=read(out/"girdiler.json")
    inv=prep["inventory"]
    require(not any(z["applied"] for z in (meta,ctrl,goal,cmp)) and
            not any(result[k] for k in ("network_used","labels_changed","model_scored")) and
            not meta["model_scored"] and all(totals[k]==inv[k]==v for k,v in goal["expected"].items()),"Sınırlar")
    def grid(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f,delimiter="\t"))
            require(all(None not in r and None not in r.values() for r in rows),name)
            return rows
    def verify_table(name,rows):
        require(grid(name)==[{k:str(v) for k,v in r.items()} for r in rows],name)
    verify_table("etki.tsv",cmp["effects"])
    vocab=grid("on_sozluk.tsv")
    main=grid("konumlar_635.tsv")
    rest=grid("yol_132.tsv")
    verbs=grid("istemler.tsv")
    links=grid("baglar.tsv")
    require(len(vocab)==431 and len(main)==635 and len(rest)==ctrl["typed"]==132
            and len(verbs)==len(meta["profiles"])==15 and len(links)==totals["observed"]==meta["observed"],"Tablolar")
    held=set(goal["excluded"])
    require(len(held)==78 and meta["held"]==goal["excluded"]==ctrl["excluded"] and
            held=={x["position"] for x in read(P502_CTR)["rows"]},"Kontroller")
    with gzip.open(RUN/"izler.jsonl.gz","rb") as f:
        old=[json.loads(line) for line in f]
    gaps={r["address"]:r for r in old if r["surface"]=="new" and r["comparable"] and r["selector"]=="absent"}
    require(len(gaps)==767 and len(old)==32385 and not held.intersection(gaps)
            and {v["address"] for v in main+rest}==set(gaps),"P503 eşleme")
    for v in main+rest:
        orig=gaps[v["address"]]
        require(v["lexicon"]==orig["lexicon"] and v["pos"]==orig["pos"] and v["target"]==orig["gold_key"]
                and (v["lexicon"]=="typed")==("state" not in v),v["address"])
    require(Counter(v["lexicon"] for v in main)=={"missing":430,"other_pos":205}
            and len({v["document"] for v in main})==48 and len({v["root"] for v in main})==423,"Sözlük")
    actual=Counter((r["root"],r["pos"],r["state"]) for r in main)
    require(actual=={(v["root"],v["pos"],v["state"]):int(v["count"]) for v in vocab} and
            len({(v["root"],v["pos"]) for v in vocab})==431,"Çift sayısı")
    require(result["rows"]==cmp["rows"] and Counter(r["state"] for r in main)==
            {r["state"]:r["positions"] for r in result["rows"]} and Counter(r["state"] for r in vocab)==
            {r["state"]:r["pairs"] for r in result["rows"]} and
            sum(v["state"]=="tür destekli" for v in main)==totals["supported"] and
            sum(v["state"]=="tür destekli" for v in vocab)==totals["supported_pairs"] and
            sum(v["state"]=="sorgulanmadı" for v in vocab)==totals["unchecked"],"Sözlük desteği")
    index={r["address"]:r for r in links}
    require(len(index)==len(links),"Bağ tekrarı")
    seen=set()
    tokens=0
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        for line in f:
            sent=json.loads(line)
            sid=sent["sid"]
            require(sid not in seen,sid)
            seen.add(sid)
            tokens+=sent["size"]
            for r in sent["records"]:
                i=r["i"]
                addr=f"{sid}/{i}"
                link=index.pop(addr)
                right=f"{sid}/{i+1}"
                require(0<=i<sent["size"]-1 and addr not in held and right not in held
                        and link["right_address"]==right and set(r["stems"])<=meta["profiles"].keys()
                        and r["right_ix"] and set(r["right_ix"])<=set(range(len(r["verbs"]))),addr)
                common=r["support"]["ortak"]
                broad=r["support"]["genis"]
                require(set(common)<=set(broad)<=set(range(len(r["keys"]))) and
                        (not common or r["unified"]) and len(common)==int(link["ortak"])
                        and len(broad)==int(link["genis"]),addr)
    require(not index and len(seen)==meta["sentences"]==inv["sentences"] and
            tokens==meta["tokens"]==inv["tokens"] and meta["observed"]<=meta["pairs"]<=meta["eligible"],"TRAIN")
    effects={(v["group"],v["mode"]):v for v in cmp["effects"]}
    require(len(effects)==14,"Etki grupları")
    for v in cmp["effects"]:
        require(v["active"]==v["single"]+v["multi"]==v["present"]+v["gap"]+v["outside"]
                and v["joint"]<=v["hit"]<=v["present"] and v["joint"]<=v["right_hit"]<=v["active"]
                and v["corrected"]+v["harmed"]<=v["tracked"]<=v["single"] and
                v["net"]==v["corrected"]-v["harmed"],v["group"])
    for mode in ("genis","ortak"):
        full=effects["TRAIN",mode]
        require(full["n"]+effects["dışlanan",mode]["n"]==len(links),"Bağ sayısı")
        for field in set(full)-{"group","mode"}:
            require(full[field]==effects["öğrenme",mode][field]+effects["iç",mode][field],field)
        live=[v for v in links if v["role"]!="dışlanan"]
        freq=Counter(v[mode+"_effect"] for v in live)
        require(sum(int(v[mode])>0 for v in live)==full["active"] and
                (freq["düzeltme"],freq["bozulma"])==(full["corrected"],full["harmed"]),"Kıyas")
    print("P504 kaynak, ön sözlük, TRAIN komşulukları ve etki tabloları doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
