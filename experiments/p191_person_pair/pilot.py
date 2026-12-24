"""Measure physical root IDs through P185 and the frozen pilot on the same sentences."""
from collections import Counter
import hashlib

from candidates_p21 import encodable, encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p191_person_pair import calibration, model
from path_ranker_p21 import lower
from pipeline_p21 import emit, propose
from stable_p21 import ROOT, digest


def targets():
    cases = read(model.BASE/"targets.json")
    by_source = {(r["tree"], r["id"]):r for r in cases}
    if len(cases) != 19 or len(by_source) != 19:
        raise ValueError("TRAIN karşılaştırma konumları eksik")
    for tree in ("BOUN", "IMST"):
        path = ROOT/"data/a1a2a3-sources-v1"/tree/("tr_"+tree.lower()+"-ud-train.conllu")
        for doc, meta, rows in blocks(path):
            r = by_source.pop((tree, meta["sent_id"]), None)
            if not r:
                continue
            t, = [t for t in rows if t[0] == r["token"]]
            text = meta["text"]
            a, b = aligned(text, rows)[r["token"]]
            if (hashlib.sha256(text.encode()).hexdigest() != r["text_sha256"]
                    or (a, text[a:b], t[1], lower(t[2]), t[3]) !=
                    (r["start"], r["word"], r["word"], lower(r["word"]), r["pos"])
                    or not {"Case=Nom","Number=Sing"} <= set(t[5].split("|")) or "[psor]" in t[5]):
                raise ValueError("TRAIN kaynak konumu veya etiket değişti " + r["id"])
            r.update(text=text, end=b, document=tree+":"+(doc or "all"))
    paired = Counter((r["word"], r["pos"]) for r in cases if r["word"] != "Karanfil")
    if (by_source or len(paired) != 18 or any(n != 1 or (word, "NOUN") not in paired
            or (word, "PROPN") not in paired for (word, pos), n in paired.items())
            or sum(r["word"] == "Karanfil" and r["pos"] == "NOUN" and r["noun"] == 15592
                   and r["text"][:r["start"]].endswith("az miktarda ") for r in cases) != 1):
        raise ValueError("Dokuz karşıt çift veya Karanfil kontrolü eksik")
    return cases


def state(span, codec):
    decision = span["proposal"]
    return dict(key=decision["path"]["key"] if decision else None,
                selected_ids=encode_path(decision["path"], codec, span["raw"]) if decision and
                    encodable(decision["path"], codec) else [], ids=span["input_ids"],
                route=span["route"], reason=span["reason"], witness=decision.get(model.MARK) if decision else None)


def focus(cases, parent, child):
    details = []
    for r in cases:
        raw, text, pos = r["word"], r["text"], r["pos"]
        ref = model.bare(raw, pos)
        expected = r["prop"] if pos == "PROPN" else r["noun"]
        native = parent.analyzer.candidates(raw)
        for side, physical in (("NOUN", r["noun"]), ("PROPN", r["prop"])):
            if not native["search_complete"] or not any(p["key"] == model.bare(raw, side) and
                    model.root_ids(p, parent.codec, raw) == [physical] for p in native["paths"]):
                raise ValueError("Hedefte kayıtlı fiziksel kök adayı eksik " + raw)
        arms = {}
        for name, tokenizer in (("P185",parent), ("P191",child)):
            result = tokenizer.analyze_sentence(text)
            span, = [s for s in result["spans"] if (s["start"],s["end"]) == (r["start"],r["end"])]
            if result["layers"]["a2"] != tokenizer.gate.model_id or span["raw"] != raw or tokenizer.decode(result["input_ids"]) != text:
                raise ValueError("Canlı cümle veya model kimliği uyuşmuyor")
            arms[name] = state(span, tokenizer.codec)
        old, new = arms.values()
        if (old["key"], old["selected_ids"], old["ids"], old["reason"]) != (
                model.bare(raw, "NOUN"), [r["noun"]], [r["noun"]], "P181_PAIRED_ACCEPT"):
            raise ValueError("P185 sonucu önceki 19 hedefle uyuşmuyor " + r["id"])
        match = new["key"] == ref and new["selected_ids"] == [expected]
        published = match and new["route"] == "MORPH" and new["ids"] == [expected]
        details.append(dict(**r, reference=ref, expected_id=expected, **arms, a3_correct=match,
                            correct_accept=published, preserved=old==new))
    return details


