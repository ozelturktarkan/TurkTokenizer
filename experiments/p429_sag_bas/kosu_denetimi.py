"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P428, PRIOR, PIN, PREV, CACHE, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P428.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    prev = read(P428/"karsilastirma.json")["targets"]
    earlier = {tuple(r["addresses"]):r for r in read(PRIOR)["targets"]}
    cache = read(CACHE)
    controls = read(run/"kontroller.json")
    require(controls==read(P428/"kontroller.json") and all(detail[k]==v for k,v in controls.items()),"Kontroller")
    rows = detail["targets"]
    require(rows == obj["cases"] and len(rows)==29 and receipt["split_counts"]==obj["totals"] and
            len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"] and
            obj["examples"]==detail["examples"],"Özet")
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    with (run/"baglar.jsonl").open(encoding="utf8") as f:
        trace = [json.loads(l) for l in f]
    observations = []
    for r,b,t,z in zip(rows,prev,table,trace,strict=True):
        a = tuple(r["addresses"])
        info = earlier[a]["info"]
        e = r["evidence"]
        require(a == tuple(b["addresses"]) == (t["sol"],t["baş"]) and all(r[k]==v for k,v in z.items())
                and all(b[k]==r[k] for k in ("words","i","j","signature","slot","document")) and
                r["previous"] == t["P428"] == b["states"]["BAGLAM"] and e["role"]==t["rakip"] and
                all(str(v)==t[k] for k,v in e["flags"].items()), a)
        j, w = r["j"],r["words"]
        def keys(n):
            require(n in info["indices"],a)
            return set(cache[w[n]]["candidate_keys"])
        require(r["retained_sites"]==[s for s in b["sites"] if s["evidence"]["BAGLAM"]] and
                [s["index"]-j for s in r["retained_sites"]]==e["verbs"] and
                set(e["possessive"])==set(info["linked"]) and not r["applied"] and not e["selected"],a)
        require(set(e["modifiers"]+e["pronouns"]+e["indirect"]+e["possessive"])<=keys(j),a)
        for q in e["frames"]:
            d = q["distance"]
            require(d in (1,2) and q["nouns"] and set(q["nouns"])<=keys(j+d) and
                    (d==1 or (q["middle"] and set(q["middle"])<=keys(j+1))),a)
        observations.append(dict(addresses=list(a), head=w[j], role=e["role"], previous=r["previous"],
                                 signature=r["signature"], flags=e["flags"]))
    for mode,score in obj["methods"].items():
        chosen = [r for r in observations if r["flags"][mode]]
        require(score["addresses"]==[r["addresses"] for r in chosen] and score["marked"]["n"]==len(chosen)
                and score["previously_open"]==sum(r["previous"]=="hypothesis" for r in chosen)
                and score["already_deferred"]+score["previously_open"]==len(chosen),mode)
    require(Counter(r["role"] for r in observations)==obj["by_role"] and
            Counter(r["previous"] for r in observations)==obj["previous"]=={"defer":20,"hypothesis":9},"Taban")
    require((HERE/"SONUC.md").read_text(encoding="utf8") ==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"), "Rapor")
    probes = read(HERE/"ornekler.json")
    require(len(obj["examples"])==len(probes) and all(e["expected"]==probes[e["address"]] and
            e["match"]==(e["expected"]==e["observed"]) for e in obj["examples"]),"Örnekler")
    note = dict(phase="P429",run=name,agent_draft=True,independent_evaluation=False,applied=False,
                training_applied=False,rerun=False,observations=observations,totals=obj["totals"],
                methods=obj["methods"],examples=obj["examples"],checks=receipt["checks"],
                source_count=len(prep["sources"]),package_count=len(prep["package"]))
    for file,value in [("kosu_incelemesi.json",note)]:
        if (HERE/file).exists():
            require(read(HERE/file)==value,file)
        else:
            write(file,value)
    if "--seal" in sys.argv:
        stamp = dict(phase="P429",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P429",name,len(prep["sources"]),len(prep["package"]),obj["by_role"],receipt["checks"])


if __name__=="__main__":
    audit()
