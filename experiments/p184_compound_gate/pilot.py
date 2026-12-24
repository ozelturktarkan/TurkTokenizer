from collections import Counter, defaultdict
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit.model import parse, target_id
from experiments.p177_document_train.valency import READERS
from experiments.p180_bulk_admission.run import P21, P25, read, records, sig
from experiments.p181_path_support import combined
from experiments.p181_path_support.run import context, label
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p184_compound_gate import model
from stable_p21 import ROOT, digest


TRAIN = ROOT/"experiments/p182_object_scope/runs/20261130T170206402116Z/train-evidence.jsonl"
REVIEW = ROOT/"experiments/p183_review/inceleme.jsonl"
EXPECTED = {"supported_poss": 118, "suspect": 53, "open_reading": 25, "supported_acc": 18}


def lines(path):
    with path.open(encoding="utf8") as stream:
        yield from map(json.loads, stream)


def train_pairs():
    # P182 already excluded overlapping source groups, contradictory labels and
    # missing physical pairs. Recover the exact owner offsets from the same UD sentence.
    targets = defaultdict(list)
    for r in lines(TRAIN):
        targets[r["group"], r["sid"]].append(r)
    table, counts = {}, Counter()
    for path in READERS:
        for doc, meta, rows in blocks(path):
            group = path.parent.name + ":" + (doc or "all")
            batch = targets.pop((group, meta["sent_id"]), [])
            if not batch:
                continue
            text = meta["text"]
            offsets = aligned(text, rows)
            ctx = context(text)
            units = {(u.start, u.end): u for u in ctx.units if u.index is not None}
            for r in batch:
                u = units[offsets[r["token"]]]
                words, i = ctx.words(u), u.index
                if r["text"] != text or words[i] != r["raw"] or r["index"] != i:
                    raise ValueError("TRAIN sözcük hizası değişti")
                counts["archived"] += 1
                if i == 0 or not model.word(words[i-1]):
                    continue
                left = next((t for t, span in offsets.items() if (v := units.get(span))
                             and v.group == u.group and v.index == i-1), None)
                if left is None:
                    continue
                vote = "linked" if left in r["owner_tokens"] else "other"
                root = parse(r["gold"])[0]
                cell = table.setdefault(model.form(words[i-1]), {}).setdefault(root, {"linked": 0, "other": 0})
                cell[vote] += 1
                cell.setdefault(vote+"_example", [group, r["sid"], left, r["token"]])
                counts[vote] += 1
    if targets or not counts["linked"] or not counts["other"]:
        raise ValueError("TRAIN bağı veya karşı örnek kaydı eksik")
    return table, counts


def cohort():
    focus = {}
    for r in lines(REVIEW):
        if r["group"] != "B":
            continue
        group = {"şüpheli": "suspect", "tam yol açık": "open_reading",
                 "destekli": "supported_"+r["side"].lower()}[r["reference_assessment"]]
        at = (r["id"], r["unit"])
        side = ("POSS", "ACC").index(r["side"])
        if at in focus or r["P181D_accept"] or r["paths"][side] != r["reference"] or (
                group.startswith("supported_") and r["reference"] != r["review_key"]):
            raise ValueError("P183 inceleme anahtarı uyuşmuyor")
        focus[at] = dict(r, cohort=group, expected_id=r["ids"][side])
    if Counter(t["cohort"] for t in focus.values()) != EXPECTED or (
            Counter(t["side"] for t in focus.values() if t["cohort"] == "suspect") != {"POSS": 46, "ACC": 7}):
        raise ValueError("P183 inceleme paydaları değişti")
    return focus


def observe(parent, evidence, r):
    d, can = parent.ranker.engine.decisions(r)
    if d and r["boundary"]["allowed"] and r["search_complete"] and can:
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        d = evidence.attach(ctx.words(u), u.index, d)
    old = parent.gate.decide(r["raw"], d, r["search_complete"], can)
    if not r["boundary"]["allowed"]:
        old = dict(accepted=False, reason=r["boundary"]["reason"], risk_score=None, calibrated_probability=None)
    return d, can, old


