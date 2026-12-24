"""Tamamlanan P506 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p506_kok_turetme_siniri.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, rows, group as label_of,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P506" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","konumlar_91.tsv","sinir_52.tsv","uyusmazlik_6.tsv","tur_12.tsv","bos_21.tsv","adaylar.tsv","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    data=read(out/"girdiler.json")
    forms=data["forms"]
    source={r["address"]:r for r in rows()}
    merged=read_tsv("konumlar_91.tsv")
    with gzip.open(out/"izler.jsonl.gz","rb") as fp:
        traces=[json.loads(line) for line in fp]
    require(len(merged)==len(source)==len(traces)==91 and
            {v["address"]:v["raw"] for v in traces}==goal["samples"]=={v["address"]:v["raw"] for v in merged}
            and set(forms)==set(goal["samples"].values()) and len(forms)==71 and data["queries"]==423,"Girdi adresleri")
    require(not any(v["applied"] for v in (goal,data,ctrl)) and not any(result[k]
            for k in ("labels_changed","model_scored","network_used")),"Yerel sınırlar")
    old_ctrl=read(RUN/"kontroller.json")
    for k,n in (("typed",132),("contrast",10),("excluded",78)):
        require(ctrl[k]==old_ctrl[k] and len(ctrl[k])==n and not set(ctrl[k]).intersection(source),k)
    exports={"sinir":"sinir_52.tsv","uyusmazlik":"uyusmazlik_6.tsv","tur":"tur_12.tsv","bos":"bos_21.tsv"}
    def verify_counts(rows_,summary):
        require(len(rows_)==summary["n"] and len({r["root"] for r in rows_})==summary["roots"] and
                Counter(r["reason"] for r in rows_)==summary["reasons"],"Grup kapsamı")
        for k,col in (("valid","valid"),("exact","original_exact"),("aligned","aligned"),("narrow","narrow"),
                      ("other_only","other_only"),("preserved","old_visible"),("nominal","nominal_match"),
                      ("conflict","context_conflict")):
            require(sum(r[col]=="True" for r in rows_)==summary[k],k)
    verify_counts(merged,totals)
    for name,file in exports.items():
        batch=read_tsv(file)
        require(batch==[v for v in merged if v["group"]==name] and
                len(batch)==prep["inventory"][name],name)
        verify_counts(batch,result["groups"][name])
    detail=read_tsv("adaylar.tsv")
    require(len(detail)==totals["links"],"Yol dökümü")
    compatible=set()
    narrow=set()
    alt=set()
    for v in detail:
        addr=v["address"]
        ref=source[addr]
        original=v["original"]
        node=forms[ref["raw"]]["nodes"][original]
        hits=[h for h in node["links"] if h["view"]==v["view"] and h["tier"]==v["tier"]
              and "+".join(h["consumed"])==v["consumed"]]
        require(hits and v["stem"]+v["rest"]==ref["raw"]
                and (original==ref["previous"])==(v["old"]=="True"),addr)
        events=json.loads(original)[2]
        mapped=json.loads(v["view"])
        cut=len(hits[0]["consumed"])
        require([m for m,_ in events[:cut]]==hits[0]["consumed"] and not any(m.startswith(
                ("CASE_","POSS_","NUMBER_","AGR_","TAM_","COP_")) for m,_ in events[:cut])
                and events[cut:]==mapped[2] and mapped[-1]==json.loads(original)[-1],addr)
        exact=mapped==json.loads(ref["target"])
        require(exact==(v["verdict"]=="tam"),addr)
        if exact and v["tier"]!="özel":
            if original==ref["previous"]:
                compatible.add(addr)
                if v["tier"]=="dar":
                    narrow.add(addr)
            else:
                alt.add(addr)
    for v in merged:
        addr=v["address"]
        ref=source[addr]
        f=forms[v["raw"]]
        valid=v["valid"]=="True"
        require(v["group"]==label_of(ref) and all(v[k]==ref[k] for k in ("raw","root","pos","target","previous","context"))
                and int(v["candidates"])==len(f["nodes"]) and (v["nominal_match"]=="True")==(ref["target"] in f["nominal"])
                and (v["aligned"]=="True")==(valid and addr in compatible)
                and (v["narrow"]=="True")==(valid and addr in narrow)
                and (v["other_only"]=="True")==(valid and addr in alt-compatible),addr)
    require(ctrl["guards"]==[v["address"] for v in merged if v["group"]!="sinir" and v["aligned"]=="True"]
            and len(ctrl["guards"])==totals["guards"] and len(ctrl["unstable"])==91-totals["valid"],"Kontrol sayısı")
    print("P506 · Makbuz, 91 adres, dört grup ve korunan ekler doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
