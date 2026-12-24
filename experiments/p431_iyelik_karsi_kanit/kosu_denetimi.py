"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P430, lines, P429, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P430.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    require(controls["inherited"]==read(P430/"kontroller.json"),"Taşınan kontroller")
    compare = controls["comparison"]
    require(compare==detail["regression"] and len(compare)==29,"P429")
    rows = list(lines(run/"baglar.jsonl"))
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    for r,t,b in zip(rows,table,lines(P430/"baglar.jsonl"),strict=True):
        require(r["addresses"]==b["addresses"]==[t["sol"],t["baş"]] and r["signature"]==b["signature"]
                and r["previous"]==b["previous"] and r["owner"]==b["owner"] and r["head"]==b["head"]
                and t["inceleme"]==r["proof"]["review"] and t["rakip"]==r["old_role"]==b["evidence"]["role"]
                and r["flagged"]==b["evidence"]["flags"]["JOINT"] and
                r["proof"]["heads"]==sorted(b["evidence"]["possessive"]) and
                len(r["pairs"])==(b["joint_pairs"] or b["pairs"]) and
                {k for _,k in r["pairs"]}==set(b["linked"]),r["addresses"])
        for m,key in [("case_any","dış_hâl_var"),("case_all","dış_hâl_ortak"),("quantifier","çoğul_adıl"),
                      ("joint","karşı_kanıt")]:
            require(str(r["proof"]["signal"][m])==t[key],key)
    for r,b in zip(compare,read(P429)["targets"],strict=True):
        require(r["addresses"]==b["addresses"] and r["flagged"]==b["evidence"]["flags"]["JOINT"] and
                r["proof"]["heads"]==sorted(b["evidence"]["possessive"]),"P429 kararları")
    for r in rows+compare:
        p = r["proof"]
        require(not r["applied"] and not p["selected"] and set(p["outer"])<=set(p["heads"]) and
                all(q in r["pairs"] for q in p["quantity"]),r["addresses"])
        require(p["signal"]["case_all"]==(bool(p["heads"]) and set(p["heads"])==set(p["outer"])) and
                p["signal"]["quantifier"]==bool(p["quantity"]) and
                p["signal"]["joint"]==(p["signal"]["case_all"] or p["signal"]["quantifier"]),"Karşı kanıt")
    def stats(batch):
        return dict(n=len(batch), unique=len({(r["signature"],*r["slot"]) for r in batch}),
                    contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))
    require(len(rows)==3532 and stats(rows)==obj["totals"]==receipt["split_counts"] and
            len(obj["checks"])==len(set(obj["checks"]))==receipt["checks"],"Kapsam")
    for group,table in ((rows,obj["methods"]),(compare,obj["regression"])):
        for k,values in table.items():
            matched = [r for r in group if r["proof"]["signal"][k]]
            alert = [r for r in matched if r["flagged"]]
            require(values==dict(all=stats(matched),alerts=stats(alert),addresses=[r["addresses"] for r in alert]),k)
    alerts = [r for r in rows if r["flagged"]]
    require(len(alerts)==34 and alerts==detail["alerts"] and len({tuple(r["addresses"]) for r in alerts})==34,
            "34 uyarı")
    for k,flag in [("remaining",False),("counter",True)]:
        expected = [r for r in alerts if r["proof"]["signal"]["joint"]==flag]
        require(expected==detail[k] and stats(expected)==obj[k],k)
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    queue = [dict(addresses=r["addresses"],head=r["head"],owner=r["owner"],document=r["document"],
                  signature=r["signature"],role=r["old_role"]) for r in detail["remaining"]]
    note = dict(phase="P431",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),queue=queue,results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P431",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P431",name,len(prep["sources"]),len(prep["package"]),obj["review"],receipt["checks"])


if __name__=="__main__":
    audit()
