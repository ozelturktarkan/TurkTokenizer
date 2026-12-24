"""Dört metin için değişmemiş P418 → P419 → P420 zinciri. Beklentileri almaz."""
import json
import re

from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p418_tamlayan_tamlanan.bag import connect, stream_from_plan
from experiments.p418_tamlayan_tamlanan.pilot import project
from experiments.p419_bas_ve_fiilimsi.kapsam import assess
from experiments.p420_tamlayan_turu_kisi.uyum import review
from .hazirla import HERE, read, require


def candidates(plans, lock, tick):
    cache = read(HERE / "onbellek.json")
    missing = sorted({p.text[u.start:u.end] for p in plans.values() for u in p.units
                      if u.kind in MORPH_KINDS} - cache.keys())
    if missing:
        from typed_candidates_p21 import Analyzer
        tick("Eksik yazımlar için P21 adayları · " + ", ".join(missing))
        engine = Analyzer()
        require(engine.manifest() == lock["native_manifest"], "P21 aday sağlayıcısı")
        for raw in missing:
            data = engine.candidates(raw)
            require(data["raw"] == raw and type(data["search_complete"]) is bool, raw)
            cache[raw] = dict(raw=raw, origin="P21_NATIVE", search_complete=data["search_complete"],
                              candidate_keys=sorted({p["key"] for p in data["paths"]}))
    return cache


def trace(case, plan, cache, rules):
    # Ofsetler yalnız karşılaştırma için. Cümle ve noktalama yeniden yazılmaz.
    mapping = {}
    units = []
    for j, u in enumerate(plan.units):
        if u.kind in MORPH_KINDS:
            mapping[j] = len(units)
            raw = plan.text[u.start:u.end]
            units.append(dict(position=f"P421-{case}/{mapping[j]}", start=u.start,
                              end=u.end, **cache[raw]))
    expected = [m.span() for m in re.finditer(r"\w+", plan.text)]
    aligned = expected == [(u["start"], u["end"]) for u in units]
    result = dict(case=case, text=plan.text, aligned=aligned, units=units, gaps={}, edges=[])
    if not aligned:
        return result
    stream = list(stream_from_plan(plan, mapping, "P421-" + case, cache))
    by_position = {w.position: w for w in stream if w}
    index = {u["position"]: i for i, u in enumerate(units)}
    require(set(by_position) == set(index) and set(index).isdisjoint(rules.controls), case)
    edges, gaps = connect(stream, rules.controls)
    result["gaps"] = gaps
    by_pair = {(e["owner"], e["head"]): e for e in edges}
    words = {index[p]: w for p, w in by_position.items() if p not in gaps and w.complete and w.keys}
    for edge in edges:
        mid = assess(edge, edges, by_position, rules.controls)
        mid["phrase"] = " ".join(by_position[k].raw for k in
                                 (edge["owner"], *edge["between"], edge["head"]))
        state = mid["modes"]["RF"]["state"]
        effective = mid["joint_nonfinite_free"] or edge["support_pairs"]
        projection = {}
        if state in ("supported", "hypothesis"):
            projection = project(dict(edge, state=state, support_pairs=effective), by_position, rules)
        # P420 yalnız varsayımları denetler. Destekli çiftler için karar uydurma.
        checked = None if state == "supported" else review(mid, edge, by_pair, words, index)
        result["edges"].append(dict(owner=edge["owner"], head=edge["head"], p418=edge,
                                    p419=mid, p420=checked, p416_if_link=projection))
    return result


def predict(path, lock, tick):
    plans = {k: prepare_text(text) for k, text in read(HERE / "metinler.json").items()}
    cache = candidates(plans, lock, tick)
    rules = Rules()
    require(len(rules.controls) == 55, "Kontrol grupları")
    with path.open("w", encoding="utf8", newline="\n") as f:
        for i, (case, plan) in enumerate(plans.items(), 1):
            tick(f"{case} · {i}/{len(plans)} · {plan.text}")
            row = trace(case, plan, cache, rules)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
