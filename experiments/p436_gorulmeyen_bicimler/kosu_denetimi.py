"""Yalnız tamamlanmış kayıtları karşılaştırır. Deney ve eğitim başlatmaz."""
import csv
import unicodedata
import json
import sys
from collections import Counter
from hazirla import HERE, ROOT, RUN as P435, lines, REF, LEDGER, DOCS, PIN, PREV, A1, read, require, digest, write


def audit():
    name = (HERE/"LATEST_COMPLETE.txt").read_text().strip()
    run = HERE/"runs"/name
    state, receipt = read(HERE/"status.json"),read(run/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(state == read(run/"status.json") and state["state"]=="COMPLETE" and
            name == (HERE/"LATEST_RUN.txt").read_text().strip() and state["run"]=="runs/"+name,"Durum")
    require(receipt["preparation"] == state["preparation"] == digest(HERE/"preparation.json")
            == read(run/"run.json")["preparation"] and receipt["a1_contract_id"]==A1 and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and receipt["source_run"]==P435.name,"Makbuz")
    for base, table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(run,receipt["outputs"])):
        for path,value in table.items():
            require(digest(base/path)==value,path)
    require(not any(receipt[k] for k in ("applied","production_changed","training_applied","sealed_test_used")),
            "Kapsam")
    obj = read(run/"result.json")
    detail = read(run/"karsilastirma.json")
    controls = read(run/"kontroller.json")
    split = read(run/"bolumler.json")
    docplan = read(DOCS)
    before = read(P435/"result.json")
    recorded = read(REF)["paths"]
    typed = set()
    roots = set()
    shapes = set()
    for key in recorded:
        root,pos,events,last = json.loads(key)
        typed.add((root,pos))
        roots.add(root)
        shapes.add((pos,tuple(map(tuple,events)),last))
    require(obj["totals"]==receipt["split_counts"]==prep["inventory"]==detail["totals"] and
            obj["inventory"]==detail["inventory"],"Kontrol toplamları")
    require(obj["roles"]==split["roles"] and len(split["shared"])==6 and
            all(not v[f] for v in split["shared"].values() for f in ("document","old","signature")),"Sızıntı")
    require(len(split["sentences"])==before["totals"]["sentences"] and
            sum(v["words"] for v in split["sentences"] if v["group"]==-1)==obj["totals"]["excluded"],"Cümleler")
    for v in split["sentences"]:
        excluded = v["signature"] in docplan["excluded_cross_inner_context_signatures"] or \
                   v["old"] in docplan["previous_cross_inner_source_signatures"]
        require((v["group"]==-1)==excluded and docplan["roles"].get(v["document"],"ranker_fit")==v["role"],v["id"])
    rows = list(lines(run/"bicimler.jsonl.gz"))
    previous = (v for v in lines(LEDGER) if v["group"]==1 and v["word"])
    with (run/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        for r,b,t in zip(rows,previous,csv.DictReader(f,delimiter="\t"),strict=True):
            require(all(r[k]==b[k] for k in ("address","signature","slot","role","document","raw","status",
                    "selector","gold_key","proposal_key","candidates")) and t["adres"]==r["address"] and
                    t["yüzey_grubu"]==r["surface"] and t["öneri"]==r["selector"],"Kaynak kaydı")
            folded = unicodedata.normalize("NFC",r["raw"]).replace("I","ı").replace("İ","i").lower()
            require(r["fold"]==folded and (r["surface"]!="new" or not r["feature"]) and
                    r["comparable"]==(r["selector"]!="outside"),"Yüzey")
            if r["comparable"]:
                root,pos,events,last = json.loads(r["gold_key"])
                ref = r["reference"]
                require(root==r["root"] and pos==r["pos"] and ref["lemma"]==(root in roots)
                    and ref["typed"]==((root,pos) in typed) and ref["path"]==(r["gold_key"] in recorded)
                    and ref["shape"]==((pos,tuple(map(tuple,events)),last) in shapes),"Referans")
                require(all(not r["positive"][k] or r["pool"][k] for k in ref),"Gözetim")
                require(r["proposal_root"]==bool(r["proposal_key"] and json.loads(r["proposal_key"])[0]==root)
                        and (r["selector"]!="match" or r["proposal_typed"]),"Öneri kökü")
    groups=obj["groups"]
    queue=[r for r in rows if r["surface"]=="new"]
    fresh=[r for r in queue if r["comparable"]]
    require(len(set(r["address"] for r in rows))==len(rows)==obj["totals"]["proposals"] and
            Counter(r["surface"] for r in rows)==obj["surface"] and
            groups["all"]["choice"]==before["stats"]["proposals"] and
            groups["all"]["status"]==before["stats"]["inner_status"],"İç geliştirme")
    def match(k,batch):
        g=groups[k]
        valid=[v for v in batch if v["comparable"]]
        require(g["n"]==len(batch) and g["valid"]==len(valid) and
                g["forms"]==len({r["fold"] for r in valid}) and g["roots"]==len({r["root"] for r in valid})
                and g["matched_roots"]==sum(v["proposal_root"] for v in valid)
                and g["choice"]==Counter(v["selector"] for v in batch) and
                g["present"]==sum(v["status"] in ("unique","multiple") for v in valid),k)
    match("all",rows)
    match("new",queue)
    match("seen",[r for r in rows if r["surface"]!="new"])
    match("no_overlap",[r for r in queue if not r["overlap"]])
    match("new_pool_root",[r for r in fresh if not r["pool"]["lemma"]])
    for k in ("new_root","new_pos","known_path","known_pattern","new_pattern"):
        match(k,[r for r in fresh if r["novelty"]==k])
    for k in ("missing","typed","other_pos"):
        match("registry_"+k,[r for r in fresh if r["lexicon"]==k])
        match("root_"+k,[r for r in fresh if r["lexicon"]==k and not r["reference"]["lemma"]])
    for k in ("fit","threshold","assessment"):
        match("role_"+k,[r for r in queue if r["role"]==k])
    require(sum(groups[k]["n"] for k in ("new_root","new_pos","known_path","known_pattern","new_pattern"))
            ==len(fresh) and obj["control_counts"]=={k:v["inner"] for k,v in controls.items()},"Alt kümeler")
    require(len(set(obj["checks"]))==len(obj["checks"])==receipt["checks"],"Sınamalar")
    require((HERE/"SONUC.md").read_text(encoding="utf8")==
            (run/"SONUC.md").read_text(encoding="utf8").replace("](","](runs/"+name+"/"),"Rapor")
    note = dict(phase="P436",run=name,rerun=False,agent_draft=True,independent_evaluation=False,
                applied=False,training_applied=False,source_count=len(prep["sources"]),
                package_count=len(prep["package"]),results=obj)
    path = HERE/"kosu_incelemesi.json"
    if path.exists():
        require(read(path)==note,"İnceleme")
    else:
        write(path.name,note)
    if "--seal" in sys.argv:
        stamp = dict(phase="P436",run=name,receipt_sha256=digest(run/"receipt.json"),
                     preparation_sha256=receipt["preparation"],rerun=False,
                     outputs={f:digest(HERE/f) for f in ("KOSU-INCELEMESI.md","kosu_denetimi.py","kosu_incelemesi.json")})
        path = HERE/"kosu_inceleme_makbuzu.json"
        if path.exists():
            require(read(path)==stamp,"Mevcut makbuz")
        else:
            write(path.name,stamp)
    print("P436",name,len(prep["sources"]),len(prep["package"]),len(queue),receipt["checks"])


if __name__=="__main__":
    audit()