def plan_and_verify():
    plan = read(P25/"document-plan.json")
    roles = [set(plan[k]) for k in ("fit_documents", "threshold_documents", "dev_documents")]
    if any(plan["overlap_signatures"].values()) or len(set.union(*roles)) != sum(map(len, roles)):
        raise ValueError("CALIB ve DEV belge örtüşmesi")
    return plan


def calibrate(parent, evidence, plan):
    counts = {reason+"/"+ch: Counter() for reason in model.SOFT for ch in model.CHANNELS}
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if r["document"] not in plan["threshold_documents"]:
            if r["document"] not in plan["fit_documents"]:
                raise ValueError("Bilinmeyen CALIB belgesi")
            continue
        if sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlam imzası uyuşmuyor")
        d, _, old = observe(parent, evidence, r)
        key = model.bucket(old, d)
        if key:
            outcome = (label(d["path"]["key"] == r["gold_key"], r["source_label_resolved"])
                       if r["source_alignment"] == "EXACT_WORD" else "unaligned")
            counts[key][outcome] += 1
    enabled = [k for k, c in counts.items() if c["correct"] and sum(c.values()) == c["correct"]]
    return enabled, counts


def evaluate(parent, evidence, gate, plan, out):
    focus = cohort()
    units, reviewed, changes, openings = {}, [], [], []
    channel_counts = Counter()
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        if r["document"] not in plan["dev_documents"] or sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("DEV bağlamı değişti")
        at = r["id"], r["unit"]
        d, can, old = observe(parent, evidence, r)
        new = gate.decide(r["raw"], d, r["search_complete"], can) if r["boundary"]["allowed"] else old
        key = d["path"]["key"] if d else None
        group = model.bucket(old, d)
        opened = new["accepted"] and not old["accepted"]
        if new != old and not (opened and group and key == model.pair(key)[0]):
            raise ValueError("P181D kabulü veya kapsam dışı karar değişti")
        if at in units:
            raise ValueError("Yinelenen DEV birimi")
        units[at] = (key, old["accepted"], new["accepted"])
        if group:
            channel_counts[group] += 1
        if at not in focus and not opened:
            continue
        physical = target_id(d["path"], parent.codec, r["raw"])
        row = dict(id=r["id"], token=r["token"], unit=r["unit"], document=r["document"], word=r["raw"],
                   text=r["text"], key=key, reference=r["gold_key"], baseline_reason=old["reason"],
                   reason=new["reason"], witness=d.get(model.MARK), evidence_bucket=group,
                   accepted=new["accepted"], selected_id=physical, emitted_id=physical if opened else None)
        if opened:
            if physical != d[model.MARK]["suffix_id"]:
                raise ValueError("Yayımlanan fiziksel ek uyuşmuyor")
            openings.append(row)
        if at in focus:
            t = focus[at]
            if (r["source_alignment"] != "EXACT_WORD" or not r["source_label_resolved"] or
                    (r["token"], r["raw"], r["text"], key, r["gold_key"], physical, old["reason"], old["accepted"]) !=
                    (t["token"], t["word"], t["text"], t["reference"], t["reference"], t["expected_id"], t["gate_reason"], False)):
                raise ValueError("P183 yolu/ek ID/temel kapı uyuşmuyor "+t["case"])
            reviewed.append(dict(row, case=t["case"], cohort=t["cohort"], side=t["side"],
                                 review_key=t["review_key"], review_note=t["review_note"], expected_id=t["expected_id"]))
    if len(reviewed) != len(focus):
        raise ValueError("214 kayıt tam olarak eşleşmedi")
    arms = {k: Counter() for k in ("P181D", "P184")}
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        at = r["id"], r["unit"]
        status = r["runtime_status"]
        states = []
        for index, c in enumerate(arms.values(), 1):
            state = "bpe"
            if status == "SPLIT_SOURCE_TOKEN":
                state = "split"
                c["partial_morph"] += any(units[r["id"], j][index] for j in r["overlapping_units"] if (r["id"], j) in units)
            elif status == "EXACT_MORPH" and units[at][index]:
                state = label(units[at][0] == r["gold_key"], r["source_label_resolved"])
            states.append(state)
            c[state] += 1
            c["words"] += 1
        if states[0] != states[1]:
            if states[0] != "bpe":
                raise ValueError("Eski kabul kaybı")
            changes.append(dict(id=r["id"], token=r["token"], unit=r["unit"], word=r["raw"], states=states))
    if arms["P181D"] != Counter(read(combined.OUT/"sonuc.json")["source"]["P181"]):
        raise ValueError("P181D tüm DEV sayımları tekrarlanamadı")
    review = sorted(reviewed, key=lambda t: t["case"])
    summary = {}
    for name, total in EXPECTED.items():
        sub = [t for t in review if t["cohort"] == name]
        summary[name] = dict(total=total, evidence=sum(bool(t["evidence_bucket"]) for t in sub),
                             opened=sum(t["accepted"] for t in sub),
                             by_side={side: {"total": sum(t["side"] == side for t in sub),
                                             "opened": sum(t["accepted"] and t["side"] == side for t in sub)}
                                      for side in ("POSS", "ACC")})
    atomic_json(out/"inceleme-214.json", review)
    atomic_json(out/"dev-acilanlar.json", dict(units=openings, source_changes=changes))
    return arms, summary, channel_counts, review, openings


