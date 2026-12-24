"""The dispatcher sees only raw text. P250 labels are joined after emission."""
from context_p21 import MORPH_KINDS, prepare_text
from experiments.p198_input_lm.data import read
from experiments.p250_regression.compare import classify, load_models, replay, same_output, snapshot
from pipeline_p21 import emit
from .material import P250
from .model import ScopedTokenizer, may_route, vocal


def load_router():
    base, special, ids = load_models()
    if ids != read(P250 / "result.json")["models"]:
        raise ValueError("P250 ve P251 donmuş bileşenleri farklı")
    return ScopedTokenizer(base, special)


def check_archive(word, arm, spans):
    observed = classify(word, spans)
    saved = word[arm]
    if any(observed[k] != v for k, v in saved.items() if k != "score"):
        raise ValueError("P250 arşivinden farklı canlı karar " + arm + " " + word["id"])


def compare(rt, item):
    text = item["text"]
    ctx = prepare_text(text)
    # Outside the necessary surface condition P251 runs P185 unchanged.
    # Every historical check, including the four P185 cases, is replayed live.
    if item["dev"] and not item["checks"] and not may_route(ctx):
        return dict(text=text, cached=True, checks=[], routed=[], blocked=[], changes=[],
                    dev=[dict(w, P251=w["P185"], owner="P185") for w in item["dev"]])

    base, rows, owners, blocked = rt.prepare(ctx)
    old_ids, before = emit(ctx, base, rt.default.gate, rt.codec)
    ids, after = rt.emit_selected(ctx, base, rows, owners)
    if rows is not None:
        special_ids, specialist = emit(ctx, rows, rt.specialist.gate, rt.codec)
        if rt.decode(special_ids) != text:
            raise ValueError("Özel kol geri çözme hatası")
    else:
        specialist = None
    if rt.decode(ids) != text or rt.decode(old_ids) != text:
        raise ValueError("P251 metni birebir geri çözülemedi")
    changes, routed, heads, accepted = [], [], [], []
    for i, (u, a, b) in enumerate(zip(ctx.units, before, after, strict=True)):
        chosen = specialist[i] if i in owners else a
        if ((b["start"], b["end"], b["raw"]) != (u.start, u.end, text[u.start:u.end])
                or not same_output(chosen, b) or chosen["proposal"] != b["proposal"]
                or chosen["admission"] != b["admission"] or chosen["boundary"] != b["boundary"]):
            raise ValueError("P251 karar sahibi veya konum uyuşmuyor")
        if i in owners:
            if u.kind not in MORPH_KINDS:
                raise ValueError("Korunan aralığa müdahale")
            routed.append(dict(start=u.start, raw=b["raw"], reasons=owners[i],
                               before=snapshot(a), after=snapshot(b), reason=b["reason"]))
            if vocal.MARK in (b["proposal"] or {}):
                heads.append(u.start)
                if b["route"] == "MORPH":
                    accepted.append(u.start)
        if not same_output(a, b):
            if i not in owners:
                raise ValueError("Özel bağ dışında fiziksel değişiklik")
            changes.append(u.start)

    dev = []
    for word in item["dev"]:
        check_archive(word, "P185", before)
        if specialist is not None:
            check_archive(word, "P249", specialist)
        touched = any(i in owners for i in word["overlapping_units"])
        dev.append(dict(word, P251=classify(word, after), owner="P249" if touched else "P185"))

    checks, by_start = [], {s["start"]:i for i,s in enumerate(after)}
    for saved in item["checks"]:
        # Drop all prior observations, retaining only the archived expectations.
        fields = ("family", "sid", "group", "slots", "sentence_ids", "head_start", "source_pos",
                  "source_head", "expected_change", "expected_geri", "label", "doc", "pair")
        expected = {k:saved[k] for k in fields if k in saved}
        check = replay(expected, after, by_start, ids, heads, accepted)
        check["p250_match"] = saved["matched"]
        check["p250_observed"] = saved["observed"]
        if saved["family"] == "P246":
            check["prior_unexpected"] = saved["unexpected_change"]
        if saved["family"] == "draft" and saved["group"] == "negative":
            check["vokal_outputs"] = [
                dict(before=snapshot(a), after=snapshot(b), special=i in owners,
                     blocked_verb=blocked.get(i))
                for i, (a, b) in enumerate(zip(before, after, strict=True)) if b["raw"] == "vokal"
            ]
        checks.append(check)
    return dict(text=text, cached=False, dev=dev, checks=checks, changes=changes, routed=routed,
                blocked=[dict(start=ctx.units[i].start, verb_key=k) for i,k in blocked.items()])
