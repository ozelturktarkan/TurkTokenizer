from collections import Counter
from itertools import groupby
from shutil import copyfile

from candidates_p21 import encodable
from context_p21 import MORPH_KINDS, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context, label
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate import model
from pipeline_p21 import emit, propose
from stable_p21 import ROOT, digest

MATERIAL = ROOT / "experiments/p177_document_train/material"
P185_RUN = model.p185.BASE / "runs/20261201T144819024492Z"
PREPARED_FILES = ("train-context.json", "calib.json", "gate.json")


def learn_contexts(plan, tick):
    catalog = read(MATERIAL / "candidate-ids.json")
    excluded = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    cells = {}
    conflicts = set()
    total = 0
    for doc, sid, _, _, words, i, j, affix, _ in records(MATERIAL / "train.jsonl.gz"):
        total += 1
        entry = catalog[words[i]]
        key = entry["keys"][j]
        if doc in excluded or entry["ids"][j] != affix:
            raise ValueError("TRAIN belgesi veya fiziksel ID uyuşmuyor")
        for direction, _, slot in model.neighbors(words, i):
            if slot in conflicts:
                continue
            if slot not in cells:
                cells[slot] = (key, affix, direction, {})
            previous, physical, _, docs = cells[slot]
            if (previous, physical) != (key, affix):
                del cells[slot]
                conflicts.add(slot)
            elif len(docs) < model.MIN_DOCS:
                docs.setdefault(doc, sid)
        if total % 100000 == 0:
            tick(f"TRAIN komşu kelime kanıtı {total}")
    if total != read(MATERIAL / "manifest.json")["train_count"]:
        raise ValueError("TRAIN satırları eksik")
    table = {}
    for slot, (key, affix, direction, docs) in cells.items():
        if (len(docs) >= model.MIN_DOCS and model.pair(key)
                and model.parse(key)[2][-1][0] == model.CHANNEL[direction]):
            table[slot] = dict(key=key, affix=affix, documents=docs)
    return table, dict(rows=total, conflicting_contexts=len(conflicts), replicated_contexts=len(table))


def calibrate(parent, evidence, plan):
    roles = {doc: role for role in ("fit", "threshold") for doc in plan[role + "_documents"]}
    counts = {side: {role: Counter() for role in ("fit", "threshold")} for side in model.CHANNEL.values()}
    witnesses = []
    for r in records(P21 / "calib-aligned-units.jsonl.gz"):
        role = roles[r["document"]]
        if sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlamı uyuşmuyor")
        if not r["boundary"]["allowed"] or not r["search_complete"]:
            continue
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        words = ctx.words(u)
        if not any(slot in evidence.table for _, _, slot in model.neighbors(words, u.index)):
            continue
        raw = r["raw"]
        if words[u.index] != raw:
            raise ValueError("CALIB hedef hizası uyuşmuyor")
        native = parent.analyzer.candidates(raw)
        d = parent.ranker.choose(words, u.index, native["paths"], parent.codec)
        d = evidence.attach(words, u.index, d)
        can = bool(d and encodable(d["path"], parent.codec))
        old = parent.gate.decide(raw, d, native["search_complete"], can)
        hit = model.channel(old, d)
        if hit:
            outcome = (label(d["path"]["key"] == r["gold_key"], r["source_label_resolved"])
                       if r["source_alignment"] == "EXACT_WORD" else "unaligned")
            counts[hit][role][outcome] += 1
            witnesses.append(dict(role=role, id=r["id"], unit=r["unit"], document=r["document"],
                                  word=raw, outcome=outcome, witness=d[model.MARK]))
    enabled = [side for side, folds in counts.items()
               if all(c["correct"] > 0 and sum(c.values()) == c["correct"] for c in folds.values())]
    return enabled, counts, witnesses


def source_state(r, spans):
    if r["runtime_status"] == "SPLIT_SOURCE_TOKEN":
        return "split", any(spans[j]["route"] == "MORPH" for j in r["overlapping_units"])
    if r["runtime_status"] == "EXACT_MORPH":
        span = spans[r["unit"]]
        if span["raw"] != r["raw"]:
            raise ValueError("DEV sözcük hizası uyuşmuyor")
        if span["route"] == "MORPH":
            return label(span["proposal"]["path"]["key"] == r["gold_key"], r["source_label_resolved"]), False
    return "bpe", False


