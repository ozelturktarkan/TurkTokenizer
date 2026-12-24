import math
from itertools import groupby

from candidates_p21 import encode_path
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p239_aorist_labels.pilot import RefittedGate
from experiments.p241_right_aorist.model import shift
from experiments.p241_right_aorist.pilot import fit_weight, snapshot
from experiments.p242_dative_aorist.pilot import physical
from pipeline_p21 import emit
from stable_p21 import digest
from training_controls.architecture_p21.gate_train import eligible, fit, scores, threshold
from .material import ADJ, ADJ_IDS, BASE, CALIB, P246, PLAN, panel, parent, partitions, verify_inputs
from .model import MARK, VocalYapTokenizer

OUTPUTS = ("run.json", "gate.json", "witnesses.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    parent.verify()
    return verify_inputs()


def load_tokenizer():
    prior = parent.NominalTokenizer(*parent.load_frozen())
    prior.bind(parent.P245 / "gate.json")
    prior.gate = parent.bind(prior.gate, P246 / "gate.json")
    result = read(P246 / "result.json")
    if (prior.a1_contract_id, prior.scorer.model_id, prior.gate.model_id) != (
            result["a1"], result["a3"], result["a2"]):
        raise ValueError("Donmuş P246 yeniden yüklenemedi")
    return VocalYapTokenizer(prior)


def witness_scores(rt, fitted, votes):
    training = []
    for v in votes:
        ctx = prepare_text(v["text"])
        _, proposals, _ = rt.prepare(ctx)
        i, = (i for i,u in enumerate(ctx.units) if u.start == v["start"])
        p = proposals[i]
        d = p["decision"]
        if (not p["boundary"]["allowed"] or not parent.applies("geri", d) or MARK in d
                or d[parent.MARK] != v["link"] or encode_path(d["path"], rt.codec, "geri") != ADJ_IDS):
            raise ValueError("P246 dış tanık yolu değişti " + v["sid"])
        result = fitted.decide("geri", d, p["search_complete"], p["encodable"])
        if result["risk_score"] is None:
            raise ValueError("Tanığın yeni A2 puanı eksik " + v["sid"])
        training.append(dict(v, archived_score=v["score"], score=result["risk_score"]))
    return training


def calibrate(rt, votes, out, tick):
    plan, learn, hold = partitions([dict(doc=v["document"], text=v["text"]) for v in votes])
    folds = {"fit": [], "threshold": []}
    support = {f:dict(marked=0, correct=0, incorrect=0, unverified=0) for f in folds}
    seen = set()
    for n, (sid, block) in enumerate(groupby(records(CALIB), key=lambda r:r["id"]), 1):
        items = list(block)
        text, doc = items[0]["text"], items[0]["document"]
        ctx = prepare_text(text)
        if sid in seen or doc not in learn | hold or signature(ctx) != plan["context_by_id"][sid]:
            raise ValueError("CALIB belge ayrımı veya cümle kimliği uyuşmuyor " + sid)
        seen.add(sid)
        fold = "fit" if doc in learn else "threshold"
        _, proposals, _ = rt.prepare(ctx)
        for r in items:
            u = ctx.units[r["unit"]]
            if (doc,text,u.start,u.end,text[u.start:u.end]) != (r["document"],r["text"],r["start"],r["end"],r["raw"]):
                raise ValueError("CALIB sözcük konumu uyuşmuyor " + sid)
            p = proposals[r["unit"]]
            d = p["decision"]
            row = dict(raw=r["raw"], document=doc, decision=d, boundary=p["boundary"],
                       search_complete=p["search_complete"], encodable=p["encodable"],
                       source_label_resolved=r["source_label_resolved"], correct=bool(d and d["path"]["key"] == r["gold_key"]))
            folds[fold].append(row)
            if d and MARK in d:
                support[fold]["marked"] += 1
                outcome = "correct" if row["correct"] else "incorrect"
                support[fold][outcome if eligible(row) and row["source_label_resolved"] else "unverified"] += 1
        if n % 500 == 0:
            tick(f"P247 A3 ile CALIB · {n} cümle")
    l2 = read(P246 / "gate.json")["l2"]
    cfg = fit(folds["fit"], folds["threshold"], rt.frequencies, "evidence", l2)
    if set(cfg["fit_documents"]) != learn or set(cfg["threshold_documents"]) != hold:
        raise ValueError("P247 A2 belge kimlikleri doğrulanamadı")
    training = witness_scores(rt, RefittedGate(cfg, rt.frequencies), votes)
    atomic_json(out / "witnesses.json", training)
    weight = fit_weight(training, l2)
    cfg["base_threshold"] = cfg["threshold"]
    if support["threshold"]["marked"]:
        held = folds["threshold"]
        probs = [shift(p, weight) if p is not None and MARK in r["decision"] else p
                 for r,p in zip(held, scores(held, cfg, rt.frequencies), strict=True)]
        cfg["threshold"] = threshold(held, probs)
    cfg.update(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.frozen_gate.model_id,
               scope="P247_changed_paths_only", support=support, witness_weight=weight,
               witness_sha256=digest(out / "witnesses.json"), calibration=digest(CALIB),
               document_plan=digest(PLAN), preparation=digest(BASE / "preparation.json"))
    path = out / "gate.json"
    atomic_json(path, cfg)
    rt.bind(path)
    return cfg


def measure(rt, c):
    ctx = prepare_text(c["text"])
    original, proposals, notes = rt.prepare(ctx)
    old_ids, before = emit(ctx, original, rt.frozen_gate, rt.codec)
    new_ids, after = emit(ctx, proposals, rt.gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("Metin birebir geri çözülemedi " + c["sid"])
    i, = (i for i,s in enumerate(before) if s["start"] == c["start"] and s["raw"] == "geri")
    old, new = (snapshot(spans[i], rt.codec) for spans in (before, after))
    frozen = c["before"]
    if (any(old[k] != frozen[k] for k in ("key","ids","route","emitted","reason"))
            or not math.isclose(old["score"], frozen["score"], rel_tol=0., abs_tol=1e-9)):
        raise ValueError("P246 arşiv kararı uyuşmuyor " + c["sid"])
    changed = []
    for a,b in zip(before, after, strict=True):
        if physical(a) != physical(b):
            changed.append(b["start"])
        if MARK not in (b["proposal"] or {}) and (a["proposal"] != b["proposal"] or a["admission"] != b["admission"]):
            raise ValueError("Kapsam dışı P246 kararı değişti " + c["sid"])
    link = (after[i]["proposal"] or {}).get(MARK)
    linked = bool(link and link["head_start"] == c.get("head_start") and link["verb_surface"] == c.get("verb")
                  and ctx.text[link["head_start"]:link["verb_start"]].strip() == "vokal")
    a3 = new["key"] == ADJ and new["ids"] == ADJ_IDS
    accepted = a3 and new["route"] == "MORPH" and new["emitted"] == ADJ_IDS
    return dict(**{k:v for k,v in c.items() if k != "before"}, p246=old, p247=new, note=notes[i],
                marked=bool(link), linked=linked, exact_a3=a3, exact_a2=accepted,
                base_score=after[i]["admission"].get("base_score"),
                unchanged=old_ids == new_ids and not changed and old == new,
                other_changes=[s for s in changed if s != c["start"]])


def execute(out, tick):
    cases, votes = panel()
    tick("P246 A3 ve A2 yükleniyor")
    rt = load_tokenizer()
    tick("P247 A3 için 24 CALIB öğrenme ve 17 eşik belgesi, 12 ayrı TRAIN tanığı")
    cfg = calibrate(rt, votes, out, tick)
    tick("10 hedef ve 35 kontrolde A3, A2 ve fiziksel ID karşılaştırması")
    rows = [measure(rt, c) for c in cases]
    atomic_json(out / "decisions.json", rows)
    targets = [r for r in rows if r["group"] == "target"]
    groups = {"gains": {"gain"}, "adverbs": {"adverb", "motion"}, "missing_head": {"no_head"},
              "indirect": {"separated_clear", "coordination_shared_possible", "different_object"},
              "other_nouns": {"noun"}, "remaining": {"remaining"}}
    controls = {}
    for name, tags in groups.items():
        group = [r for r in rows if r["group"] in tags]
        controls[name] = dict(total=len(group), unchanged=sum(r["unchanged"] for r in group),
                              triggered=sum(r["marked"] for r in group))
    return dict(baseline="P185", parent="P246", a1=rt.a1_contract_id, a3=rt.scorer.model_id,
                a2=rt.gate.model_id, parent_a2=rt.frozen_gate.model_id, targets=len(targets),
                linked=sum(r["linked"] for r in targets), selected=sum(r["exact_a3"] for r in targets),
                accepted=sum(r["exact_a2"] for r in targets), linked_and_accepted=sum(r["linked"] and r["exact_a2"] for r in targets),
                accepted_without_witness_at_same_threshold=sum(r["base_score"] is not None and cfg["threshold"] is not None
                      and r["base_score"] >= cfg["threshold"] for r in targets),
                witnesses=len(votes), threshold=cfg["threshold"], support=cfg["support"], controls=controls,
                other_span_changes=sum(len(r["other_changes"]) for r in rows))
