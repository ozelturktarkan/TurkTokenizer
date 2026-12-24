"""Tamamlanan P521 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p521_dort_dal_uyumu.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P521" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'ana_11613.tsv', 'degisimler.tsv', 'SONUC.md', 'kontroller.json', 'result.json', 'kosullar.tsv', 'celiski_100.tsv', 'girdiler.json', 'koruma_5038.tsv', 'dallar.tsv', 'izler.jsonl.gz'}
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
    require(inputs["phase"]=="P521" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"E ve korumalar")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(len(groups)==21 and modes==["E","dar","genis"],"Koşul sayısı")
    def index(name):
        rows=read_tsv(name)
        require(len(rows)==len({r["address"] for r in rows}),name)
        return {r["address"]:r for r in rows}
    main=index("ana_11613.tsv")
    keep=index("koruma_5038.tsv")
    changed=index("degisimler.tsv")
    conflict=index("celiski_100.tsv")
    require(len(main)==11613 and len(keep)==5038 and len(changed)==totals["changes"] and
            len(conflict)==100 and len(conflict.keys() & main.keys())==11,"Tablo kapsamı")
    require(keep=={a:r for a,r in main.items() if r["E_state"]=="doğru"} and
            changed=={a:r for a,r in main.items() if r["E"]!=r["dar"] or r["E"]!=r["genis"]},"Tablo içerikleri")
    require(conflict.keys()=={r["adres"] for r in table(PREV/"celiski_incelemesi_100.tsv")},"Eski çelişkiler")
    stats={k:Counter() for k in groups}
    count=records=0
    seen=set()
    clashes=set()
    with gzip.open(out/"izler.jsonl.gz","rb") as fp, gzip.open(RUN/"izler.jsonl.gz","rb") as ref:
        for n,(batch,old) in enumerate(zip(map(json.loads,fp),map(json.loads,ref),strict=True),1):
            sid=batch["sid"]
            before={r["i"]:r for r in old["records"] if r["eligible"]}
            used=set(batch["used"])
            require(sid==old["sid"] and len(used)==len(batch["used"]) and before.keys()<=used,sid)
            count+=len(used)
            for row in batch["records"]:
                records+=1
                a=f"{sid}/{row['i']}"
                b=before.pop(row["i"])
                require(row["raw"]==b["raw"] and row["E"]==b["results"]["E"],a+" eski iz")
                code=row["branch"]
                if code:
                    require(a in main and main[a]["branch"]==code and list(b["votes"])==[code] and
                            main[a]["raw"]==cell(row["raw"]) and a not in seen,a+" dal")
                    seen.add(a)
                else:
                    require(row["E"]==row["dar"]==row["genis"],a+" diğer konumlar")
                if row["E"]==["!"]:
                    require(a in conflict and all(row[k]==json.loads(conflict[a][k])==["!"] for k in modes),a+" çelişki")
                    clashes.add(a)
                for k in modes:
                    v=row[k]
                    kind="silent" if not v else "conflict" if v==["!"] else "single" if len(v)==1 else "multi"
                    if code:
                        line=main[a]
                        require(v==json.loads(line[k]) and (v==row["E"] or not v or
                                (len(v)==1 and all(v[0] in z["options"] for z in row["notes"]) and
                                (not row["allowed"] or v[0] in row["allowed"]))),a+" rakip")
                        label={"silent":"sessiz","conflict":"çelişki","multi":"çoklu"}.get(kind)
                        if kind=="single":
                            label=("ölçülemedi" if line["status"] not in ("unique","multiple") else
                                   "doğru" if v[0]==line["gold"] else "yanlış")
                        require(label==line[k+"_state"],a+" durum")
                    for scope in (("tümü","ana",code) if code else ("tümü","diğer")):
                        c=stats[scope,k]
                        c[kind]+=1
                        if code:
                            c["retained"]+=int(a in keep and v==row["E"])
                            c["fixed"]+=int(line["E_state"]=="yanlış" and label=="doğru")
                            c["deferred"]+=int(line["E_state"]=="yanlış" and label=="sessiz")
                            c["single_hit"]+=int(label=="doğru")
                            c["wrong_single"]+=int(label=="yanlış")
            require(not before,sid+" eksik iz")
    require(n==totals["sentences"] and count==totals["eligible"] and records==totals["records"] and
            seen==main.keys() and clashes==conflict.keys(),"Kapanış")
    for (scope,k),c in stats.items():
        g=groups[scope,k]
        if scope in ("tümü","diğer"):
            c["silent"]+=totals["empty"]
        else:
            require(all(g[f]==c[f] for f in ("retained","fixed","deferred","single_hit","wrong_single")),scope+" sayım")
        require(all(c[f]==g[f] for f in ("single","multi","conflict","silent")) and
                g["active"]==g["single"]+g["multi"]==g["present"]+g["gap"]+g["outside"] and
                g["n"]==g["active"]+g["silent"]+g["conflict"],scope+" tablo")
    for k in modes:
        g=groups["ana",k]
        require(g["lost"]+g["retained"]==5038 and groups["diğer",k]["changed"]==0 and
                g["lost_to_wrong"]+g["lost_to_silent"]==g["lost"] and
                groups["tümü",k]["single_hit"]==g["single_hit"]+groups["diğer",k]["single_hit"] and
                groups["tümü",k]["wrong_single"]==g["wrong_single"]+groups["diğer",k]["wrong_single"],k+" sonuç")
    print("P521 · Kayıtlar doğrulandı",flush=True)
