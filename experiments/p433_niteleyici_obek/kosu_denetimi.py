"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P432, lines, P429, P430, P431, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P432.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    require(controls["inherited"]==read(P432/"kontroller.json"),"Kontroller")
    rows = list(lines(run/"baglar.jsonl"))
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    def verify(r,b,prev):
        p = r["proof"]
        f = p["flags"]
        require(r["addresses"]==b["addresses"]==prev["addresses"] and
                r["signature"]==b["signature"]==prev["signature"] and r["prior"]==prev["proof"]["review"]
                and r["old_role"]==prev["old_role"] and r["verbs"]==b["evidence"]["verbs"]
                and r["end"]==b["end"]<=r["j"]+5 and r["context"]==" ".join(b["words"][r["i"]:r["end"]+1])
                and not r["applied"] and not p["selected"],"Önceki kayıt")
        require(all(q in prev["pairs"] for q in p["nominal"]) and
                all(q[:2] in p["nominal"] for q in p["whole"]) and
                all(q[0] in {k[0] for k in p["nominal"]} for q in p["later"]),"İyelik izleri")
        require(f["LOCAL"]==bool(p["adj_end"] or p["inf_end"] or p["whole"]) and
                f["LATER"]==bool(p["later"]) and f["OWNER_ALT"]==bool(p["owner_alt"]),"Kanıt")
        if p["adj_end"] or p["inf_end"]:
            require(r["terminal"] and not r["verbs"] and not p["owner_alt"],"Son")
        if f["WHOLE"]:
            require(r["verbs"] and f["GEN"] and r["j"]==r["i"]+1,"Öbek")
    for r,b,prev,last,t in zip(rows,lines(P430),lines(P431/"baglar.jsonl"),lines(P432/"baglar.jsonl"),
                              table,strict=True):
        verify(r,b,prev)
        require([t["sol"],t["baş"]]==last["addresses"]==r["addresses"] and last["context"]==r["context"]
                and t["imza"]==r["signature"] and all(t[k]==str(v) for k,v in r["proof"]["flags"].items()),"TSV")
    regression = controls["regression"]
    for r,b,prev in zip(regression,read(P429)["targets"],read(P431/"kontroller.json")["comparison"],strict=True):
        verify(r,b,prev)
    ids = read(HERE/"adresler.json")
    groups = dict(all=rows,primary=detail["primary"],guard=detail["guard"],regression=regression)
    require(obj["cases"]==groups["primary"] and detail["regression"]==regression,"Kesit")
    selected = {tuple(r["addresses"]):r for r in rows}
    require(len(selected)==len(rows)==3532,"Bağ sayısı")
    for k,addresses in ids.items():
        require(addresses==[r["addresses"] for r in groups[k]],k)
        if k!="regression":
            require(groups[k]==[selected[tuple(p)] for p in addresses],k)
    def stats(batch):
        return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
                    contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))
    require(stats(rows)==obj["totals"]==receipt["split_counts"] and stats(groups["primary"])==obj["primary"]
            and len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"],"Kapsam")
    for k,group in groups.items():
        for m,value in obj["counts"][k].items():
            require(stats([r for r in group if r["proof"]["flags"][m]])==value,(k,m))
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    queue = [dict(addresses=r["addresses"],owner=r["owner"],head=r["head"],flags=r["proof"]["flags"])
             for r in groups["primary"]]
    note = dict(phase="P433",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),observations=queue,results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P433",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P433",name,len(prep["sources"]),len(prep["package"]),len(queue),receipt["checks"])


if __name__=="__main__":
    audit()
