"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P431, lines, P429, P430, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P431.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    require(controls["inherited"]==read(P431/"kontroller.json"),"Taşınan kontroller")
    rows = list(lines(run/"baglar.jsonl"))
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    def verify(r,b,c):
        x = r["evidence"]
        require(r["addresses"]==b["addresses"]==c["addresses"] and r["signature"]==b["signature"]==c["signature"]
                and r["end"]==c["end"]<=r["j"]+5 and r["old_role"]==b["old_role"] and
                x["objects"]==c["evidence"]["pronouns"] and r["verbs"]==c["evidence"]["verbs"]
                and not x["selected"] and not r["applied"],r["addresses"])
        require(r["context"]==" ".join(c["words"][r["i"]:r["end"]+1]),r["sid"])
        for s in x["sites"]:
            d = s["distance"]
            require(1<=d<=r["end"]-r["j"] and s["raw"]==c["words"][r["j"]+d] and
                    s["candidate_address"]==f"{r['sid']}/{r['j']+d}",r["sid"])
            require(all(a in {u for u,v in b["pairs"]} and k in s["targets"] for a,k in s["matches"]),
                    r["addresses"])
            f = s["flags"]
            require(f["MATCH"]==bool(s["matches"]) and f["OBJECT"]==bool(x["objects"] and s["matches"]) and
                    f["ADJACENT"]<=f["LOCAL"]<=f["EXTENDED"]<=f["OBJECT"] and
                    f["PREDICATE"]<=f["EXTENDED"],r["sid"])
            if f["EXTENDED"]:
                require(d<=3 and all(v>d for v in r["verbs"]),"Sınır")
        require(all(flag==any(s["flags"][k] for s in x["sites"]) for k,flag in x["flags"].items()),r["sid"])
    for r,t,b,c in zip(rows,table,lines(P431/"baglar.jsonl"),lines(P430),strict=True):
        verify(r,b,c)
        require([t["sol"],t["baş"]]==r["addresses"] and t["imza"]==r["signature"] and
                all(t[m]==str(flag) for m,flag in r["evidence"]["flags"].items()),"TSV")
    regression = controls["regression"]
    for r,b,c in zip(regression,controls["inherited"]["comparison"],read(P429)["targets"],strict=True):
        verify(r,b,c)
    primary = [r for r in rows if r["old_role"]=="pronoun"]
    others = [r for r in rows if r["evidence"]["objects"] and r["old_role"]!="pronoun"]
    require(len(rows)==3532 and len(primary)==8 and len(others)==11 and len(regression)==29 and
            detail==dict(primary=primary,extra=others,regression=regression) and
            obj["cases"]==[r for r in rows if r["evidence"]["objects"]] and
            obj["controls"]==[r for r in regression if r["old_role"]=="pronoun"],"Kapsam")
    def stats(batch):
        return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
                    contents=len({r["signature"] for r in batch}),documents=len({r["document"] for r in batch}))
    require(stats(rows)==obj["totals"]==receipt["split_counts"] and
            len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"],"Sayımlar")
    for key,data in (("all",rows),("primary",primary),("extra",others),("regression",regression)):
        for m,counts in obj["groups"][key].items():
            require(counts==stats([r for r in data if r["evidence"]["flags"][m]]),(key,m))
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    queue = [dict(addresses=r["addresses"],head=r["head"],owner=r["owner"],document=r["document"],
                  signature=r["signature"],role=r["old_role"]) for r in lines(P431/"baglar.jsonl")
             if r["proof"]["review"]=="rival" and r["old_role"]=="modifier"]
    require(len(queue)==18,"Niteleyiciler")
    note = dict(phase="P432",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),queue=queue,results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P432",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P432",name,len(prep["sources"]),len(prep["package"]),len(queue),receipt["checks"])


if __name__=="__main__":
    audit()