def rejection_kind(r, proposal):
    if r["runtime_status"] != "EXACT_MORPH":
        return "morfoloji_disi"
    if not r["source_label_resolved"]:
        return "referans_belirsiz"
    if not proposal["boundary"]["allowed"] or not proposal["search_complete"]:
        return "sinir_veya_eksik_arama"
    if r["gold_key"] not in proposal["candidate_keys"]:
        return "referans_A1_adaylarinda_yok"
    d = proposal["decision"]
    if not d or d["path"]["key"] != r["gold_key"]:
        return "aday_var_A3_secmedi"
    return "A3_referansi_secti_A2_retti" if proposal["encodable"] else "fiziksel_yol_kodlanamadi"


def dev_context(sid, rows, plan):
    text, doc = rows[0]["text"], rows[0]["document"]
    if doc not in plan["dev_documents"] or any(r["document"] != doc or r["text"] != text for r in rows):
        raise ValueError(f"DEV belgesi veya kaynak metni uyuşmuyor: {sid}")
    ctx = context(text)
    signatures = plan["context_by_id"]
    if sid in signatures:
        if signature(ctx) != signatures[sid]:
            raise ValueError(f"DEV bağlam imzası uyuşmuyor: {sid}")
    # P25 indexes aligned morphological units, whereas the P21 source ledger
    # also includes words in sentences consisting entirely of numbers or punctuation.
    elif (any(u.kind in MORPH_KINDS for u in ctx.units)
          or any(r["runtime_status"] not in ("EXACT_NON_MORPH", "SPLIT_SOURCE_TOKEN") for r in rows)):
        raise ValueError(f"Morfolojik DEV cümlesinin bağlam imzası eksik: {sid}")
    return ctx


def dev_sentences(plan):
    seen = set()
    for sid, group in groupby(records(P21 / "dev-aligned-source.jsonl.gz"), lambda r: r["id"]):
        if sid in seen:
            raise ValueError(f"Yinelenen DEV cümlesi: {sid}")
        seen.add(sid)
        rows = list(group)
        yield sid, rows, dev_context(sid, rows, plan)


