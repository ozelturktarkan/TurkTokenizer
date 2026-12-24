from collections import Counter, defaultdict

from candidates_p21 import encodable, encode_path
from context_p21 import signature, source_view
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit.model import parse
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context, label
from experiments.p181_path_support.support import TRAIN
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p190_bare_names import model
from morphology_p21 import source_path
from pipeline_p21 import emit, propose
from stable_p21 import ROOT, digest

QUEUE = ROOT / "experiments/p189_context_gate/inceleme-1549.json"


def focus():
    archive = read(QUEUE)
    rows = [r for r in archive["rows"] if r["path"][1:] == ["PROPN", [], "PROPN"]
            and r["P185_reason"] == "P180_BPE"]
    targets = {(r["id"], r["unit"]): r for r in rows}
    if len(targets) != len(rows) or len(targets) != 241:
        raise ValueError("241 farklı P185 konumu bulunamadı")
    return targets


def train(plan):
    external = set(plan["context_by_id"].values())
    outside = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    name_docs, frame_docs, frame_roots = defaultdict(set), defaultdict(set), defaultdict(set)
    blocked_forms, blocked_frames = set(), set()
    stats = Counter()
    for row in records(TRAIN):
        doc = row["document"]
        if doc in outside:
            raise ValueError("TRAIN belgesi CALIB veya DEV içinde")
        ctx, _, aligned = source_view(row["tokens"])
        if signature(ctx) in external:
            stats["overlapping_sentences_excluded"] += 1
            continue
        for j, t in aligned.items():
            token = row["tokens"][t]
            raw = token["raw"]
            if not raw.isalpha():
                continue
            u = ctx.units[j]
            words = ctx.words(u)
            root = model.form(raw)
            original = token["quality_status"] == "ORIGINAL" and token["gold"] == token["original_gold"]
            path = source_path(token["gold"]) if original and token["gold"] else None
            good = bool(path and path["root"] == root and path["root_pos"] == path["final_pos"] == "PROPN"
                        and not path["events"])
            if not good:
                blocked_forms.add(root)
            if not model.interior(words, u.index):
                continue
            stats["interior_words"] += 1
            if good:
                name_docs[raw].add(doc)
            for slot in model.frames(words, u.index):
                if good:
                    frame_docs[slot].add(doc)
                    frame_roots[slot].add(root)
                else:
                    blocked_frames.add(slot)
    names = {raw: dict(root=model.form(raw), documents=sorted(docs)) for raw, docs in name_docs.items()
             if len(docs) >= 2 and model.form(raw) not in blocked_forms}
    frames = {slot: dict(documents=sorted(docs), roots=sorted(frame_roots[slot])) for slot, docs in frame_docs.items()
              if slot not in blocked_frames and len(docs) >= 3 and len(frame_roots[slot]) >= 2}
    stats.update(names=len(names), frames=len(frames))
    return dict(names=names, frames=frames), stats


def qualifying_channels(witnesses):
    enabled = []
    for code in model.CHANNELS:
        rows = [r for r in witnesses if r["channel"] == code]
        if ({r["role"] for r in rows} == {"fit", "threshold"} and len({r["root"] for r in rows}) >= 2
                and all(r["outcome"] == "correct" for r in rows)):
            enabled.append(code)
    return enabled


def calibrate(parent, evidence, plan):
    roles = {doc: role for role in ("fit", "threshold") for doc in plan[role + "_documents"]}
    rows = []
    for r in records(P21 / "calib-aligned-units.jsonl.gz"):
        role = roles[r["document"]]
        if sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB metni uyuşmuyor")
        if not r["boundary"]["allowed"] or not r["raw"].istitle():
            continue
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        words = ctx.words(u)
        if words[u.index] != r["raw"]:
            raise ValueError("CALIB hedefi uyuşmuyor")
        if not evidence.lookup(words, u.index):
            continue
        native = parent.analyzer.candidates(r["raw"])
        d = parent.ranker.choose(words, u.index, native["paths"], parent.codec)
        decision = evidence.attach(words, u.index, d)
        old = parent.gate.decide(r["raw"], d, native["search_complete"], bool(d and encodable(d["path"], parent.codec)))
        hit = model.channel(old, decision)
        if hit:
            outcome = (label(decision["path"]["key"] == r["gold_key"], r["source_label_resolved"])
                       if r["source_alignment"] == "EXACT_WORD" else "unaligned")
            rows.append(dict(id=r["id"], unit=r["unit"], word=r["raw"], document=r["document"], role=role,
                             root=d["path"]["root"], channel=hit, outcome=outcome, witness=decision[model.MARK]))
    return qualifying_channels(rows), rows


