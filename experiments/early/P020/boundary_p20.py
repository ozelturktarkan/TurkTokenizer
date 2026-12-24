"""Observable orthographic boundaries, independent of corpus labels and scores.

Complex adjoining pieces are retained losslessly in BPE until a group-level
analysis exists. A punctuation wrapper around a single ordinary word is safe
structurally, but still needs the normal learned semantic confidence gate.
"""
import re
from context_p20 import MORPH_KINDS

VERSION = 'P20-OBSERVABLE-WORD-GROUP-1'
# Reviewed forms observed in the frozen TRAIN alignment queue. These are
# abstentions, not abbreviation expansions or additions to the ID vocabulary.
REVIEWED_ABBREVIATIONS = frozenset({'prof', 'dr', 'hz', 'bkz', 'km', 'vb', 'vs', 'gr', 'yy'})


def boundaries(plan):
    clusters = list(re.finditer(r'\S+', plan.text)); result = {}; cursor = 0
    for match in clusters:
        lo, hi = match.span()
        while cursor < len(plan.units) and plan.units[cursor].end <= lo:
            cursor += 1
        members = []; k = cursor
        while k < len(plan.units) and plan.units[k].start < hi:
            if plan.units[k].kind in MORPH_KINDS:
                members.append(k)
            k += 1
        for j in members:
            u = plan.units[j]; raw = plan.text[u.start:u.end]
            remainder = plan.text[lo:u.start] + plan.text[u.end:hi]
            if len(members) != 1 or any(c.isalnum() or c == '_' for c in remainder):
                reason = 'P20_UNRESOLVED_ORTHOGRAPHIC_GROUP'
            elif u.kind == 'ABBREVIATION' or (plan.text[u.end:u.end+1] == '.' and
                    (raw.casefold() in REVIEWED_ABBREVIATIONS or len(raw) == 1 and raw.isalpha())):
                reason = 'P20_UNRESOLVED_ABBREVIATION'
            else:
                reason = 'P20_SINGLE_WORD_BOUNDARY'
            result[j] = {'allowed': reason == 'P20_SINGLE_WORD_BOUNDARY', 'reason': reason,
                'group_start': lo, 'group_end': hi, 'morph_members': len(members)}
    assert len(result) == sum(u.kind in MORPH_KINDS for u in plan.units)
    return result
