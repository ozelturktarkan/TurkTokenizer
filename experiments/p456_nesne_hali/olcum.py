"""Öneri dosyası kapandıktan sonra kaynak, taslak ve önceki kararı ayrı ölç."""
from collections import Counter
import csv
from .hazirla import HERE, PREV, RUN, read, lines, write, require
from .bag import FLAGS, shape
from experiments.p455_iyelik_belirtme.olcum import agrees

MODES = ("p455", "eylem", "ortak")


def assess(q, paths, edge, head):
    forms = sorted({shape(k) for k in paths})
    found = q["source"] in paths
    act = agrees(q["action"], edge)
    role = bool(edge and q["action"]["position"] == edge["position"])
    head_ok = agrees(q["head"], head) if q["head"] else None
    draft = forms == [q["group"]]
    return dict(n=len(paths), actions=len(edge["keys"]) if edge else 0, forms=forms,
                role=role, action=act, head=head_ok, source=found, pair=found and act,
                unique=bool(found and act and len(paths)==len(edge["keys"])==1),
                form=draft, structure=draft and act and head_ok is not False,
                earlier=q["earlier"] in paths if q["earlier"] else None)


def score(q, t, before):
    old = before["modes"]["ortak"]
    scores = {"p455": assess(q, old, before["action"], before["head"]),
              "eylem": assess(q, old, t["action"], t["head"]),
              "ortak": assess(q, t["selected"], t["action"], t["head"])}
    return dict(**q, scores=scores, previous=old, selected=t["selected"], predicted=t["form"],
                reason=t["reason"], governor=t["governor"], proposed_action=t["action"],
                proposed_head=t["head"], proposed_left=t["left"], relation=t["relation"],
                left_ok=agrees(q["left"], t["left"]) if q["left"] else None,
                left_alt=agrees(q["left"], t["left_alt"]) if q["left"] else None,
                kept=q["source"] in t["kept"], applied=False,
                branches={b:dict(n=len(keys), source=q["source"] in keys) for b,keys in t["branches"].items()})


def aggregate(rows):
    result = {}
    for m in MODES:
        a = [r["scores"][m] for r in rows]
        result[m] = dict(total=len(a), deferred=sum(not x["n"] for x in a),
                         target_single=sum(x["n"]==1 for x in a),
                         action_multiple=sum(x["actions"]>1 for x in a),
                         **{k:sum(x[k] for x in a) for k in ("role","action","form","source","pair","unique","structure")})
    return result


def prior(goal, traces, old, checks):
    saved = read(PREV/"hedefler.json")
    base = goal["baseline"]
    pairs, singles, separate, left = [], [], {}, {}
    for k,q in saved["items"].items():
        t = traces[k]
        require(q["source"] in t["kept"], k)
        if q["action"]:
            if q["source"] in t["selected"] and agrees(q["action"], t["action"]):
                pairs.append(k)
                if len(t["selected"]) == 1:
                    singles.append(k)
        else:
            separate[k] = dict(proposal=bool(t["selected"]), role=bool(t["role"]),
                               head_ok=agrees(q["head"], t["head"]))
        if k in base["left_review"]:
            left[k] = dict(source=q["left"], proposed=t["left"], alternative=t["left_alt"],
                           direct=agrees(q["left"], t["left"]), possible=agrees(q["left"], t["left_alt"]))
    frozen = read(RUN/"kontroller.json")
    require(set(frozen["kept"])==set(base["p454_keep_matches"]) and
            set(frozen["single"])==set(base["p454_keep_unique"]) and
            frozen["deferred"]==base["p454_keep_deferred"] and
            set(frozen["extras"])==set(base["extra_controls"]), "P454")
    kept = {}
    for k,q in dict(goal["controls"], **frozen["extras"]).items():
        t = traces[k]
        kept[k] = dict(status=q.get("status","ek"), retained=t["kept"]==old[k]["kept"],
                       proposal=bool(t["selected"]), role=bool(t["role"]))
    require(len(kept)==51 and len(left)==len(separate)==2,"Ayrı kontroller")
    return dict(checks=checks, pairs=pairs, singles=singles, separate=separate, left=left,
                lost=sorted(set(base["keep_matches"])-set(pairs)),
                lost_single=sorted(set(base["keep_unique"])-set(singles)),
                p454={k:frozen[k] for k in ("kept","single","deferred")}, controls=kept,
                p454_rerun=False, applied=False)


