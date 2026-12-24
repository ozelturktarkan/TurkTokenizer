"""Single lossless context contract for learning, calibration and inference."""
from dataclasses import dataclass
import hashlib
import json
from segmentation_s02 import spans
from s06e_r4bpe import protected_spans

VERSION = 'P19-SHARED-RAW-CONTEXT-1'
MORPH_KINDS = frozenset({'WORD', 'ABBREVIATION'})


@dataclass(frozen=True)
class Unit:
    start: int
    end: int
    kind: str
    group: int | None = None
    index: int | None = None


@dataclass(frozen=True)
class Context:
    text: str
    units: tuple
    groups: tuple

    def words(self, unit):
        assert unit.group is not None and unit.index is not None
        return self.groups[unit.group]


def prepare_text(text):
    if not isinstance(text, str):
        raise TypeError('P19_EXPECTS_UNICODE_TEXT')
    text.encode('utf8')
    regions = []; cursor = 0
    for lo, hi, reason in protected_spans(text):
        if cursor < lo:
            regions.append((cursor, lo, None))
        regions.append((lo, hi, reason)); cursor = hi
    if cursor < len(text):
        regions.append((cursor, len(text), None))
    units = []; groups = []
    for lo, hi, reason in regions:
        if reason:
            units.append(Unit(lo, hi, reason)); continue
        lexical = list(spans(text[lo:hi])); group = len(groups)
        groups.append(tuple(text[lo+s.start:lo+s.end] for s in lexical)); cursor = lo
        for i, s in enumerate(lexical):
            start, end = lo+s.start, lo+s.end
            if cursor < start:
                units.append(Unit(cursor, start, 'LAYOUT'))
            units.append(Unit(start, end, s.kind, group, i)); cursor = end
        if cursor < hi:
            units.append(Unit(cursor, hi, 'LAYOUT'))
    cursor = 0
    for u in units:
        assert u.start == cursor and u.end > u.start
        cursor = u.end
    assert cursor == len(text)
    return Context(text, tuple(units), tuple(groups))


def source_view(tokens):
    """Join corpus tokens once; labels stay outside the raw context builder."""
    text = ' '.join(t['raw'] for t in tokens); plan = prepare_text(text)
    exact = {(u.start, u.end): i for i, u in enumerate(plan.units)}
    bounds = []; by_unit = {}; cursor = 0
    for i, t in enumerate(tokens):
        start, end = cursor, cursor+len(t['raw']); cursor = end+1
        assert text[start:end] == t['raw']
        j = exact.get((start, end)); bounds.append((start, end, j))
        if j is not None and plan.units[j].kind in MORPH_KINDS:
            by_unit[j] = i
    return plan, tuple(bounds), by_unit


def signature(plan):
    # Equivalent observed contexts across document groups cannot leak through
    # source punctuation tokenization differences. Protected content is kept.
    observed = [(u.kind, plan.text[u.start:u.end], u.group is None) for u in plan.units if u.kind != 'LAYOUT']
    return hashlib.sha256(json.dumps(observed, ensure_ascii=False).encode()).hexdigest()
