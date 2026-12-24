"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P429, selected, pair, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P429.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    ref = {pair(a,b):(a,b) for a,b in selected()}
    controls = read(run/"kontroller.json")
    regression = controls.pop("regression")
    require(controls == read(P429/"kontroller.json"),"Kontroller")
    old = {tuple(r["addresses"]):r for r in read(P429/"karsilastirma.json")["targets"]}
    require(set(old).isdisjoint(ref) and len(regression)==len(old)==29 and
            {tuple(r["addresses"]) for r in regression}==set(old),"Adresler")
    for r in regression:
        b = old[tuple(r["addresses"])]
        require(b["evidence"]==r["evidence"] and
                [[s["index"],s["kept"]["BAGLAM"]] for s in b["retained_sites"]]==r["verbs"],"P429")
    require(detail["regression"]==regression,"Kontrol kopyası")
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    with (run/"baglar.jsonl").open(encoding="utf8") as f:
        rows = [json.loads(line) for line in f]
    require(len(rows)==len(ref)==3532 and set(ref)=={tuple(r["addresses"]) for r in rows},"Bağlar")
    methods = obj["methods"]
    for r,t in zip(rows,table,strict=True):
        a = tuple(r["addresses"])
        s,e = ref[a]
        x = r["evidence"]
        require(a==(t["sol"],t["baş"]) and t["imza"]==s["signature"]==r["signature"] and
                s["document"]==r["document"] and all(r[k]==e[k] for k in ("i","j","slot","heads","gen"))
                and t["önceki"]==r["previous"]==e["ek"] and t["rakip"]==x["role"] and
                all(t[m]==str(x["flags"][m]) for m in methods) and not r["applied"] and not x["selected"],a)
        require(x["verbs"]==[q["index"]-r["j"] for q in r["sites"] if q["kept"]] and
                r["end"]<=r["j"]+5 and set(x["possessive"])<=set(r["linked"]),a)
    def stats(batch):
        return dict(n=len(batch), unique=len({(r["signature"],*r["slot"]) for r in batch}),
                    contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))
    require(stats(rows)==receipt["split_counts"]==obj["totals"]==prep["inventory"]["targets"],"Kapsam")
    require(obj["previous"]==Counter(r["previous"] for r in rows) and
            obj["roles"]==Counter(r["evidence"]["role"] for r in rows) and
            obj["eligible"]==stats([r for r in rows if r["evidence"]["possessive"]]),"Türler")
    for m,counts in methods.items():
        require(counts==stats([r for r in rows if r["evidence"]["flags"][m]]),m)
    require(detail["candidates"]==[r for r in rows if r["evidence"]["flags"]["ANY"]] and
            detail["supported"]==[r for r in rows if r["previous"]=="supported"],"Ayrıntı")
    require((HERE/"SONUC.md").read_text(encoding="utf8") ==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](", "](runs/"+name+"/"),"Rapor")
    queue = [dict(addresses=r["addresses"],head=r["head"],owner=r["owner"],document=r["document"],
                  signature=r["signature"],role=r["evidence"]["role"],flags=r["evidence"]["flags"])
             for r in detail["candidates"]]
    note = dict(phase="P430",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),queue=queue,results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P430",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P430",name,len(prep["sources"]),len(prep["package"]),obj["roles"],receipt["checks"])


if __name__=="__main__":
    audit()
