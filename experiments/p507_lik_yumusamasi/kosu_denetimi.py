"""Tamamlanan P507 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p507_lik_yumusamasi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, rows, focus,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P507" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","ek_ciftleri.tsv","fiziksel_izler.tsv","konumlar_91.tsv","hedef_7.tsv","kontrol_84.tsv","degisenler.tsv","kontroller.json","result.json","SONUC.md"}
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
    base=read(RUN/"girdiler.json")
    before={v["address"]:v for v in rows()}
    merged=read_tsv("konumlar_91.tsv")
    main=focus()
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        traced=[json.loads(line) for line in f]
    require(len(merged)==len(traced)==len(before)==91 and
            {v["address"]:v["raw"] for v in merged}==goal["samples"]=={v["address"]:v["raw"] for v in traced}
            and set(data["forms"])==set(base["forms"])==set(goal["samples"].values())
            and data["queries"]==423 and not any(v["applied"] for v in (goal,data,ctrl)) and
            not any(result[k] for k in ("labels_changed","network_used","model_scored")),"Adres ve kaynak")
    target_rows=[v for v in merged if v["address"] in main]
    controls=[v for v in merged if v["address"] not in main]
    require(len(target_rows)==7 and len(controls)==84 and ctrl["main"]==sorted(main)
            and ctrl["controls"]==sorted(set(before)-main)
            and target_rows==read_tsv("hedef_7.tsv") and controls==read_tsv("kontrol_84.tsv")
            and [r for r in merged if r["any_change"]=="True"]==read_tsv("degisenler.tsv"),"7 + 84")
    prior=read(RUN/"kontroller.json")
    require(all(ctrl[k]==prior[k] for k in ("typed","excluded","contrast","conflicts"))
            and ctrl["changed_matches"]==[v["address"] for v in controls if v["match_changed"]=="True"]
            and ctrl["changed_views"]==[v["address"] for v in controls if v["any_change"]=="True"],"Kontroller")
    pairs=data["pairs"]
    table=read_tsv("ek_ciftleri.tsv")
    require(len(table)==len(pairs)==8 and {v["soft_id"]:v["hard_id"] for v in table}==
            {k:v["hard_id"] for k,v in pairs.items()},"Çiftler")
    detail=read_tsv("fiziksel_izler.tsv")
    require(len(detail)==totals["traces"] and len(detail)==sum(len(data["forms"][v["raw"]]["traces"]) for v in merged),
            "Fiziksel izler")
    for v in merged:
        addr=v["address"]
        ref=before[addr]
        form=data["forms"][v["raw"]]
        nodes=base["forms"][v["raw"]]["nodes"]
        require(v["scope"]==("hedef" if addr in main else "kontrol")
                and all(v[k]==ref[k] for k in ("raw","target","previous","source","group","context","document"))
                and form["routes"]=={k:n["routes"] for k,n in nodes.items()}
                and v["raw_exact"]=="False" and v["selected_before"]==ref["aligned"],addr)
        printed=[j for j in detail if j["address"]==addr]
        require(len(printed)==len(form["traces"])==int(v["records"]),addr)
        baseline={(k,h["view"]) for k,n in nodes.items() for h in n["links"] if h["tier"]!="özel"}
        additions=set()
        for witness,trace in zip(printed,form["traces"],strict=True):
            original=trace["original"]
            require(original in nodes and witness["original"]==original and witness["record"]==trace["record"]
                    and witness["view"]==trace["view"] and witness["raw"]==v["raw"]
                    and (witness["chosen"]=="True")== (original==ref["previous"])
                    and (witness["matches"]=="True")== (trace["view"]==ref["target"])
                    and trace["base"]+trace["suffix"]+trace["rest"]==v["raw"],addr)
            if not trace["view"]:
                continue
            pair=pairs[trace["record"]]
            old=json.loads(original)
            proposed=json.loads(trace["view"])
            cut=trace["cut"]
            require(pair["hard_id"]==trace["partner"] and trace["mid"]==pair["mid"]
                    and trace["output"]==pair["output"]=="NOUN" and trace["next_char"] in set("aeıioöuü")
                    and old[2][cut-1]==[pair["mid"],"NOUN"] and proposed[:2]==[trace["lemma"],"NOUN"]
                    and not any(m.startswith(("NUMBER_","CASE_","POSS_","AGR_","TAM_","COP_")) for m,_ in old[2][:cut])
                    and proposed[2:]==[old[2][cut:],old[3]] and trace["ids"] and "1" not in trace["flags"],addr)
            additions.add((original,trace["view"]))
        prior_hits={k for k,h in baseline if h==ref["target"]}
        now={k for k,h in baseline|additions if h==ref["target"]}
        selected=ref["previous"]
        require((v["selected_after"]=="True")== (selected in now)
                and set(json.loads(v["old_keys"]))==prior_hits-{selected}
                and set(json.loads(v["new_keys"]))==now-{selected}
                and (v["match_changed"]=="True")== (prior_hits!=now)
                and (v["alt_changed"]=="True")== (prior_hits-{selected}!=now-{selected})
                and (v["any_change"]=="True")== bool(additions-baseline)
                and set(map(tuple,json.loads(v["added_views"])))==additions-baseline,addr)
    def check_counts(batch,summary):
        require(len(batch)==summary["n"],"Grup büyüklüğü")
        for label,col in (("before","selected_before"),("after","selected_after"),("changed","match_changed"),
                          ("any_change","any_change"),("alt_changed","alt_changed"),("visible","visible"),
                          ("raw_exact","raw_exact"),("lost","prior_lost"),("new_selected","added_selected")):
            require(sum(r[col]=="True" for r in batch)==summary[label],label)
        for side in ("before","after"):
            require(sum(r[side]=="yalnız başka aday" for r in batch)==summary["other_"+side]
                    and summary[side]+summary["other_"+side]==summary[side+"_any"],side)
    check_counts(merged,totals)
    check_counts(target_rows,result["scope"]["hedef"])
    check_counts(controls,result["scope"]["kontrol"])
    check_counts([r for r in merged if r["group"]=="sinir"],result["scope"]["sinir"])
    for category,counts in result["groups"].items():
        check_counts([r for r in controls if r["group"]==category],counts)
    print("P507 · Makbuz, sekiz ek çifti, yedi hedef ve 84 kontrol doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
