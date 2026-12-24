"""Yalnız kapatılmış doğal izlerden ölç. Yapay denetimler ayrı tutulur."""
import csv
from collections import Counter
from .hazirla import HERE, PREV, RUN, read, write, lines, require
from .bag import CODES, MODES
from .kontrol import probes


def score(q,t):
    src = q["source"]
    modes = {}
    for mode,paths in t["modes"].items():
        codes = [b for b,k in t["paths"].items() if k in paths]
        modes[mode] = dict(paths=paths, codes=codes, n=len(paths), hit=src in paths,
                           single=paths==[src], wrong_single=len(paths)==1 and src not in paths,
                           lost=src not in paths)
    joint = modes["ortak"]
    status = ("ertele" if not joint["n"] else "kaynak_farki" if not joint["hit"] else
              "coklu" if joint["n"]>1 else "iki_kanit" if t["branches"] else "kosullu_tek")
    return dict(position=t["position"],raw=t["raw"],group=q["group"],source=src,
                source_kept=src in t["kept"],source_code=next((b for b,k in t["paths"].items() if k==src),None),
                previous=q["previous"],same_previous=q["previous"]==joint["paths"],
                scores=modes,branches=t["branches"],noun=t["noun"],holder=t["holder"],
                issue=t["issue"],term=t["term"],reason=t["reason"],status=status,applied=False)


def aggregate(rows):
    summary = {}
    for m in MODES:
        stages = [r["scores"][m] for r in rows]
        summary[m] = dict(total=len(stages),hit=sum(v["hit"] for v in stages),
                          single=sum(v["single"] for v in stages),wrong_single=sum(v["wrong_single"] for v in stages),
                          multiple=sum(v["n"]>1 for v in stages),empty=sum(not v["n"] for v in stages),
                          paths=sum(v["n"] for v in stages),
                          branches={b:sum(b in v["codes"] for v in stages) for b in CODES},
                          lost=[r["position"] for r in rows if r["scores"][m]["lost"]])
    return summary


def preserve(goal,ts,prior):
    base = goal["baseline"]
    frozen = read(RUN/"kontroller.json")
    review = read(PREV/"kosu_incelemesi.json")
    require(all(tr["kept"]==prior[k]["kept"] and not prior[k]["applied"] for k,tr in ts.items()), "P456 adayları")
    require(set(base["keep_matches"])==set(review["matches"]["ortak"]) and
            set(base["keep_unique"])==set(review["unique"]["ortak"]) and
            set(base["keep_structure"])==set(review["structure"]["ortak"]) and
            set(base["p455_keep_matches"])==set(frozen["pairs"]) and
            set(base["p455_keep_unique"])==set(frozen["singles"]) and
            set(base["p454_keep_matches"])==set(frozen["p454"]["kept"]) and
            set(base["p454_keep_unique"])==set(frozen["p454"]["single"]) and
            base["p454_keep_deferred"]==frozen["p454"]["deferred"], "Önceki kayıtlar")
    left = {k:review["left_review"][k] for k in base["left_review"]+base["boundary_review"]}
    controls = set(goal["controls"])|set(base["extra_controls"])|set(base["separate"])
    require(len(controls)==53 and len(left)==5, "Koruma kapsamı")
    return dict(previous=base,retained=len(ts),left=left,prior_rerun=False,applied=False,
                separate=sorted(controls),unexpected=[k for k in sorted(controls) if ts[k]["modes"]["ortak"]])


def table(rows):
    yield ["adres","yazım","grup","ad_kanıtı","sahip_kanıtı","iyelik_uyumu","dal","gerekçe","durum",
           "önceki_yol",*MODES,"ortak_dallar","ortak_kaynak","terim_tanığı","aday_korundu"]
    for r in rows:
        scores = r["scores"]
        yield [r["position"],r["raw"],r["group"],(r["noun"] or {}).get("number"),
               (r["holder"] or {}).get("number"),(r["holder"] or {}).get("agreement"),
               " ".join(r["branches"]),r["reason"],r["status"],len(r["previous"]),
               *(scores[m]["n"] for m in MODES)," ".join(scores["ortak"]["codes"]),
               int(scores["ortak"]["hit"]),len(r["term"]),int(r["source_kept"])]


def summarize(out, checks):
    data = list(lines(out/"izler.jsonl"))
    ts = {t["position"]:t for t in data}
    prior = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    require(len(ts)==len(data)==1220 and ts.keys()==prior.keys(), "İz kapsamı")
    for k,t in ts.items():
        m = t["modes"]
        require(not t["applied"] and set(m["bicim"])<=set(t["kept"]) and
                set(m["ortak"])==set(m["ad"])&set(m["sahip"]) and
                set(m["terim"])<=set(m["ortak"]) and set(m["ad"]+m["sahip"])<=set(m["bicim"]),k)
    goal = read(HERE/"hedefler.json")
    items = goal["items"]
    rows = [score(q,ts[k]) for k,q in items.items()]
    guard = goal["genitive_control"]
    control = score(guard,ts[guard["position"]])
    side = preserve(goal,ts,prior)
    # Aynı aday kümesi ve ayrı yapay birimler. Doğal izler tekrar çalıştırılmaz.
    synthetic = probes([ts[k] for k in items])
    require(len(rows)==6 and len(synthetic)==18 and all(q["kept"] for q in synthetic), "Yapay denetimler")
    side.update(genitive=control,synthetic=synthetic,checks=checks)
    extra = {k:t["modes"]["ortak"] for k,t in ts.items() if k not in items and
             k!=guard["position"] and t["paths"]}
    stages = aggregate(rows)
    comparison = dict(stages=stages,guard=aggregate([control]),unscored=extra,
                      changes={m:[r["position"] for r in rows if r["scores"][m]["paths"]!=r["scores"]["bicim"]["paths"]]
                               for m in MODES},applied=False)
    totals = dict(targets=len(rows),traces=len(ts),stages=stages,extra=len(extra),
                  source_kept=sum(r["source_kept"] for r in rows),
                  source_codes=dict(Counter(r["source_code"] or "yok" for r in rows)),
                  status=dict(Counter(r["status"] for r in rows)),
                  observed={b:sum(b in r["branches"] for r in rows) for b in CODES},
                  noun=sum(bool(r["noun"]) for r in rows),holder=sum(bool(r["holder"]) for r in rows),
                  term=sum(bool(r["term"]) for r in rows),genitive=control["status"],
                  synthetic={b:sum(q["match"] for q in synthetic if q["expected"]==b) for b in CODES})
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        csv.writer(f,delimiter="\t").writerows(table(rows+[control]))
    write(out/"karsilastirma.json",comparison)
    write(out/"kontroller.json",side)
    return dict(phase="P457",checks=checks,totals=totals,rows=rows,controls=side,comparison=comparison,
                agent_draft=True,independent_evaluation=False,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
