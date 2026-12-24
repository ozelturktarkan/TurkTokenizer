"""Kayıtlı P456 çıktılarını doğrular. Yeni tahmin ve eğitim yapmaz."""
import csv
from collections import Counter
if __package__:
    from .hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc = read(out/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P456" and rc["preparation"]==digest(HERE/"preparation.json")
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
            not side["p454_rerun"] and not side["applied"] and not stats["applied"] and
            rc["split_counts"]==totals and side["checks"]==result["checks"] and
            len(set(result["checks"]))==rc["checks"]==len(result["checks"])==51 and
            not result["independent_evaluation"] and result["phase"]=="P456","Özet")
    for obj in (rc,prep,result):
        require(not any(obj[k] for k in ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),
                "Deney sınırı")
    goal = read(HERE/"hedefler.json")
    prev = read(PREV/"hedefler.json")
    base = goal["baseline"]
    units = {u["address"]:u for r in lines(BASE) for u in r["units"]}
    old = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    data = list(lines(out/"izler.jsonl"))
    traces = {t["position"]:t for t in data}
    require(len(data)==len(traces)==len(old)==totals["traces"]==1220 and old.keys()==traces.keys(),"Kapsam")
    for k,t in traces.items():
        proposals = set(t["selected"])
        require(not t["applied"] and t["kept"]==old[k]["kept"]==units[k]["keys"] and
                t["raw"]==units[k]["raw"] and proposals<=set(t["kept"]), k)
        for name in ("left","left_alt","head","action"):
            edge = t[name]
            if edge:
                pos = edge["position"]
                require(pos.split("/")[0]==k.split("/")[0] and edge["keys"] and
                        edge["raw"]==units[pos]["raw"] and set(edge["keys"])<=set(units[pos]["keys"]), k)
        b = t["branches"]
        if proposals:
            require(t["action"] and t["role"]=="nesne_adayi" and t["form"] in
                    ("yalin_iyelik","belirtme","iyelik_belirtme"), k)
        else:
            require(not t["form"], k)
        for branch,groups in (("K04.1",("belirtme","iyelik_belirtme")),("K04.2",("yalin_iyelik",)),
                              ("K04.3",("iyelik_belirtme",))):
            require(set(b[branch])==(proposals if t["form"] in groups else set()), k)
    require([r["position"] for r in rows]==list(goal["items"]) and totals["targets"]==len(rows)==17 and
            Counter(r["subset"] for r in rows)=={"oneri":13,"erteleme":4} and
            totals["distinct"]==len({(r["signature"],r["start"]) for r in rows})==16 and
            len({r["signature"] for r in rows})==totals["signatures"]==14,"17 konum")
    def hit(q,e):
        return bool(e and e["position"]==q["position"] and q["key"] in e["keys"])
    for r in rows:
        k = r["position"]
        q,t = goal["items"][k], traces[k]
        require(all(r[n]==v for n,v in q.items()) and r["selected"]==t["selected"] and not r["applied"]
                and r["kept"] and q["source"] in t["kept"] and r["proposed_action"]==t["action"]
                and r["proposed_head"]==t["head"] and r["proposed_left"]==t["left"],k)
        for m in ("p455","eylem","ortak"):
            a = old[k] if m=="p455" else t
            paths = t["selected"] if m=="ortak" else old[k]["modes"]["ortak"]
            v = r["scores"][m]
            act = hit(q["action"],a["action"])
            n = len(a["action"]["keys"]) if a["action"] else 0
            pair = act and q["source"] in paths
            require(v["action"]==act and v["actions"]==n and v["n"]==len(paths) and
                    v["source"]==(q["source"] in paths) and v["pair"]==pair and
                    v["unique"]==(pair and n==len(paths)==1),k)
        require(r["scores"]["ortak"]["structure"]==(q["group"]==t["form"] and hit(q["action"],t["action"])
                and (q["head"] is None or hit(q["head"],t["head"]))),k)
    require(stats["stages"]==totals["stages"] and totals["source_kept"]==17 and
            stats["stages"]["p455"]["pair"]==5 and stats["stages"]["p455"]["source"]==7 and
            stats["stages"]["p455"]["deferred"]==4,"P455 karşılaştırması")
    for m,v in totals["stages"].items():
        for field in ("pair","unique","action","source","role","form","structure"):
            require(v[field]==sum(r["scores"][m][field] for r in rows),m+field)
        require(v["deferred"]==sum(not r["scores"][m]["n"] for r in rows),m)
    pairs = {k for k in base["keep_matches"] if prev["items"][k]["source"] in traces[k]["selected"]
             and hit(prev["items"][k]["action"], traces[k]["action"])}
    singles = {k for k in pairs if len(traces[k]["selected"])==1}
    require(set(side["pairs"])==pairs and set(side["singles"])==singles and
            set(side["lost"])==set(base["keep_matches"])-pairs and
            set(side["lost_single"])==set(base["keep_unique"])-singles and
            set(side["separate"])==set(base["separate"]) and set(side["left"])==set(base["left_review"]),"P455 koruma")
    for k,entry in side["separate"].items():
        require(entry["head_ok"]==hit(prev["items"][k]["head"],traces[k]["head"])
                and entry["proposal"]==bool(traces[k]["selected"]),k)
    require(set(side["controls"])==set(goal["controls"])|set(base["extra_controls"]) and
            all(v["retained"] and v["proposal"]==bool(traces[k]["selected"]) for k,v in side["controls"].items())
            and all(side["p454"][k]==read(RUN/"kontroller.json")[k] for k in ("kept","single","deferred")),"P454")
    require(stats["unscored"]=={k:t["selected"] for k,t in traces.items()
            if k not in goal["items"] and k not in prev["items"] and t["selected"]},"Kapsam dışı")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        table = list(csv.reader(stream,delimiter="\t"))
    require(len(table)==18 and all(len(r)==len(table[0]) for r in table)
            and [r[0] for r in table[1:]]==list(goal["items"]),"TSV")
    print("P456 makbuzu, 17 hedef, önceki kontroller ve 1.220 sözcük izi doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
