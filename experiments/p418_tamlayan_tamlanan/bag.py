"""Kök listesi ve etiket almayan P418 ilişki taslağı."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from experiments.p417_baglam_isaretleri_archive.gozlem import _parse

LEFT = ("tamlanan_bulundu", "ilgi_bagi_hedeften_basliyor")
RIGHT = ("tamlayan_cozuldu", "hedef_tamlanan")
THIRD = frozenset({"POSS_3_SING", "POSS_3_PLUR"})
PERSON = {"ben": "POSS_1_SING", "sen": "POSS_2_SING", "biz": "POSS_1_PLUR",
          "siz": "POSS_2_PLUR", "o": "POSS_3_SING"}
NOM = {"NOUN", "PROPN", "PRON"}
CONJ = {"ve", "veya", "yahut", "ile", "ya", "hem", "ancak", "ama", "fakat", "lakin"}


def lower(word):
    return word.translate(str.maketrans("Iİ", "ıi")).lower()


@dataclass(frozen=True)
class Word:
    position: str
    raw: str
    keys: tuple[str, ...]
    complete: bool


@dataclass(frozen=True)
class Reading:
    key: str
    final: str
    owners: frozenset
    possessive: str | None
    modifier: str | None
    embedded: bool


def reading(key):
    lemma, root, seq, final = _parse(key)
    # Yalnız son ad katmanına ulaşan çekim. Türetimden önceki iyeliği taşıma.
    i = len(seq)
    while i and (seq[i - 1] == "NUMBER_PL" or seq[i - 1].startswith(("POSS_", "CASE_"))):
        i -= 1
    tail = seq[i:]
    embedded = any(e.startswith(("PART_", "VN_", "CONV_")) or e == "INF_MAK" for e in seq)
    owners = frozenset()
    if final in NOM and tail[-1:] == ("CASE_GEN",):
        if root == "PRON" and lower(lemma) in PERSON:
            owners = frozenset({PERSON[lower(lemma)]})
        else:
            owners = THIRD
    poss = [e for e in tail if e.startswith("POSS_")]
    head = None
    if len(poss) == 1 and (final in NOM or final == "ADJ" and embedded):
        after = tail[tail.index(poss[0]) + 1:]
        if not after or len(after) == 1 and after[0].startswith("CASE_"):
            head = poss[0]
    modifier = None
    if not tail and final in {"ADJ", "NUM", "DET"} and not embedded:
        modifier = "simple"
    elif not tail and final in {"NOUN", "PROPN", "ADV"}:
        modifier = "compound"
    elif final == "ADJ" and embedded:
        modifier = "clause"
    return Reading(key, final, owners, head, modifier, embedded)


def _reason(word, paths, excluded):
    if word.position in excluded:
        return "control"
    if not word.position or word.position.strip() != word.position:
        return "unaligned"
    if word.complete is not True:
        return "incomplete"
    if not paths:
        return "no_keys"
    if lower(word.raw) in CONJ or any(p.final == "CONJ" for p in paths):
        return "coordination"
    if all(p.final in {"VERB", "ADP", "INTJ"} for p in paths):
        return "boundary"
    return None


def _edges(segment, margin):
    """Aynı kesitte bütün uyumlu uçları koru. Mesafeye göre kazanan seçme."""
    candidates = []
    for i, (_, left) in enumerate(segment):
        if not any(p.owners for p in left):
            continue
        for j in range(i + 1, len(segment)):
            right = segment[j][1]
            pairs = [(a, b) for a in left for b in right if b.possessive in a.owners]
            if not pairs:
                continue
            scope, weak = set(margin), set()
            for w, paths in segment[i + 1:j]:
                if any(p.owners or p.possessive for p in paths):
                    scope.add("inner_role")
                if any(p.embedded for p in paths):
                    scope.add("clause")
                if not any(p.modifier for p in paths):
                    scope.add("opaque_gap")
                elif not any(p.modifier == "simple" for p in paths):
                    weak.add("compound_or_degree")
                if any(p.modifier != "simple" for p in paths):
                    weak.add("modifier_alternative")
            if any(p.embedded for p in left + right):
                scope.add("clause")
            if any(p.possessive for p in left) or any(p.owners for p in right):
                weak.add("possible_chain")
            if len({p.key for p, _ in pairs}) < len(left):
                weak.add("left_alternative")
            if len({p.key for _, p in pairs}) < len(right):
                weak.add("right_alternative")
            if len(pairs) < len(left) * len(right):
                weak.add("not_unanimous")
            candidates.append((i, j, pairs, scope, weak))

    # Başka bir olası bağ aynı ucu kullanırsa iki yönde de çekimser kal.
    # Zayıf bağlar da rakiptir. Kesişen ve iç içe aralıkları öbek çözücüsüne bırak.
    outgoing = Counter(i for i, j, *_ in candidates)
    incoming = Counter(j for i, j, *_ in candidates)
    for i, j, pairs, scope, weak in candidates:
        if outgoing[i] > 1:
            scope.add("multiple_heads")
        if incoming[j] > 1:
            scope.add("multiple_owners")
        if incoming[i] or outgoing[j]:
            scope.add("chain")
        if any(a != i and b != j and max(i, a) < min(j, b) for a, b, *_ in candidates):
            scope.add("overlap")
        a, b = segment[i][0], segment[j][0]
        state = "blocked" if scope else "hypothesis" if weak else "supported"
        yield dict(owner=a.position, head=b.position, owner_raw=a.raw, head_raw=b.raw,
                   between=[w.position for w, _ in segment[i + 1:j]],
                   state=state, scope=sorted(scope), weak=sorted(weak),
                   support_pairs=[(p.key, q.key) for p, q in pairs],
                   evidence={a.position: list(LEFT), b.position: list(RIGHT)}
                   if state == "supported" else {})


def connect(stream, excluded):
    """Akışta None kesin sınırdır. Eksik, kontrol ve eşgüdüm her iki kesiti korur."""
    rows, gaps, segment, margin = [], {}, [], set()
    seen = set()
    for word in [*stream, None]:
        if word is None:
            reason = "boundary"
        else:
            if word.position and word.position in seen:
                raise ValueError("Yinelenen konum")
            if word.position:
                seen.add(word.position)
            keys = sorted(set(word.keys)) if (word.complete is True and
                    word.position and word.position not in excluded) else []
            paths = tuple(reading(k) for k in keys)
            reason = _reason(word, paths, excluded)
            if not reason:
                segment.append((word, paths))
                continue
            if reason != "boundary":
                gaps[word.position] = reason
        border = set() if reason == "boundary" else {reason}
        if segment:
            rows.extend(_edges(segment, margin | border))
            segment = []
        margin = border
    return rows, gaps


def stream_from_plan(plan, mapping, sid, cache):
    """Kesin sınırları, korunmuş aralıkları ve kayıpsız P21 eşlemesini koru."""
    group = None
    for j, unit in enumerate(plan.units):
        raw = plan.text[unit.start:unit.end]
        if unit.kind == "LAYOUT":
            if any(c not in " \t" for c in raw):
                yield None
            continue
        if unit.kind not in {"WORD", "ABBREVIATION"} or unit.group is None:
            yield None
            group = None
            continue
        if group is not None and unit.group != group:
            yield None
        group = unit.group
        pos = f"{sid}/{mapping[j]}" if j in mapping else ""
        item = cache.get(raw, {})
        yield Word(pos, raw, tuple(item.get("candidate_keys", ())), item.get("search_complete") is True)