def audit_dev(parent, child, plan, out, tick):
    targets = focus()
    forms = {v["word"] for v in targets.values()}
    folded = {model.form(raw) for raw in forms}
    protected = {(r["id"], r["unit"]): r for r in read(P185_RUN / "decisions.json")["dev"]}
    checked = set()
    source = {arm: Counter() for arm in ("P185", "P190")}
    openings, contrasts, audited = [], [], []
    for n, (sid, rows, ctx) in enumerate(dev_sentences(plan), 1):
        proposals = propose(ctx, child.ranker, child.analyzer, child.codec)
        _, before = emit(ctx, proposals, parent.gate, parent.codec)
        _, after = emit(ctx, proposals, child.gate, child.codec)
        aligned = {r["unit"]: r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j, (a, b) in enumerate(zip(before, after, strict=True)):
            at = sid, j
            opened = a["route"] == "BPE" and b["route"] == "MORPH"
            d = b["proposal"]
            witness = d.get(model.MARK) if d else None
            raw = a["raw"]
            r = aligned.get(j)
            if at in protected:
                old = protected[at]
                if any(s["input_ids"] != old["P185_ids"] or s["reason"] != old["P185_reason"] for s in (a, b)):
                    raise ValueError("P185 korunan karar değişti")
                checked.add(at)
            if opened:
                hit = model.channel(a["admission"], d)
                if (not hit or b["reason"] != "P190_" + hit or len(b["input_ids"]) != 1
                        or b["input_ids"] != encode_path(d["path"], child.codec, raw)):
                    raise ValueError("Kapsam dışı kabul veya fiziksel kök ID uyuşmazlığı")
                openings.append(dict(id=sid, unit=j, word=raw, text=ctx.text, key=d["path"]["key"],
                                     reference=r["gold_key"] if r else None, witness=witness, ids=b["input_ids"],
                                     outcome=source_state(r, after)[0] if r else "unaligned", target=at in targets))
            elif a["input_ids"] != b["input_ids"] or a["admission"] != b["admission"]:
                raise ValueError("Önceki karar veya ID dizisi değişti")
            if at in targets:
                t = targets[at]
                if (not r or r["token"] != t["token"] or r["document"] != t["document"] or t["word"] != raw
                        or t["text"] != ctx.text or not d or not r["source_label_resolved"]
                        or r["gold_key"] != d["path"]["key"] or a["reason"] != t["P185_reason"] or a["route"] != "BPE"):
                    raise ValueError(f"P185 ret kuyruğu uyuşmuyor {at}")
                audited.append(dict(id=sid, unit=j, word=raw, witness=witness, opened=opened))
            if r and model.form(raw) in folded and r["source_label_resolved"]:
                root, pos, events, end = parse(r["gold_key"])
                if pos == end == "NOUN" and not events:
                    contrasts.append(dict(id=sid, unit=j, word=raw, root=root, text=ctx.text, exact=raw in forms,
                                          before=a["route"], after=b["route"], opened=opened))
        for arm, spans in (("P185", before), ("P190", after)):
            for r in rows:
                state, partial = source_state(r, spans)
                source[arm].update({state: 1, "words": 1, "partial_morph": int(partial)})
        if n % 250 == 0:
            tick(f"DEV cümlesi {n}")
    if (source["P185"] != Counter(read(P185_RUN / "result.json")["source"]["P185"]) or checked != set(protected)
            or len(audited) != len(targets) or len({(r["id"], r["unit"]) for r in audited}) != len(targets)):
        raise ValueError("DEV paydası, eski kazanımlar veya 241 konum uyuşmuyor")
    outcomes = Counter(r["outcome"] for r in openings)
    gain = sum(r["opened"] for r in audited)
    if gain != outcomes["correct"] or any(r["target"] != (r["outcome"] == "correct") for r in openings):
        raise ValueError("Yeni doğru kabuller ile arşivdeki 241 hedefin kesişimi uyuşmuyor")
    a, b = source.values()
    passed = (gain > 0 and any(r["exact"] for r in contrasts) and b["correct"] > a["correct"] and b["bpe"] < a["bpe"]
              and all(b[k] == a[k] for k in ("unknown", "wrong", "split", "partial_morph"))
              and sum(outcomes.values()) == outcomes["correct"] and not any(r["opened"] for r in contrasts))
    atomic_json(out / "decisions.json", dict(openings=openings, targets=audited, common_nouns=contrasts))
    return dict(source=source, outcomes=outcomes, gained=gain, protected=len(checked), common_nouns=len(contrasts),
                exact_common=sum(r["exact"] for r in contrasts), false_common=sum(r["opened"] for r in contrasts),
                targets_with_witness=sum(bool(r["witness"]) for r in audited), pilot_criterion_met=passed)


def execute(out, tick):
    plan = plan_and_verify()
    parent = model.p185.tokenizer()
    prior = read(P185_RUN / "result.json")
    identity = model.identity(parent)
    if (identity["a1"], identity["a3"], identity["p185"]) != (prior["a1"], prior["a3"], prior["gate"]):
        raise ValueError("P185 kimlikleri değişti")
    tick("Özgün TRAIN belgelerinde yalın adlar ve cins isim karşı örnekleri")
    table, stats = train(plan)
    atomic_json(out / "train.json", table)
    tick("Ayrı CALIB belgelerinde iki kabul koşulu")
    enabled, rows = calibrate(parent, model.Evidence(table), plan)
    atomic_json(out / "calib.json", rows)
    atomic_json(out / "gate.json", dict(identity=identity, train_sha=digest(out / "train.json"), enabled=enabled))
    frozen = digest(out / "gate.json")
    child = model.overlay(parent, out)
    tick("P185 ve P190 ile bütün DEV, 241 hedef ve adaş cins isimler")
    result = audit_dev(parent, child, plan, out, tick)
    if digest(out / "gate.json") != frozen:
        raise ValueError("DEV sırasında A2 değişti")
    calibration = {ch: {role: Counter(r["outcome"] for r in rows if r["channel"] == ch and r["role"] == role)
                        for role in ("fit", "threshold")} for ch in model.CHANNELS}
    return dict(result, train=stats, calibration=calibration, enabled=enabled, gate_sha256=frozen)