def live_check(out, review, openings):
    live = model.tokenizer(out)
    by_sentence = defaultdict(dict)
    for r in [*review, *openings]:
        by_sentence[r["text"]][r["unit"]] = r
    for text, rows in by_sentence.items():
        result = live.analyze_sentence(text)
        if live.decode(result["input_ids"]) != text:
            raise ValueError("Canlı geri çözüm uyuşmuyor")
        for j, r in rows.items():
            span = result["spans"][j]
            accepted = span["route"] == "MORPH"
            if (span["raw"] != r["word"] or span["proposal"]["path"]["key"] != r["key"] or
                    span["reason"] != r["reason"] or accepted != r["accepted"] or
                    (accepted and span["input_ids"][-1] != r["emitted_id"])):
                raise ValueError(f"Canlı yayın uyuşmuyor {r['id']} / {j}")
    return sum(map(len, by_sentence.values()))


def execute(out, tick):
    plan = plan_and_verify()
    tick("Arşivdeki temiz TRAIN tamlayan bağları ve karşı örnekler")
    table, train_counts = train_pairs()
    atomic_json(out/"train-pairs.json", table)
    parent = combined.tokenizer()
    evidence = model.Evidence(parent.analyzer, parent.codec, table)
    tick("A2 kanıt kollarının ayrı CALIB belgelerinde denetimi")
    enabled, calibration = calibrate(parent, evidence, plan)
    atomic_json(out/"gate.json", dict(identity=model.identity(parent), enabled=enabled,
                calibration=calibration, witnesses=digest(out/"train-pairs.json")))
    gate = model.bind(parent, out)
    gate_hash = digest(out/"gate.json")
    tick("Sabit P181D ile tüm DEV ve 214 kayıt")
    arms, summary, channels, review, opened = evaluate(parent, evidence, gate, plan, out)
    tick("214 kayıt ve bütün yeni kabullerde canlı yol, ek ID ve geri çözüm")
    checked = live_check(out, review, opened)
    if digest(out/"gate.json") != gate_hash:
        raise ValueError("DEV sırasında A2 değişti")
    gains = {k: arms["P184"][k]-v for k,v in arms["P181D"].items()}
    safe = (summary["supported_poss"]["opened"] > 0 and not summary["suspect"]["opened"]
            and not summary["open_reading"]["opened"] and gains["wrong"] == gains["unknown"] == 0
            and gains["partial_morph"] == 0 and gains["correct"] > 0)
    return dict(source=arms, delta=gains, cohorts=summary, evidence_by_bucket=channels, train=train_counts,
                enabled=enabled, calibration=calibration, live_checks=checked, pilot_criterion_met=safe,
                identities=model.identity(parent), gate_sha256=gate_hash)
