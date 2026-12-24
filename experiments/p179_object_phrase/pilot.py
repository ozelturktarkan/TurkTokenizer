from collections import Counter
import json

from a23.runtime import Tokenizer
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p166_pair_local.run import groups, read
from experiments.p176_poss_acc_refit import data, model, pilot
from experiments.p179_object_phrase.model import ACC, BASE, P178, POSS, Scorer, phrase
from training_controls.architecture_p21.gate_train import eligible


LENTIL = ("3.228.16", 12)
STOCK = ("3.228.12", 106)


def uid(row):
    return row["id"], row["unit"]


def keyed(rows):
    result = {uid(r):r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Yinelenen hedef birimi")
    return result


def pair_key(root, side):
    return json.dumps([root, "NOUN", [[side, "-"]], "NOUN"], ensure_ascii=False, separators=(",", ":"))


def trace(row, scorer):
    plan, _ = data.context(row["text"])
    unit = plan.units[row["unit"]]
    words, i = plan.words(unit), unit.index
    if words[i] != row["raw"]:
        raise ValueError("Bağlam birimi farklı")
    keys = sorted({p["key"] for p in scorer.provider.candidates(words[i])["paths"]})
    evidence = phrase(words, i, keys)
    if not evidence:
        return None
    before = model.Scorer.score(scorer, words, i, keys)
    after = scorer.score(words, i, keys)
    return dict(**evidence, keys=keys, before=before.total, after=after.total,
                changed=before != after)


def decision_state(d):
    return d["key"], d["accepted"], d["emitted_id"]


def compare(rows, previous, scorer, codec, readings):
    if rows.keys() != previous.keys() or not readings.keys() <= rows.keys():
        raise ValueError("P178 ve P179 hedefleri eşleşmiyor")
    changes, reviewed, witnesses = [], [], []
    paired = Counter()
    for ident, row in rows.items():
        old = previous[ident]
        if any(row[k] != old[k] for k in ("raw", "text", "document", "gold_key", "reference_suffix_id", "P21")):
            raise ValueError(f"P21 veya kaynak referansı farklı {ident}")
        a, b = old["P178"], row["P179"]
        proof = trace(row, scorer)
        if proof:
            witnesses.append(dict(id=ident[0], unit=ident[1], raw=row["raw"], **proof))
        if a["key"] != b["key"] and not (proof and proof["changed"]):
            raise ValueError(f"Etkin kural dışında A3 yolu değişti {ident}")
        if decision_state(a) != decision_state(b):
            changes.append(dict(id=ident[0], unit=ident[1], text=row["text"], raw=row["raw"],
                                P178=a, P179=b, proof=proof))
        for k in ("wrong", "unknown", "strict_id"):
            paired[k+"_gained"] += not a[k] and b[k]
            paired[k+"_lost"] += a[k] and not b[k]
        paired["selection_loss"] += a["key"] == row["gold_key"] and b["key"] != row["gold_key"]
        if ident not in readings:
            continue
        side = readings[ident]["reading"]
        detail = dict(id=ident[0], unit=ident[1], text=row["text"], raw=row["raw"],
                      reading=side, source_key=row["gold_key"], proof=proof, P21=row["P21"], P178=a, P179=b)
        if side is not None:
            # The older review judged the suffix function. Only the two named
            # simple noun targets have an independently specified complete path.
            for name in ("P21", "P178", "P179"):
                d = detail[name]
                detail[name+"_side_ok"] = model.parse(d["key"])[2][-1][0] == side
        if ident in (LENTIL, STOCK):
            root = "mercimek" if ident == LENTIL else "su"
            expected = pair_key(root, side)
            target = model.reference_id(scorer.provider.candidates(row["raw"]), expected, codec, row["raw"])
            if target != (223449 if ident == LENTIL else 224952):
                raise ValueError("Fiziksel hedef ID sözleşmesi farklı")
            detail.update(expected_key=expected, expected_id=target)
            for name in ("P21", "P178", "P179"):
                d = detail[name]
                detail[name+"_path_ok"] = d["key"] == expected
                detail[name+"_emits_expected"] = d["key"] == expected and d["accepted"] and d["emitted_id"] == target
        reviewed.append(detail)
    return dict(changes=changes, paired=dict(paired), review=reviewed, witnesses=witnesses)


def execute(out, tick):
    old = Tokenizer()
    scorer = Scorer(old.scorer, old.analyzer)
    splits, blocked = data.partitions()
    tick("CALIB belgelerinde P179 puanları")
    cal, cal_sigs = data.evaluation("calib", splits, blocked, set())
    fit_sigs = {data.context(r["text"])[1] for r in cal if r["document"] in splits["fit"]}
    if any(data.context(r["text"])[1] in fit_sigs for r in cal if r["document"] in splits["threshold"]):
        raise ValueError("CALIB fit/eşik içerik örtüşmesi")
    predictions = pilot.predict(cal, old, scorer)
    support = {role:Counter(changed=0, eligible_labelled_changed=0, compound=0) for role in ("fit","threshold")}
    for _,r,active,_ in predictions:
        if active:
            proof = trace(r, scorer)
            if proof:
                role = "fit" if r["document"] in splits["fit"] else "threshold"
                support[role]["compound"] += proof["kind"] == "compound"
                support[role]["changed"] += proof["changed"]
                support[role]["eligible_labelled_changed"] += bool(proof["changed"] and eligible(r) and r["source_label_resolved"])
    tick("P179 A2 eğitimi ve ayrı belgelerde eşik seçimi")
    fitted, calibration = pilot.calibrate(predictions, splits, old, scorer)
    fitted.update(version="P179-object-phrase-A2", parent_a3=scorer.parent_id)
    atomic_json(out/"admission-model.json", fitted)
    gate = model.load_gate(scorer, out/"admission-model.json")
    threshold, _ = pilot.measure([r for r in predictions if r[0]["document"] in splits["threshold"]], old, gate)
    t = threshold["P176"]
    if t.get("scoped_accepted_wrong", 0) > calibration["wrong_budget"] or t["unknown"] > threshold["P21"]["unknown"]:
        raise ValueError("CALIB yanlış veya belirsiz kabul bütçesi aşıldı")
    del cal, predictions
    tick("A2 sabit · yeniden kullanılan DEV ve 77 tanı hedefi")
    dev, sigs = data.evaluation("dev", splits, blocked, set())
    if sigs & cal_sigs:
        raise ValueError("DEV/CALIB içerik örtüşmesi")
    metrics, details = pilot.measure(pilot.predict(dev, old, scorer), old, gate)
    metrics["P179"] = metrics.pop("P176")
    metrics["paired_vs_P21"] = metrics.pop("paired")
    for r in details:
        r["P179"] = r.pop("P176")
    prior = read(P178/"result.json")["dev"]
    if metrics["P21"] != prior["P21"]:
        raise ValueError("DEV P21 ölçümü değişti")
    metrics["P178"] = prior["P178"]
    readings = keyed(read(BASE/"review.json"))
    comparisons = compare(keyed(details), keyed(read(P178/"dev-id-decisions.json")), scorer, old.codec, readings)
    atomic_json(out/"dev-id-decisions.json", details)
    atomic_json(out/"comparisons.json", comparisons)
    reviewed = keyed(comparisons["review"])
    focus, stock = reviewed[LENTIL], reviewed[STOCK]
    fixed = groups()
    protected = fixed["adj59"] + fixed["noun45"]
    if len(protected) != 104 or any(scorer.active(r["raw"]) for r in protected):
        raise ValueError("104 tarihsel kontrol P21 geçişi dışında")
    # Inspect actual emissions with the newly bound gate at the normal text entry.
    live = Tokenizer(scorer, gate)
    for r in (focus, stock):
        result = live.analyze_sentence(r["text"])
        span = result["spans"][r["unit"]]
        d = r["P179"]
        if (live.decode(result["input_ids"]) != r["text"] or span["raw"] != r["raw"] or
                span["proposal"]["path"]["key"] != d["key"] or (span["route"] == "MORPH") != d["accepted"] or
                (d["accepted"] and span["input_ids"][-1] != d["emitted_id"])):
            raise ValueError("Canlı seçim veya yayımlanan ek ID ölçümle uyuşmuyor")
    paired = comparisons["paired"]
    review_loss = sum(r["P178_side_ok"] and not r["P179_side_ok"] for r in reviewed.values() if r["reading"])
    stock_safe = stock["P179_path_ok"] and (stock["P179_emits_expected"] or not stock["P179"]["accepted"])
    if not (focus["P179_path_ok"] and stock_safe):
        verdict = "Hedef ayrımı sağlanmadı"
    elif paired["wrong_gained"] or paired["unknown_gained"] or paired["strict_id_lost"] or paired["selection_loss"] or review_loss:
        verdict = "Hedef ayrıldı · gerileme incelemesi"
    elif not focus["P179_emits_expected"]:
        verdict = "A3 hedefi ayırdı · A2 çekimser"
    elif not all(c["eligible_labelled_changed"] for c in support.values()):
        verdict = "Hedef ID yayımlandı · değişen örneklerde doğrudan CALIB desteği eksik"
    else:
        verdict = "Hedef ID yayımlandı · tavuk suyu korundu"
    return dict(verdict=verdict, dev=metrics, vs_P178=paired, review_loss=review_loss,
                focus=focus, compound=stock, calibration=calibration, rule_support=support,
                threshold=fitted["threshold"], threshold_P179=t, a1=old.a1_contract_id, a3=scorer.model_id,
                a2=gate.model_id, parent_a3=scorer.parent_id, adjustment=scorer.adjustment,
                historical_outside_scope=len(protected), production_changed=False)
