"""Paired full-DEV evaluation with separate ranking and emitted-ID accounting."""
from collections import Counter, defaultdict

from candidates_p21 import encodable, encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p195_chain_selector import learn, model
from pipeline_p21 import emit, propose
from stable_p21 import digest


def paired(ctx, parent, child):
    original = propose(ctx, parent.ranker, parent.analyzer, parent.codec)
    _, before = emit(ctx, original, parent.gate, parent.codec)
    proposed = dict(original)
    for j,p in original.items():
        a = before[j]
        if a["reason"] != "P180_BPE" or not p["boundary"]["allowed"]:
            continue
        u = ctx.units[j]
        paths = child.analyzer.candidates(a["raw"])["paths"]
        # Same update used by Ranker.choose, sharing the expensive P185 decision.
        d = child.ranker.update(ctx.words(u), u.index, paths, child.codec, p["decision"],
                                a["admission"], p["search_complete"])
        if d and model.MARK in d:
            proposed[j] = dict(p, decision=d, encodable=encodable(d["path"], child.codec))
    _, after = emit(ctx, proposed, child.gate, child.codec)
    return original, before, after


def evaluate(out, parent, child, plan, tick):
    counts = {k:Counter() for k in ("P185","P195")}
    metrics = {k:Counter() for k in model.CHANNELS}
    by_pair = defaultdict(Counter)
    disposition = Counter()
    roots, docs = set(), set()
    controls = {(r["id"],r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    review = {(r["id"],r["unit"]):r["cohort"] for r in read(model.p185.PARENT/"inceleme-214.json")}
    protected, changes = set(), []
    for n,(sid, rows, ctx) in enumerate(dev_sentences(plan), 1):
        proposals, before, after = paired(ctx, parent, child)
        aligned = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j,(a,b) in enumerate(zip(before, after, strict=True)):
            at = sid,j
            if at in controls:
                ctl = controls[at]
                if any((s["input_ids"],s["reason"]) != (ctl["P185_ids"],ctl["P185_reason"]) for s in (a,b)):
                    raise ValueError("P185 koruma kaydı değişti")
                protected.add(at)
            d = b["proposal"]
            w = d.get(model.MARK) if d else None
            if not w:
                if (a["input_ids"],a["admission"]) != (b["input_ids"],b["admission"]):
                    raise ValueError("Kapsam dışı karar değişti")
                continue
            raw, prev, key = a["raw"], a["proposal"]["path"]["key"], d["path"]["key"]
            old_ids = encode_path(a["proposal"]["path"], parent.codec, raw)
            ids = encode_path(d["path"], child.codec, raw)
            switch = key != prev
            if (a["route"] != "BPE" or a["reason"] != "P180_BPE" or not proposals[j]["boundary"]["allowed"]
                    or not proposals[j]["search_complete"] or not model.scope(raw,parent.analyzer.candidates(raw)["paths"])
                    or key not in proposals[j]["candidate_keys"] or prev != w["old_key"] or key != w["key"]
                    or model.parse(prev)[:2] != model.parse(key)[:2] or old_ids[0] != ids[0]
                    or switch != (old_ids != ids) or switch != (model.parse(prev)[2] != model.parse(key)[2])
                    or tuple(old_ids) != w["old_ids"] or tuple(ids) != w["ids"]):
                raise ValueError("P195 kapsamı veya fiziksel ek yolu uyuşmuyor")
            channel = w["channel"]
            m = metrics[channel]
            m["eligible"] += 1
            r = aligned.get(j)
            gold = r["gold_key"] if r and r["source_label_resolved"] else None
            ambiguous_ref = review.get(at) in ("suspect","open_reading")
            hidden_name = model.proper(gold)
            state = ("unaligned" if not r else "unknown" if not gold else "hidden_name" if hidden_name else
                     "A3_correct_A2_rejected" if prev == gold else
                     "A3_missed" if gold in proposals[j]["candidate_keys"] else "A1_missing")
            disposition[state] += 1
            opened = b["route"] == "MORPH"
            if b["input_ids"] != (ids if opened else a["input_ids"]):
                raise ValueError("Yayımlanan ID yolu uyuşmuyor")
            if not switch and not opened:
                continue
            if hidden_name:
                m["name_touched"] += 1
            rank_outcome = "kept"
            if switch:
                rank_outcome = ("unresolved" if not gold else "fixed" if key == gold else
                                "lost" if prev == gold else "other")
                m[rank_outcome] += 1
                if gold and not ambiguous_ref and not hidden_name:
                    m["review_clear_"+rank_outcome] += 1
            if opened:
                result = source_state(r, after)[0] if r else "unaligned"
                m["opened_"+result] += 1
                if ambiguous_ref:
                    m["review_risk"] += 1
                if result == "correct" and not ambiguous_ref and not hidden_name:
                    roots.add(model.parse(key)[0])
                    docs.add(r["document"])
            else:
                result = "bpe"
            pair = model.structural.shape(prev)+" → "+model.structural.shape(key)
            by_pair[pair][rank_outcome+"/"+result] += 1
            changes.append(dict(id=sid, unit=j, document=rows[0]["document"], text=ctx.text, word=raw,
                                channel=channel, before=prev, after=key, reference=gold, review=review.get(at),
                                before_path_ids=old_ids, after_path_ids=ids, before_emitted=a["input_ids"],
                                after_emitted=b["input_ids"], rank=rank_outcome, outcome=result, reason=b["reason"]))
        for arm, spans in (("P185",before),("P195",after)):
            for r in rows:
                state, partial = source_state(r, spans)
                counts[arm].update({state:1, "partial_morph":int(partial), "words":1})
        if n%250 == 0:
            tick(f"DEV {n} cümle")
    if counts["P185"] != Counter(read(P185_RUN/"result.json")["source"]["P185"]):
        raise ValueError("P185 DEV tabanı yeniden üretilemedi")
    if len(protected) != 4 or protected != set(controls):
        raise ValueError("P185 koruma paydası eksik")
    old, new = counts.values()
    switched = metrics["switch"]
    safe = (new["correct"] > old["correct"] and new["bpe"] < old["bpe"]
            and all(new[k] == old[k] for k in ("wrong","unknown","split","partial_morph","words"))
            and all(not m[k] for m in metrics.values() for k in ("review_risk","opened_unaligned","name_touched"))
            and len(roots) >= 2 and len(docs) >= 2)
    a3_gain = (switched["fixed"] > switched["lost"] and switched["opened_correct"] > 0
               and switched["review_clear_fixed"] > switched["review_clear_lost"])
    atomic_json(out/"changes.json", changes)
    return dict(counts=counts, channels=metrics, correct_roots=len(roots), correct_docs=len(docs),
                candidate_status=disposition, by_chain_pair=by_pair, controls=len(protected),
                safe_coverage=safe, a3_gain=a3_gain, passed=safe and a3_gain)


def execute(out, tick):
    plan = plan_and_verify()
    parent = model.p185.tokenizer()
    prior = read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id) != (prior["a1"],prior["a3"],prior["gate"]):
        raise ValueError("P185 çalışma zamanı kimlikleri uyuşmuyor")
    tick("Sabit TRAIN bağlam puanları ve ayrı CALIB belgeleri")
    scorer = model.Scorer(parent, model.Inventory(parent.analyzer))
    _, blocked = learn.overlap(plan)
    cfg = learn.calibrate(parent, scorer, plan, blocked, out, tick)
    frozen = digest(out/"gate.json")
    child = model.bind(parent, scorer, out)
    tick("Dondurulmuş A3 ve yeni A2 ile bütün DEV sözcükleri")
    result = evaluate(out, parent, child, plan, tick)
    if digest(out/"gate.json") != frozen:
        raise ValueError("DEV sırasında A2 değişti")
    return dict(result, a1=child.a1_contract_id, a3=scorer.model_id, a2=child.gate.model_id,
                calibration=cfg["channels"], blocked_texts=len(blocked), train_sha256=digest(model.TRAIN_TABLE))
