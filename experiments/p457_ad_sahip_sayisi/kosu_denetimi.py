"""Kayıtlı P457 çıktılarını doğrular. Yeni tahmin ve eğitim yapmaz."""
import csv
import json
from collections import Counter
if __package__:
    from .hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc = read(out/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P457" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"], "Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require((folder/name).resolve().is_relative_to(folder.resolve()) and digest(folder/name)==h, name)
    result = read(out/"result.json")
    stats = read(out/"karsilastirma.json")
    side = read(out/"kontroller.json")
    totals, rows = result["totals"], result["rows"]
    require(stats==result["comparison"] and side==result["controls"] and
            not side["prior_rerun"] and not side["applied"] and not stats["applied"] and
            rc["split_counts"]==totals and side["checks"]==result["checks"] and
            len(set(result["checks"]))==rc["checks"]==len(result["checks"])==43 and
            not result["independent_evaluation"] and result["phase"]=="P457","Özet")
    for obj in (rc,prep,result):
        require(not any(obj[k] for k in ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),
                "Deney sınırı")
    goal = read(HERE/"hedefler.json")
    base = goal["baseline"]
    units = {u["address"]:u for r in lines(BASE) for u in r["units"]}
    old = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    data = list(lines(out/"izler.jsonl"))
    traces = {t["position"]:t for t in data}
    require(len(data)==len(traces)==len(old)==totals["traces"]==1220 and old.keys()==traces.keys(),"Kapsam")
    signatures = {"K05.1":["NUMBER_PL","POSS_3_SING","CASE_ACC"],
                  "K05.2":["NUMBER_PL","POSS_3_PLUR","CASE_ACC"],"K05.3":["POSS_3_PLUR","CASE_ACC"]}
    modes = ("bicim","ad","sahip","ortak","terim")
    for k,t in traces.items():
        v = old[k]
        require(not t["applied"] and t["kept"]==v["kept"]==units[k]["keys"] and t["raw"]==units[k]["raw"]
                and t["gate"]==bool(v["role"]=="nesne_adayi" and v["action"] and v["form"]=="iyelik_belirtme"), k)
        s = t["modes"]
        require(set(s)==set(modes) and set(s["bicim"])==set(t["paths"].values())<=set(t["kept"]) and
                set(s["ortak"])==set(s["ad"])&set(s["sahip"]) and set(s["terim"])<=set(s["ortak"])
                and set(s["ad"]+s["sahip"])<=set(s["bicim"]),k)
        if t["paths"]:
            require(t["gate"] and set(t["paths"])==set(signatures),k)
            for code,key in t["paths"].items():
                root,kind,tags,end = json.loads(key)
                require(kind==end=="NOUN" and [z[0] for z in tags]==signatures[code],k)
            require(len({json.loads(y)[0] for y in s["bicim"]})==1,k)
        for cue in (t["noun"],t["holder"]):
            if cue:
                ref = units[cue["position"]]
                require(cue["position"].split("/")[0]==k.split("/")[0] and cue["raw"]==ref["raw"] and
                        cue["keys"] and set(cue["keys"])<=set(ref["keys"]),k)
        if t["branches"]:
            require(t["noun"] and t["holder"] and t["holder"]["agreement"] and
                    [t["paths"][code] for code in t["branches"]]==s["ortak"],k)
        if not t["term"]:
            require(s["terim"]==s["ortak"],k)
        for w in t["term"]:
            require(w["position"] in units and w["left"] in units and w["case"]!="CASE_ACC" and
                    w["position"].split("/")[0]!=k.split("/")[0],k)
    main = goal["items"]
    guard = goal["genitive_control"]
    require([r["position"] for r in rows]==list(main) and len(rows)==totals["targets"]==6 and
            guard["position"] not in main and side["genitive"]["position"]==guard["position"]
            and Counter(r["raw"] for r in rows)=={"verilerini":5,"dosyalarını":1},"Örnekler")
    for r in rows+[side["genitive"]]:
        k = r["position"]
        q,t = main.get(k,guard),traces[k]
        require(not r["applied"] and r["source"]==q["source"] and r["source_kept"] and
                q["source"] in t["kept"] and r["previous"]==old[k]["selected"] and
                all(r[name]==t[name] for name in ("noun","holder","branches","issue","reason","term")),k)
        for m in modes:
            v = r["scores"][m]
            paths = t["modes"][m]
            require(v["paths"]==paths and v["n"]==len(paths) and v["hit"]==(q["source"] in paths)
                    and v["single"]==(paths==[q["source"]]) and
                    v["codes"]==[code for code,z in t["paths"].items() if z in paths], k)
    require(stats["stages"]==totals["stages"] and totals["source_kept"]==6 and
            side["previous"]==base and side["retained"]==1220 and
            set(side["separate"])==set(goal["controls"])|set(base["separate"]+base["extra_controls"])
            and set(side["left"])==set(base["boundary_review"]+base["left_review"]),"Koruma")
    for m in modes:
        for block,group in ((stats["stages"][m],rows),(stats["guard"][m],[side["genitive"]])):
            parts = [r["scores"][m] for r in group]
            require(block["total"]==len(group) and block["paths"]==sum(x["n"] for x in parts) and
                    block["single"]==sum(x["single"] for x in parts) and block["hit"]==sum(x["hit"] for x in parts)
                    and block["multiple"]==sum(x["n"]>1 for x in parts) and block["empty"]==sum(not x["n"] for x in parts)
                    and block["wrong_single"]==sum(x["n"]==1 and not x["hit"] for x in parts),m)
    synth = side["synthetic"]
    require(len(synth)==18 and {(z["position"],z["expected"]) for z in synth}==
            {(k,b) for k in main for b in signatures},"18 yapay karşılaştırma")
    for z in synth:
        t = traces[z["position"]]
        b = z["expected"]
        require(z["synthetic"] and z["kept"] and not z["applied"] and z["expected_key"]==t["paths"].get(b)
                and set(z["modes"]["bicim"])==set(t["modes"]["bicim"]) and
                z["match"]==(z["branches"]==[b] and z["modes"]["ortak"]==[z["expected_key"]]),b)
    require(totals["synthetic"]=={b:sum(z["match"] for z in synth if z["expected"]==b) for b in signatures}
            and totals["observed"]=={b:sum(b in r["branches"] for r in rows) for b in signatures},"Dal sayımı")
    require(stats["unscored"]=={k:t["modes"]["ortak"] for k,t in traces.items()
            if k not in main and k!=guard["position"] and t["paths"]},"Ek öneriler")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.reader(f,delimiter="\t"))
    require(len(table)==8 and all(len(r)==len(table[0]) for r in table)
            and [r[0] for r in table[1:]]==list(main)+[guard["position"]],"TSV")
    print("P457 makbuzu, altı konum, ayrı ilgi kontrolü, 18 yapay bağlam ve 1.220 iz doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