def regression(parent, child, plan, tick):
    source = {name:Counter() for name in ("P185","P191")}
    controls = {(r["id"],r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    seen = set()
    changes = []
    losses = Counter()
    for n, (sid, rows, ctx) in enumerate(dev_sentences(plan), 1):
        # Reuse the exact parent proposal outside the narrow update, including P185 evidence.
        orig = propose(ctx, parent.ranker, parent.analyzer, parent.codec)
        proposals = dict(orig)
        for j, p in orig.items():
            d = p["decision"]
            u = ctx.units[j]
            words = ctx.words(u)
            raw = words[u.index]
            if not d or not model.title(raw) or d["path"]["key"] != model.bare(raw,"NOUN") or not child.scorer.witness(words,u.index):
                continue
            native = parent.analyzer.candidates(raw)
            new = child.ranker.update(words, u.index, native["paths"], child.codec, d)
            if new is not d:
                proposals[j] = dict(p, decision=new, encodable=encodable(new["path"],child.codec))
        _, before = emit(ctx, orig, parent.gate, parent.codec)
        _, after = emit(ctx, proposals, child.gate, child.codec)
        refs = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j, (a,b) in enumerate(zip(before, after, strict=True)):
            at = sid,j
            if at in controls:
                c = controls[at]
                if (a["input_ids"],a["reason"]) != (c["P185_ids"],c["P185_reason"]):
                    raise ValueError("P185 kazanım veya veto makbuzu değişti")
                if (b["input_ids"],b["reason"]) == (a["input_ids"],a["reason"]):
                    seen.add(at)
            if proposals.get(j) is orig.get(j):
                if (a["input_ids"],a["admission"]) != (b["input_ids"],b["admission"]):
                    raise ValueError("Kapsam dışı kapı kararı değişti")
                continue
            old, new = state(a, parent.codec), state(b, child.codec)
            w = new["witness"]
            if (old["key"] != w["common"] or old["selected_ids"] != [w["common_id"]]
                    or new["key"] != w["proper"] or new["selected_ids"] != [w["proper_id"]]
                    or (new["route"] == "MORPH" and new["ids"] != new["selected_ids"])):
                raise ValueError("A3-A2 fiziksel yol sözleşmesi bozuldu")
            r = refs.get(j)
            outcome = source_state(r, after)[0] if r else "unaligned"
            if new["route"] == "MORPH" and outcome != "correct":
                losses["bad_publication"] += 1
            changes.append(dict(id=sid, unit=j, word=a["raw"], text=ctx.text, reference=r["gold_key"] if r else None,
                                outcome=outcome, P185=old, P191=new))
        for r in rows:
            a, pa = source_state(r,before)
            b, pb = source_state(r,after)
            for name, outcome, partial in (("P185",a,pa),("P191",b,pb)):
                source[name].update({outcome:1, "words":1, "partial_morph":int(partial)})
            if a == "correct" and b != a:
                losses["correct_lost"] += 1
            if pb and not pa:
                losses["new_partial"] += 1
        if n % 250 == 0:
            tick(f"DEV cümlesi {n}")
    if source["P185"] != Counter(read(P185_RUN/"result.json")["source"]["P185"]) or len(controls) != 4:
        raise ValueError("P185 DEV sayımları veya koruma paydası değişti")
    return dict(source=source, losses=losses, kept=len(seen), missing_controls=sorted(set(controls)-seen)), changes


def execute(out, tick):
    cases, plan = targets(), plan_and_verify()
    parent = model.p185.tokenizer()
    saved = read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id) != (saved["a1"],saved["a3"],saved["gate"]):
        raise ValueError("P185 bileşen kimliği")
    tick("TRAIN hitapları ve belge örtüşmesi")
    held, blocked = calibration.exclusions(plan, cases)
    atomic_json(out/"train.json", calibration.learn_given(plan, held))
    scorer = model.Scorer(parent, out/"train.json")
    tick("Yeni A3 için CALIB öğrenme ve eşik belgeleri")
    cfg, evidence = calibration.calibrate(parent, scorer, plan, blocked)
    atomic_json(out/"calib.json", evidence)
    cfg.update(identity=model.identity(parent,scorer), evidence=digest(out/"calib.json"))
    atomic_json(out/"gate.json", cfg)
    frozen = digest(out/"gate.json")
    child = model.bind(parent, scorer, out/"gate.json")
    tick("Dokuz TRAIN çifti ve cümle içi Karanfil")
    details = focus(cases, parent, child)
    atomic_json(out/"focus.json", details)
    tick("Sabit A3 ve A2 ile bütün DEV")
    reg, changes = regression(parent, child, plan, tick)
    atomic_json(out/"dev-changes.json", changes)
    pos = [r for r in details if r["pos"] == "PROPN"]
    neg = [r for r in details if r["pos"] == "NOUN"]
    focal, = [r for r in pos if r["word"] == "İlham"]
    if digest(out/"gate.json") != frozen:
        raise ValueError("Ölçümde A2 değişti")
    kept = sum(r["preserved"] and r["correct_accept"] for r in neg)
    return dict(a1=child.a1_contract_id, a3=scorer.model_id, a2=child.gate.model_id, calibration=cfg,
                correct_a3=sum(r["a3_correct"] for r in pos), correct_accept=sum(r["correct_accept"] for r in pos),
                proper_bpe=sum(r["P191"]["route"] == "BPE" for r in pos),
                kept=kept, ilham_a3=focal["a3_correct"], ilham_accept=focal["correct_accept"],
                focus=details, regression=reg, dev_changes=len(changes),
                pilot_criterion_met=focal["correct_accept"] and kept == 10 and reg["kept"] == 4 and not any(reg["losses"].values()))
