"""Read model outputs on original sentences. Reference fields are only used after emission."""
from context_p21 import MORPH_KINDS, prepare_text
from experiments.p185_plural_owner.model import tokenizer as baseline
from experiments.p198_input_lm.data import read
from experiments.p249_vocal_noun.model import MARK, NOUN
from pipeline_p21 import emit
from .material import P185, P249, parent

ARMS = ("P185", "P248", "P249")


def load_models():
    old = baseline()
    new = parent.load_tokenizer()
    new.bind(P249 / "gate.json")
    ids = {}
    for name, rt, run in zip(ARMS, (old, new.parent, new), (P185, parent.P248, P249), strict=True):
        saved = read(run / "result.json")
        if (rt.a1_contract_id, rt.scorer.model_id, rt.gate.model_id) != (
                saved["a1"], saved["a3"], saved["gate" if name == "P185" else "a2"]):
            raise ValueError("Donmuş bileşen farklı " + name)
        if (rt.gate.scorer_id, rt.gate.a1_contract_id) != (rt.scorer.model_id, rt.a1_contract_id):
            raise ValueError("Katman kimlikleri farklı " + name)
        ids[name] = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, a2=rt.gate.model_id)
    if len({v["a1"] for v in ids.values()}) != 1:
        raise ValueError("Ortak A1 sözleşmesi yok")
    return old, new, ids


def snapshot(s):
    d = s["proposal"]
    return dict(start=s["start"], key=d["path"]["key"] if d else None, route=s["route"], ids=s["input_ids"])


def same_output(a, b):
    return a["route"] == b["route"] and a["input_ids"] == b["input_ids"]


def classify(source, spans):
    if source["runtime_status"] == "SPLIT_SOURCE_TOKEN":
        parts = [spans[i] for i in source["overlapping_units"]]
        return dict(state="split", partial=any(s["route"] == "MORPH" for s in parts),
                    parts=[snapshot(s) for s in parts])
    s = spans[source["unit"]]
    if (s["raw"], s["start"], s["end"]) != (source["raw"], source["start"], source["end"]):
        raise ValueError("Kaynak sözcüğü farklı " + source["id"])
    result = snapshot(s)
    if s["route"] == "BPE":
        state = "bpe"
    elif not source["source_label_resolved"]:
        state = "unknown"
    elif result["key"] == source["gold_key"]:
        state = "correct"
    else:
        state = "wrong"
    if s["route"] == "MORPH" and result["key"] != s["accepted_path"]["key"]:
        raise ValueError("A2 seçilen yolu değiştirdi")
    return dict(result, state=state, reason=s["reason"], score=(s["admission"] or {}).get("risk_score"))


def replay(check, current, by_start, ids, triggers, changed):
    family = check["family"]
    if family == "draft":
        positive = check["group"] == "positive"
        offset = check["head_start"]
        output = snapshot(current[by_start[offset]]) if positive else None
        hit = (output["key"] == NOUN and output["route"] == "MORPH" and output["ids"] == [68886]
               if positive else not triggers and not changed)
        return dict(check, matched=hit, observed=output, triggers=triggers)
    got = [snapshot(current[by_start[slot["start"]]]) for slot in check["slots"]]
    physical = all(a["route"] == b["route"] and a["ids"] == b["ids"]
                   for a, b in zip(got, check["slots"], strict=True))
    sentence = "sentence_ids" not in check or check["sentence_ids"] == ids
    expected = check.get("expected_change")
    scope = family != "P249" or triggers == changed == ([] if expected is None else [expected])
    match = got == check["slots"] and sentence and scope
    details = {k:v for k,v in check.items() if k != "sentence_ids"}
    result = dict(details, observed=got, physical=physical, sentence_match=sentence, scope_match=scope, matched=match)
    if family == "P246":
        result["head"] = snapshot(current[by_start[check["head_start"]]])
        result["new_adj"] = got[0]["ids"] == [217299] and check["slots"][0]["ids"] != [217299]
        result["lost_adj"] = got[0]["ids"] != [217299] and check["slots"][0]["ids"] == [217299]
        result["unexpected_change"] = got[0] != (check["expected_geri"] or check["slots"][0])
    if family == "P249" and check["group"] == "target":
        result["noun_emitted"] = got[1]["route"] == "MORPH" and got[1]["ids"] == [68886] and got[1]["key"] == NOUN
    return result


def compare(old, rt, item):
    text = item["text"]
    ctx = prepare_text(text)
    original, proposals, _ = rt.prepare(ctx)
    outputs = {"P248": emit(ctx, original, rt.frozen_gate, rt.codec),
               "P249": emit(ctx, proposals, rt.gate, rt.codec)}
    if item["dev"]:
        base = old.analyze_sentence(text)
        outputs["P185"] = base["input_ids"], base["spans"]
    for arm, (ids, spans) in outputs.items():
        if (old if arm == "P185" else rt).decode(ids) != text:
            raise ValueError("Metin birebir geri çözülemedi " + arm)
        for unit, s in zip(ctx.units, spans, strict=True):
            if (s["start"], s["end"], s["raw"]) != (unit.start, unit.end, text[unit.start:unit.end]):
                raise ValueError("Özgün aralık değişti " + arm)
    prior, current = outputs["P248"][1], outputs["P249"][1]
    triggers, changed, differences = [], [], []
    for i, (a, b) in enumerate(zip(prior, current, strict=True)):
        if ctx.units[i].kind not in MORPH_KINDS:
            if any(not same_output(b, spans[i]) for _, spans in outputs.values()):
                raise ValueError("Noktalama, boşluk veya korunan aralık ID değişikliği")
        if MARK in (b["proposal"] or {}):
            triggers.append(b["start"])
        if not same_output(a, b):
            changed.append(b["start"])
        if not same_output(a, b) or a["proposal"] != b["proposal"] or a["admission"] != b["admission"]:
            differences.append(dict(start=b["start"], raw=b["raw"], before=snapshot(a), after=snapshot(b)))
    by_start = {s["start"]:i for i, s in enumerate(current)}
    checks = [replay(c, current, by_start, outputs["P249"][0], triggers, changed) for c in item["checks"]]
    expected = [c["expected_change"] for c in item["checks"] if c.get("expected_change") is not None]
    expected.extend(c["head_start"] for c in item["checks"] if c["family"] == "draft" and c["group"] == "positive")
    extra = sorted((set(changed) | set(triggers) | {d["start"] for d in differences}) - set(expected))
    dev = []
    for row in item["dev"]:
        states = {arm:classify(row, outputs[arm][1]) for arm in ARMS}
        if row["runtime_status"] == "EXACT_MORPH" and row["source_label_resolved"]:
            present = row["gold_key"] in proposals[row["unit"]]["candidate_keys"]
            search = proposals[row["unit"]]["search_complete"]
            evidence = "present" if present else "absent" if search else "incomplete"
        else:
            evidence = "unresolved_or_unaligned"
        dev.append(dict(row, a1=evidence, **states))
    return dict(text=text, dev=dev, checks=checks, triggers=triggers, changes=changed,
                differences=differences, outside=extra, lengths={name:len(ids) for name,(ids,_) in outputs.items()})
