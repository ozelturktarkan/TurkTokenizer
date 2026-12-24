"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P433, lines, P428, P429, P430, P431, P432, CONTROLS, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P433.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    require(controls["previous"]==read(P428/"kontroller.json") and
            controls["previous"]["reserved"]==read(CONTROLS)["controls"],"P417 ve P428")
    rows = list(lines(run/"baglar.jsonl"))
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    def match(r,b,c,d,e,cohort):
        for k in ("addresses","slot","signature","sid","document","i","j"):
            require(r[k]==b[k]==c[k]==d[k]==e[k],k)
        require(r["cohort"]==cohort and r["label"] is None and not r["applied"]
                and r["right"]==b["evidence"] and r["previous"]==b["previous"]
                and r["pairs"]==c["pairs"] and r["counter"]==c["proof"] and r["verbal"]==d["evidence"]
                and r["nominal"]==e["proof"] and r["context"]==d["context"]==e["context"]
                and r["alert"]==c["flagged"] and r["role"]==e["old_role"],"Birleştirme")
        traces = [(v["index"],v["raw"],v["paths"]) for v in r["finite"]]
        if cohort=="P430":
            require(traces==[(v["index"],v["raw"],v["kept"]) for v in b["sites"] if v["kept"]],"Yüklem")
        else:
            require(traces==[(v["index"],v["raw"],v["kept"]["BAGLAM"]) for v in b["retained_sites"]],"Kontrol")
    for r,b,c,d,e,t in zip(rows,lines(P430),lines(P431/"baglar.jsonl"),lines(P432/"baglar.jsonl"),
                            lines(P433/"baglar.jsonl"),table,strict=True):
        match(r,b,c,d,e,"P430")
        require([t["sol"],t["baş"]]==r["addresses"] and t["imza"]==r["signature"] and
                [int(t["sıra_1"]),int(t["sıra_2"])]==r["slot"] and
                t["grup"]==r["group"] and t["uyarı"]==str(r["alert"]),"TSV")
    reg = controls["regression"]
    for cells in zip(reg, read(P429)["targets"],read(P431/"kontroller.json")["comparison"],
                     read(P432/"kontroller.json")["regression"],read(P433/"kontroller.json")["regression"],strict=True):
        match(*cells,"P429")
    def stats(batch):
        return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
                    contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))
    queue = [r for r in rows if r["alert"]]
    ids = read(HERE/"adresler.json")
    require(len(rows)==len({tuple(r["addresses"]) for r in rows})==3532 and
            ids["alerts"]==[r["addresses"] for r in queue] and ids["regression"]==[r["addresses"] for r in reg]
            and stats(rows)==obj["totals"]==receipt["split_counts"] and stats(queue)==obj["alerts"] and
            detail==obj["detail"] and len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"],"Kapsam")
    expected = {"outer_case":3,"quantifier":5,"verb_alt":6,"pronoun_open":2,
                "local":3,"later":1,"owner_alt":8,"modifier_open":6}
    require(Counter(r["group"] for r in queue)==expected and len(reg)==29 and
            sum(r["alert"] for r in reg)==obj["ctrl_alerts"]==7 and
            sum(r["previous"]=="defer" for r in reg)==obj["held"]==20,"Ayrım")
    for k,v in obj["groups"].items():
        require(stats([r for r in rows if r["group"]==k])==v,k)
    require(sum(v["n"] for v in obj["groups"].values())==len(rows) and
            sum(v["unique"] for v in obj["groups"].values())==obj["totals"]["unique"],"Toplam")
    for k,group in [("alerts",queue),("controls",reg),("pronouns",[r for r in rows if r["right"]["pronouns"]]),
                    ("background_local",[r for r in rows if not r["alert"] and r["nominal"]["flags"]["LOCAL"]])]:
        for brief,full in zip(detail[k],group,strict=True):
            require(brief=={name:full[name] for name in brief},k)
    require(obj["objects"]==19 and obj["extended"]==10 and obj["predicate"]==6 and obj["extra"]==4 and
            obj["single"]==4 and obj["vn_imp"]==2 and obj["counter"]==8 and obj["any_rival"]==112 and
            obj["eligible"]==3428 and obj["nonordinal"]==69,"Kesişimler")
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    note = dict(phase="P434",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P434",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P434",name,len(prep["sources"]),len(prep["package"]),len(queue),receipt["checks"])


if __name__=="__main__":
    audit()
