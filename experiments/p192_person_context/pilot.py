"""Compare live P185 and P192 at identical offsets, candidate contracts and emitted IDs."""
from collections import Counter

from candidates_p21 import encodable, encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p191_person_pair.pilot import targets
from experiments.p192_person_context import calibration, model
from pipeline_p21 import emit, propose
from stable_p21 import digest

ARCHIVE = model.pair.BASE/"runs/20261205T042307725221Z"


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
        for name, tokenizer in (("P185",parent), ("P192",child)):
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
    source = {name:Counter() for name in ("P185","P192")}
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
                                outcome=outcome, P185=old, P192=new))
        for r in rows:
            a, pa = source_state(r,before)
            b, pb = source_state(r,after)
            for name, outcome, partial in (("P185",a,pa),("P192",b,pb)):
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


def review_cases():
    rows = read(model.BASE/"review.json")
    if (Counter(r["kind"] for r in rows) != {"confirmed":4,"disputed":3,"abstain":7}
            or len({r["document"] for r in rows}) != 14):
        raise ValueError("14 ayrı TRAIN belgesi bekleniyor")
    for r in rows:
        if r["text"][r["start"]:r["end"]] != r["word"]:
            raise ValueError("TRAIN karakter konumu değişti "+r["id"])
    return rows


def review(rows, parent, child):
    result = []
    for r in rows:
        raw, text = r["word"], r["text"]
        native = parent.analyzer.candidates(raw)
        proper_ids = {tuple(model.root_ids(p,parent.codec,raw)) for p in native["paths"]
                      if native["search_complete"] and p["key"] == model.bare(raw,"PROPN")} - {()}
        arms = {}
        selected, accepted = {}, {}
        for name, tok in (("P185",parent),("P192",child)):
            sentence = tok.analyze_sentence(text)
            span, = [s for s in sentence["spans"] if (s["start"],s["end"]) == (r["start"],r["end"])]
            arm = state(span,tok.codec)
            arms[name] = arm
            selected[name] = arm["key"] == model.bare(raw,"PROPN") and tuple(arm["selected_ids"]) in proper_ids
            accepted[name] = selected[name] and arm["route"] == "MORPH" and arm["selected_ids"] == arm["ids"]
        result.append(dict(**r, **arms, proper_a3=selected, proper_accept=accepted,
                           a3_delta=int(selected["P192"])-int(selected["P185"]),
                           accept_delta=int(accepted["P192"])-int(accepted["P185"]),
                           preserved=arms["P185"] == arms["P192"]))
    return result


def old_sites(parent,child):
    result = []
    for split,file in (("CALIB","calib.json"),("DEV","dev-changes.json")):
        for r in read(ARCHIVE/file):
            arms = {}
            for name,tok in (("P185",parent),("P192",child)):
                span = tok.analyze_sentence(r["text"])["spans"][r["unit"]]
                if span["raw"] != r["word"]:
                    raise ValueError("P191 karşılaştırma konumu uyuşmuyor "+r["id"])
                arms[name] = state(span,tok.codec)
            result.append(dict(split=split,id=r["id"],unit=r["unit"],text=r["text"],word=r["word"],
                               reference=r["reference"], **arms, preserved=arms["P185"]==arms["P192"]))
    return result


def execute(out, tick):
    cases, reviews, plan = targets(), review_cases(), plan_and_verify()
    parent = model.p185.tokenizer()
    saved = read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id) != (saved["a1"],saved["a3"],saved["gate"]):
        raise ValueError("P185 A1/A3/A2 kimliği uyuşmuyor")
    scorer = model.Scorer(parent)
    tick("IMST TRAIN belge ayrımı ve yeni A2 kalibrasyonu")
    cfg, evidence = calibration.calibrate(parent, scorer, plan, cases+reviews)
    atomic_json(out/"calib.json", evidence)
    cfg.update(identity=model.identity(parent,scorer), evidence=digest(out/"calib.json"))
    atomic_json(out/"gate.json", cfg)
    frozen = digest(out/"gate.json")
    child = model.bind(parent, scorer, out/"gate.json")
    tick("19 odak, 14 TRAIN bağlamı ve P191 karşı örnekleri")
    detail = focus(cases,parent,child)
    bench = review(reviews,parent,child)
    old = old_sites(parent,child)
    atomic_json(out/"focus.json", detail)
    atomic_json(out/"review-results.json", bench)
    atomic_json(out/"p191-sites.json", old)
    tick("Sabit A2 ile özgün CALIB etiketleri")
    official = calibration.native_audit(parent,child)
    atomic_json(out/"native-calib.json", official)
    tick("Tüm DEV ve P185 kararları")
    reg,changes = regression(parent,child,plan,tick)
    atomic_json(out/"dev-changes.json", changes)
    if frozen != digest(out/"gate.json"):
        raise ValueError("Ölçüm sırasında kapı değişti")
    protected = [r for r in detail if r["pos"]=="NOUN"]
    proper = [r for r in detail if r["pos"]=="PROPN"]
    verified = [r for r in bench if r["kind"]=="confirmed"]
    counters = [r for r in bench if r["kind"]=="abstain"]
    prior = [r for r in old if (r["word"]=="Hedef" and "Hedef Sevr" in r["text"])
             or (r["word"]=="Vergi" and "Vergi Mahkemesi" in r["text"])]
    if len(prior) != 2 or len(protected) != 10:
        raise ValueError("Kontrol paydaları uyuşmuyor")
    gain = sum(r["correct_accept"] for r in proper)+sum(r["accept_delta"] for r in verified)
    selected = sum(r["a3_correct"] for r in proper)+sum(r["proper_a3"]["P192"] for r in verified)
    published = sum(r["correct_accept"] for r in proper)+sum(r["proper_accept"]["P192"] for r in verified)
    kept = sum(r["preserved"] and r["correct_accept"] for r in protected)
    unsafe = sum(r["accepted"] and r["outcome"] != "correct" for r in official)
    all_counters = all(r["preserved"] for r in counters+prior)
    ok = (gain>0 and kept==10 and all_counters and reg["kept"]==4 and not any(reg["losses"].values())
          and unsafe==0 and all(r["accept_delta"]>=0 for r in verified))
    return dict(a1=child.a1_contract_id,a3=scorer.model_id,a2=child.gate.model_id,calibration=cfg,
                focus=detail,review=bench,kept=kept,net_confirmed=gain,selected_confirmed=selected,
                published_confirmed=published,abstain_kept=sum(r["preserved"] for r in counters),
                archive_kept=sum(r["preserved"] for r in prior),native_calib_changed=len(official),
                native_calib_unsafe=unsafe,regression=reg,dev_changes=len(changes),pilot_criterion_met=ok)