def evaluate(parent, child, plan, tick):
    review = {(r["id"], r["unit"]): r for r in read(model.p185.PARENT / "inceleme-214.json")}
    protected = {(r["id"], r["unit"]): r for r in read(P185_RUN / "decisions.json")["dev"]}
    seen_controls = set()
    counts = {"P185": Counter(), "P189": Counter()}
    review_rows, openings = [], []
    bpe = Counter()
    unaligned_open = 0
    for n, (sid, rows, ctx) in enumerate(dev_sentences(plan), 1):
        text = ctx.text
        proposals = propose(ctx, child.ranker, child.analyzer, child.codec)
        _, before = emit(ctx, proposals, parent.gate, parent.codec)
        _, after = emit(ctx, proposals, child.gate, child.codec)
        aligned = {r["unit"]: r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j, (a, b) in enumerate(zip(before, after, strict=True)):
            at = sid, j
            if at in protected:
                ctl = protected[at]
                if (a["input_ids"] != ctl["P185_ids"] or b["input_ids"] != ctl["P185_ids"]
                        or a["reason"] != ctl["P185_reason"] or b["reason"] != a["reason"]):
                    raise ValueError("Üç eski kazanım veya çoğul sahip vetosu değişti")
                seen_controls.add(at)
            d = b["proposal"]
            hit = model.channel(a["admission"], d) if a["admission"] else None
            opened = a["route"] == "BPE" and b["route"] == "MORPH"
            if opened:
                if not hit or b["reason"] != "P189_"+hit or b["input_ids"][-1] != d[model.MARK]["affix"]:
                    raise ValueError("Kapsam dışı açılış veya ek ID değişimi")
                r = aligned.get(j)
                outcome = source_state(r, after)[0] if r else "unaligned"
                unaligned_open += int(r is None)
                openings.append(dict(id=sid, unit=j, word=b["raw"], text=text, outcome=outcome,
                                     old_reason=a["reason"], ids=b["input_ids"], reference=r["gold_key"] if r else None,
                                     witness=d[model.MARK]))
            elif (a["admission"], a["input_ids"]) != (b["admission"], b["input_ids"]):
                raise ValueError("Eski kabul veya kapsam dışı karar değişti")
            if at in review:
                ref = review[at]
                if (not d or d["path"]["key"] != ref["key"] or b["raw"] != ref["word"]
                        or (a["route"] == "MORPH") != ref["accepted"]):
                    raise ValueError("214 inceleme konumu P185 ile eşleşmedi")
                review_rows.append(dict(case=ref["case"], id=sid, unit=j, cohort=ref["cohort"], opened=opened,
                                        word=b["raw"], old_reason=a["reason"], witness=d.get(model.MARK), channel=hit))
        for r in rows:
            for arm, spans in (("P185", before), ("P189", after)):
                state, partial = source_state(r, spans)
                counts[arm].update({state: 1, "words": 1, "partial_morph": int(partial)})
                if arm == "P185" and state == "bpe":
                    bpe[rejection_kind(r, proposals.get(r["unit"]))] += 1
        if n % 250 == 0:
            tick(f"DEV cümlesi {n}")
    if (counts["P185"] != Counter(read(P185_RUN / "result.json")["source"]["P185"])
            or len(review_rows) != len(review) or seen_controls != set(protected)
            or sum(bpe.values()) != counts["P185"]["bpe"]):
        raise ValueError("P185 sayımları veya kontrol paydaları yeniden üretilemedi")
    return counts, bpe, review_rows, openings, unaligned_open


def prepare_gate(parent, plan, out, tick):
    checkpoint = read(model.BASE / "preparation.json").get("prepared_gate")
    if checkpoint:
        source = model.BASE / "runs" / checkpoint["run"]
        files = checkpoint["sha256"]
        if source.resolve().parent != (model.BASE / "runs").resolve() or set(files) != set(PREPARED_FILES):
            raise ValueError("P189 ara kayıt konumu veya dosya listesi geçersiz")
        if all((source / name).is_file() and digest(source / name) == files[name] for name in PREPARED_FILES):
            for name in PREPARED_FILES:
                copyfile(source / name, out / name)
                if digest(out / name) != files[name]:
                    raise ValueError("P189 kopyalanan ara kayıt değişti: " + name)
            gate = read(out / "gate.json")
            if gate["identity"] != model.identity(parent) or gate["table"] != files["train-context.json"]:
                raise ValueError("P189 kayıtlı kapı farklı bir modele ait")
            calibration = read(out / "calib.json")["counts"]
            training = dict(rows=read(MATERIAL / "manifest.json")["train_count"],
                            replicated_contexts=len(read(out / "train-context.json")), reused_run=source.name)
            tick("Kayıtlı TRAIN sözlüğü ve CALIB kapısı doğrulandı; DEV ölçümünden devam")
            return training, gate["enabled"], calibration
        tick("Kayıtlı ara dosyalar doğrulanamadı; TRAIN ve CALIB yeniden hazırlanıyor")
    tick("TRAIN komşulukları ve çelişen tam yollar")
    table, training = learn_contexts(plan, tick)
    atomic_json(out / "train-context.json", table)
    tick("Ayrı CALIB öğrenme ve eşik belgeleri")
    enabled, calibration, witnesses = calibrate(parent, model.Evidence(parent, table), plan)
    atomic_json(out / "calib.json", dict(counts=calibration, witnesses=witnesses))
    atomic_json(out / "gate.json", dict(identity=model.identity(parent), enabled=enabled,
                                        table=digest(out / "train-context.json")))
    return training, enabled, calibration


def execute(out, tick):
    plan = plan_and_verify()
    parent = model.p185.tokenizer()
    prior = read(P185_RUN / "result.json")
    if (parent.gate.model_id, parent.scorer.model_id, parent.a1_contract_id) != (prior["gate"], prior["a3"], prior["a1"]):
        raise ValueError("P185 bileşen kimlikleri farklı")
    training, enabled, calibration = prepare_gate(parent, plan, out, tick)
    frozen = digest(out / "gate.json")
    child = model.overlay(parent, out)
    tick("Sabit kapıyla bütün DEV sözcükleri ve fiziksel ID karşılaştırması")
    counts, bpe, review, openings, unaligned = evaluate(parent, child, plan, tick)
    if frozen != digest(out / "gate.json"):
        raise ValueError("DEV sırasında kapı değişti")
    groups = Counter(r["cohort"] for r in review if r["opened"])
    old, new = counts["P185"], counts["P189"]
    passed = (new["correct"] > old["correct"] and new["bpe"] < old["bpe"] and not unaligned
              and all(new[k] == old[k] for k in ("wrong", "unknown", "split", "partial_morph"))
              and groups["suspect"] == groups["open_reading"] == 0)
    atomic_json(out / "decisions.json", dict(openings=openings, review=review))
    return dict(source=counts, p185_bpe=bpe, training=training, calibration=calibration, enabled=enabled,
                review_openings=groups, unaligned_openings=unaligned, pilot_criterion_met=passed, gate_sha256=frozen)
