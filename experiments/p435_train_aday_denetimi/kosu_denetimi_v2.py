"""P435 son denetimi. P21 izdüşümleri cümle sonuna ekler. Sıra yerine (id, token) kullan."""
import csv
import json
import sys
from itertools import groupby
from collections import Counter
from hazirla import HERE, ROOT, RUN as P434, lines, ARCH, P20, META, INNER, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P434.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    counts = Counter()
    words = Counter()
    meta = Counter()
    choices = Counter()
    groups = Counter()
    positions = {}
    batches = groupby(lines(META), key=lambda a:a["id"])
    head = next(batches,None)
    m = {}
    reordered = 0
    projected = Counter()
    p = iter(lines(INNER))
    seen = set()
    seq = -1
    current = None
    addr = read(HERE/"adresler.json")
    wanted = {k for r in lines(P434/"baglar.jsonl") for k in r["addresses"]}
    wanted.update(k for pair in addr["regression"] for k in pair)
    wanted.update(sum(addr["reserved"].values(),[]))
    for r in lines(run/"konumlar.jsonl.gz"):
        k = r["address"]
        sid,i = k.split("/")
        if sid!=current:
            require(sid not in seen,"Tekrarlı cümle")
            seen.add(sid)
            require(not m,"Cümleden artan örnek")
            current,seq = sid,0
            if head is not None and head[0]==sid:
                batch = list(head[1])
                m = {a["token"]:a for a in batch}
                require(len(m)==len(batch),"Örnek tekrarı")
                reordered += int(list(m)!=sorted(m))
                head = next(batches,None)
        require(int(i)==seq,k)
        seq+=1
        if k in wanted:
            positions[k]=r
        status = r["status"]
        counts[status]+=1
        if r["word"]:
            words[status]+=1
        if r["metadata"]:
            a = m.pop(int(i))
            require(r.get("core",r["raw"])==a["raw"] and r["origin"]==a["label_origin"] and
                    r["unit"]==a["unit"] and r["group"]==a["inner_group"] and r["document"]==a["document"]
                    and (r["candidates"] is None or r["candidates"]==len(a["keys"])),k)
            require(k==a["id"]+"/"+str(a["token"]) and r["gold_key"]==a["gold_key"] in a["keys"]
                    and a["context_signature"]==r["signature"] and r["eligible"],k)
            meta[r["origin"]]+=1
        if r["origin"]=="PROJECTED_WORD":
            projected[("no_cache" if r["candidates"] is None else "cached")+
                      ("_meta" if r["metadata"] else "_other")]+=1
        if r["selector"]:
            a = next(p)
            v = a["decision"]["path"]["key"] if a["decision"] else None
            require(k==a["id"]+"/"+str(a["token"]) and r["proposal_key"]==v and r["group"]==1,k)
            choices[r["selector"]]+=1
            if r["selector"] in ("match","different","no_choice"):
                require(a["reachable"] and status in ("unique","multiple"),k)
                require(r["selector"]==("match" if a["correct"] else "different" if v else "no_choice"),k)
            if r["selector"]=="absent":
                require(not a["reachable"] and status in ("empty","root_gap","pos_gap","path_gap"),k)
        if status in ("unique","multiple","empty","root_gap","pos_gap","path_gap"):
            require(r["complete"] and r["eligible"] and r["alignment"]=="exact" and r["gold_key"],k)
        if r["eligible"] and r["gold_key"]:
            groups["full"]+=1
            if r["group"]==0:
                groups["inner"]+=1
    require(not m and head is None and next(p,None) is None and set(positions)==wanted,"Önceki kayıtlar")
    require(obj["stats"]==detail["stats"] and counts==obj["stats"]["all"] and words==obj["stats"]["words"]
            and meta==obj["stats"]["metadata"] and choices==obj["stats"]["proposals"] and
            groups==obj["frequencies"] and obj["stats"]["split_review"]==read(P20)["counts"],"Sayaçlar")
    total = obj["totals"]
    require(total==receipt["split_counts"]==detail["counts"] and len(seen)==total["sentences"]
            and sum(counts.values())==total["tokens"] and sum(words.values())==total["words"]
            and sum(choices.values())==total["proposals"] and sum(meta.values())==total["metadata"]
            and obj["present"]==words["unique"]+words["multiple"] and obj["absent"]==
            sum(words[k] for k in ("path_gap","root_gap","pos_gap","empty")),"Toplamlar")
    rows = list(lines(run/"baglar.jsonl"))
    reg = controls["regression"]
    prev = read(P434/"kontroller.json")
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    for r,b,t in zip(rows+reg,list(lines(P434/"baglar.jsonl"))+prev["regression"],table,strict=True):
        require(r["addresses"]==b["addresses"]==[t["sol"],t["baş"]] and b["signature"]==r["signature"]
                and t["çift"]==r["compatibility"] and r["slot"]==b["slot"] and not r["applied"],"Bağ")
        for key in ("left","right"):
            x = r[key]
            require(positions[x["address"]]=={k:v for k,v in x.items() if k!="keys"},key)
        match = [r["left"]["gold_key"],r["right"]["gold_key"]] in b["pairs"]
        if r["compatibility"]!="unavailable":
            require(match==(r["compatibility"]=="pair"),"Çift")
    for cohort,batch in controls["reserved"].items():
        require([r["address"] for r in batch]==addr["reserved"][cohort] and
                Counter(r["status"] for r in batch)==obj["reserved"][cohort],cohort)
        for r in batch:
            require(positions[r["address"]]=={k:v for k,v in r.items() if k!="keys"},cohort)
    queue = [r for r in rows if r["alert"]]
    groups = dict(main=rows,alerts=queue,overlap=[r for r in rows if r["overlap"]],regression=reg)
    for k,stat in obj["cohorts"].items():
        batch=groups.get(k,[r for r in queue if r["group"]==k])
        require(len(batch)==stat["n"] and Counter(r["compatibility"] for r in batch)==stat["pair"],k)
    require(len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"],"Sınamalar")
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    note = dict(phase="P435",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),audit_version=2,reordered_sentences=reordered,
                projected_cache=projected,results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P435",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_denetimi_v2.py","kosu_incelemesi.json",
                               "iki_uc_denetimi.py","iki_uc.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P435",name,len(prep["sources"]),len(prep["package"]),len(queue),receipt["checks"])


if __name__=="__main__":
    audit()
