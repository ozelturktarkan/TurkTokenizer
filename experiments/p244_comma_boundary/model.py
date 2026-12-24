"""Comma boundaries in P243's first pass and final emission, with original offsets."""
from dataclasses import replace

from boundary_p21 import boundaries
from candidates_p21 import encodable
from experiments.p242_dative_aorist import model as p242
from pipeline_p21 import emit, propose


def comma_offsets(ctx):
    text = ctx.text
    return [comma.start for left, comma, right in zip(ctx.units, ctx.units[1:], ctx.units[2:])
            if comma.kind == "PUNCTUATION" and text[comma.start:comma.end] == ","
            and left.kind == right.kind == "WORD" and left.group == comma.group == right.group
            and left.end == comma.start and right.start == comma.end
            and text[left.end-1].isalpha() and text[right.start].isalpha()]


def comma_boundaries(ctx, offsets):
    # Only the existing whitespace-cluster finder sees this equal-length mask.
    # The scorer, both gates, codec and span offsets always receive ctx itself.
    chars = list(ctx.text)
    for pos in offsets:
        chars[pos] = " "
    return boundaries(replace(ctx, text="".join(chars)))


def proposals(rt, ctx, offsets):
    if not offsets:
        return rt.prepare(ctx)[1]
    rows = propose(ctx, rt.parent.ranker, rt.analyzer, rt.codec)
    revised = comma_boundaries(ctx, offsets)
    for i, item in rows.items():
        item["boundary"] = revised[i]

    # P242 observes neighbours emitted by the frozen first-pass gate. New
    # boundaries must already be in effect when it checks either neighbour.
    pairs = list(p242.p241.surface_pairs(ctx))
    if not pairs:
        return rows
    _, first = emit(ctx, rows, rt.parent.original_gate, rt.codec)
    for i, j in pairs:
        item = rows[i]
        d = item["decision"]
        proof = p242.p241.witness(first[i], first[j])
        if proof:
            item["decision"] = p242.with_gate_evidence(d, proof)
        attachment = p242.link(ctx, i, j, first)
        if (not attachment or not item["search_complete"] or not item["boundary"]["allowed"]
                or not d or d["path"]["key"] != p242.INCOME):
            continue
        raw = first[i]["raw"]
        paths = rt.analyzer.candidates(raw)["paths"]
        if not any(p["key"] == p242.FINITE and encodable(p, rt.codec) for p in paths):
            continue
        u = ctx.units[i]
        words = tuple(ctx.words(u))
        token = rt.scorer.active.set((words, u.index))
        try:
            winner = rt.ranker.choose(words, u.index, paths, rt.codec)
        finally:
            rt.scorer.active.reset(token)
        if winner["path"]["key"] != p242.FINITE or not encodable(winner["path"], rt.codec):
            raise ValueError("Donmuş P242 A3 sırası fiziksel fiil yolunu vermedi")
        right = dict(left_key=p242.FINITE, right_score=first[j]["admission"]["risk_score"], **attachment)
        item.update(decision=p242.with_gate_evidence(winner, right, attachment), encodable=True)
    return rows