def table(rows):
    yield ["adres","yazım","P455_grup","taslak","öneri","eylem","eylem_yolu","sol_bağ","gerekçe",
           *FLAGS,"P455_çift","eylem_çift","ortak_çift","tek_çift","taslak_yapı","kaynak_korundu",
           "hedef_sayısı","eylem_sayısı","sol_uyum","baş_uyum","önceki_inceleme"]
    for r in rows:
        s = r["scores"]["ortak"]
        yield [r["position"],r["raw"],r["subset"],r["group"],r["predicted"] or "ertele",
               (r["proposed_action"] or {}).get("raw",""),r["governor"],r["relation"],r["reason"],
               *(r["branches"][b]["n"] for b in FLAGS), *(int(r["scores"][m]["pair"]) for m in MODES),
               int(s["unique"]),int(s["structure"]),int(r["kept"]),s["n"],s["actions"],
               r["left_ok"],s["head"],s["earlier"]]


def summarize(out, checks):
    goal = read(HERE/"hedefler.json")
    old = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    data = list(lines(out/"izler.jsonl"))
    traces = {t["position"]:t for t in data}
    require(len(data)==len(traces)==1220 and traces.keys()==old.keys(), "Kapsam")
    for k,t in traces.items():
        require(not t["applied"] and t["kept"]==old[k]["kept"] and set(t["selected"])<=set(t["kept"]), k)
    rows = [score(q,traces[k],old[k]) for k,q in goal["items"].items()]
    control = prior(goal,traces,old,checks)
    unique = {}
    for r in rows:
        addr = (r["signature"], r["start"])
        first = unique.setdefault(addr,r)
        require(first["raw"]==r["raw"] and first["source"]==r["source"] and
                first["scores"]==r["scores"],"Tekrarlı cümlede fark")
    known = set(goal["items"]) | set(read(PREV/"hedefler.json")["items"])
    extra = {k:t["selected"] for k,t in traces.items() if k not in known and t["selected"]}
    compare = dict(stages=aggregate(rows), deduplicated=aggregate(list(unique.values())),
                   by_subset={g:aggregate([r for r in rows if r["subset"]==g]) for g in ("oneri","erteleme")},
                   by_group={g:aggregate([r for r in rows if r["group"]==g])
                             for g in ("belirtme","yalin_iyelik","iyelik_belirtme")},
                   unscored=extra, changes={}, applied=False)
    for name in ("pair","source","structure"):
        groups = [{r["position"] for r in rows if r["scores"][m][name]} for m in MODES]
        a,b,c = groups
        compare["changes"][name] = dict(baseline=sorted(a), final=sorted(c), lost=sorted(a-c),
                                        gained=sorted(c-a), action_gain=sorted(b-a), action_loss=sorted(a-b))
    branches = {}
    for code, scope in {"K04.1":{"belirtme","iyelik_belirtme"}, "K04.2":{"yalin_iyelik"},
                        "K04.3":{"iyelik_belirtme"}}.items():
        relevant = [r for r in rows if r["group"] in scope]
        branches[code] = dict(total=len(relevant), active=sum(bool(r["branches"][code]["n"]) for r in relevant),
                              structure=sum(r["scores"]["ortak"]["structure"] for r in relevant),
                              source=sum(r["branches"][code]["source"] for r in relevant),
                              outside=sum(bool(r["branches"][code]["n"]) for r in rows if r["group"] not in scope))
    totals = dict(targets=len(rows), traces=len(traces), stages=compare["stages"], branches=branches,
                  distinct=len(unique), signatures=len({r["signature"] for r in rows}), extra=len(extra),
                  source_kept=sum(r["kept"] for r in rows), reasons=dict(Counter(r["reason"] for r in rows)),
                  p455_pairs=len(control["pairs"]), p455_singles=len(control["singles"]),
                  recovered=[r["position"] for r in rows if r["subset"]=="erteleme" and r["scores"]["ortak"]["pair"]],
                  lost=compare["changes"]["pair"]["lost"])
    write(out/"kontroller.json",control)
    write(out/"karsilastirma.json",compare)
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        csv.writer(f,delimiter="\t").writerows(table(rows))
    return dict(phase="P456", checks=checks, totals=totals, rows=rows, controls=control, comparison=compare,
                agent_draft=True, independent_evaluation=False, applied=False, production_changed=False,
                training_applied=False, calibration_applied=False, sealed_test_used=False)
