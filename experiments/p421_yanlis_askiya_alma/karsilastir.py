"""Yazılmış izleri sabit beklentilerle karşılaştırır. Adayları değiştirmez."""
import json
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p420_tamlayan_turu_kisi.uyum import MODES
from .hazirla import read, require, HERE


def matches(key, spec, owner):
    lemma, root, seq, final = _parse(key)
    if owner:
        return [lemma, root, final] == spec["left"] and seq == ("CASE_GEN",)
    tail = tuple(spec["suffix"])
    return final == "NOUN" and seq[-len(tail):] == tail


def result_at(row, code):
    """Yalnız P419'da gerçekten mümkün olan beklenen çift P420 kaybı olabilir."""
    if not row["aligned"]:
        return "alignment"
    if not row["search_complete"]:
        return "incomplete"
    if not row["owner_paths"] or not row["head_paths"]:
        return "missing_role"
    if not row["pairs"]:
        return "no_pair"
    if row["rf"] == "blocked":
        return "scope"
    if not row["rf_pairs"]:
        return "pair_filtered"
    if row["rf"] == "supported":
        return "supported"
    state = row["modes"][code]["state"]
    require(state in ("defer", "hypothesis"), "P420 durumu")
    return state


def compare_one(record, spec):
    row = dict(**spec, aligned=record["aligned"], modes={}, traces=[], gaps=record["gaps"],
               scope=[], remaining=[], projected=None, applied=False)
    if record["aligned"]:
        units = record["units"]
        a, b = units[spec["owner"]], units[spec["head"]]
        require(a["raw"] + " → " + b["raw"] == spec["phrase"], spec["phrase"])
        pair = (a["position"], b["position"])
        row.update(address=pair, search_complete=all(
            u["search_complete"] for u in units[spec["owner"]:spec["head"]+1]),
            owner_paths=[k for k in a["candidate_keys"] if matches(k, spec, True)],
            head_paths=[k for k in b["candidate_keys"] if matches(k, spec, False)],
            pairs=[], rf_pairs=[], rf="absent", p418="absent")
        def expected(keys):
            return [p for p in keys if p[0] in row["owner_paths"] and p[1] in row["head_paths"]]
        for entry in record["edges"]:
            last = entry["p420"]
            if last and (entry["owner"], last.get("next_head")) == pair:
                row["traces"].extend(t for t in last.get("person", []) if expected([t["alternative"]]))
            if (entry["owner"], entry["head"]) != pair:
                continue
            base, mid = entry["p418"], entry["p419"]
            rf = mid["modes"]["RF"]
            row.update(p418=base["state"], scope=base["scope"], remaining=rf["remaining"],
                       pairs=expected(base["support_pairs"]), rf=rf["state"],
                       rf_pairs=expected(mid["joint_nonfinite_free"] or base["support_pairs"]),
                       modes=last["modes"] if last else {})
            if entry["p416_if_link"]:
                proj = entry["p416_if_link"]
                row["projected"] = any(l in proj["owner"]["joint_compatible"] and
                                       r in proj["head"]["joint_compatible"] for l, r in row["rf_pairs"])
                row["projection_reasons"] = {k: v["reasons"] for k, v in proj.items()}
    row["outcomes"] = {m: result_at(row, m) for m in MODES}
    row["eligible"] = row["outcomes"]["P419"] == "hypothesis"
    row["false_deferral"] = bool(row["positive"] and row["eligible"] and row["outcomes"]["TK"] == "defer")
    return row


def compare(path):
    with path.open(encoding="utf8") as f:
        traces = {r["case"]: r for r in map(json.loads, f)}
    require(set(traces) == set("ABCD"), "Örnek sayısı")
    rows = [compare_one(traces[r["case"]], r) for r in read(HERE / "beklentiler.json")]
    return rows, traces


def summarize(rows, traces, checks):
    positive = [r for r in rows if r["positive"]]
    negative, = [r for r in rows if not r["positive"]]
    require(len(positive) == 4, "Olumlu kontroller")
    modes = {}
    for code in MODES:
        lost = [r["case"] for r in positive if r["eligible"] and r["outcomes"][code] == "defer"]
        kept = [r["case"] for r in positive if r["outcomes"][code] in ("hypothesis", "supported")]
        modes[code] = dict(lost=lost, kept=kept, negative=negative["outcomes"][code],
                           eligible=sum(r["eligible"] for r in positive))
    require(modes["TK"]["lost"] == [r["case"] for r in positive if r["false_deferral"]],
            "Yanlış askıya alma")
    unique = {u["raw"]: u["origin"] for r in traces.values() for u in r["units"]}
    return dict(phase="P421", modes=modes, checks=checks, surfaces=unique,
                not_tested=[r["case"] for r in positive if not r["eligible"]],
                projection_warnings=[r["case"] for r in positive if r["projected"] is False],
                agent_draft=True, independent_evaluation=False, model_training=False,
                applied=False, sealed_test_used=False, production_changed=False, source_changes=0)
