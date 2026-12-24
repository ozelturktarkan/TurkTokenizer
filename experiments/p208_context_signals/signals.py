"""All decisions use masked text and the same pre-existing candidate inventory for a spelling."""
from functools import lru_cache
import json
import re

from .lexicon import HONORIFICS, MONTHS, NON_PERSON, TITLES, lower, unmark

TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d+|[^\s]", re.UNICODE)
LINKS = {"ve", "veya", "yahut"}
PARTICLES = {"el", "de", "van", "von"}


@lru_cache(maxsize=8192)
def root(key):
    lemma, pos, _, _ = json.loads(key)
    return lemma, pos


def view(text, start, end, word):
    if unmark(text[start:end]) != word:
        raise ValueError("Hedef aralığı " + word)
    def tokens(s):
        return tuple("□" if unmark(t) == word else t for t in TOKEN.findall(s))
    return tokens(text[:start]), tokens(text[end:])


def vote(keys=(), evidence=(), reason="kanıt yok"):
    keys = sorted(set(keys))
    tags = {root(k)[1] for k in keys}
    stance = next(iter(tags)) if len(tags) == 1 else ("conflict" if tags else "abstain")
    return dict(stance=stance, keys=keys, evidence=list(evidence), reason=reason)


def merged(a, b):
    active = [v for v in (a, b) if v["stance"] != "abstain"]
    if len(active) < 2:
        return active[0] if active else vote()
    evidence = a["evidence"] + b["evidence"]
    common = set(a["keys"]) & set(b["keys"])
    if a["stance"] != b["stance"] or "conflict" in (a["stance"], b["stance"]) or not common:
        return dict(stance="conflict", keys=[], evidence=evidence, reason="işaretler uzlaşmadı")
    return vote(common, evidence, "iki işaret aynı yolları destekliyor")


def bare_title(s):
    return s.isalpha() and s.istitle()


def name_anchor(left, lex):
    if not left:
        return None
    width = 2 if len(left) > 1 and lower(left[-1]) in PARTICLES else 1
    first = left[-width]
    if not bare_title(first) or lower(first) in NON_PERSON:
        return None
    titled = len(left) > width and lower(left[-width-1]) in TITLES
    if lower(first) in lex.given or titled:
        return first, width, "unvan" if titled else "ad sözlüğü"
    return None


def person(left, right, keys, lex):
    anchor = name_anchor(left, lex)
    compatible = [k for k in keys if root(k)[1] == "PROPN"]
    clues = []
    if anchor:
        first, width, mechanism = anchor
        attested = [k for k in compatible if root(k)[0] in lex.pairs.get(lower(first), ())]
        clues.append(vote(attested or compatible, [dict(anchor=" ".join(left[-width:]), basis=mechanism)],
                          "TRAIN ad çifti" if attested else "bitişik kişi adı"))
    if right:
        next_stem = right[0].replace("’", "'").split("'")[0]
        if bare_title(next_stem):
            attested = [k for k in compatible if lower(next_stem) in lex.pairs.get(root(k)[0], ())]
            if attested:
                clues.append(vote(attested, [dict(anchor=right[0], basis="sağda belgeli soyad")], "TRAIN ad çifti"))
        if lower(next_stem) in HONORIFICS:
            clues.append(vote(compatible, [dict(anchor=right[0], basis="sağda hitap")], "bitişik hitap"))
    if not clues:
        return vote()
    result = clues[0]
    for clue in clues[1:]:
        result = merged(result, clue)
    return result


class Peers:
    def __init__(self, lex, analyses):
        self.lex, self.analyses = lex, analyses

    @lru_cache(maxsize=4096)
    def single(self, raw):
        stem = raw.replace("’", "'").split("'")[0]
        if not stem.isalpha():
            return set()
        types = self.lex.peer_types(lower(stem))
        if not types:
            for lemma, pos in self.analyses(raw):
                if pos in {"NOUN", "PROPN"}:
                    types.update(self.lex.peer_types(lemma))
        if bare_title(stem) and lower(stem) in self.lex.given:
            types.add("person")
        return types

    def read(self, near, backwards):
        # 'near' starts at the end closest to the connector on either side.
        if not near:
            return None
        limit = max(2, self.lex.max_territory_words)
        for length in range(min(limit, len(near)), 0, -1):
            part = near[:length][::-1] if backwards else near[:length]
            plain = [x.replace("’", "'").split("'")[0] for x in part]
            if not all(x.isalpha() for x in plain):
                continue
            phrase = " ".join(plain)
            if length > 1 and lower(phrase) in self.lex.territories:
                return length, {"territory"}, " ".join(part)
            if (length == 2 and bare_title(part[0]) and lower(part[0]) in self.lex.given
                    and bare_title(plain[1]) and lower(plain[1]) not in NON_PERSON):
                return length, {"person"}, " ".join(part)
            if length == 1:
                kinds = self.single(part[0])
                if kinds:
                    return 1, kinds, part[0]
        return None


def separator(near, backwards):
    if not near:
        return 0, False
    if lower(near[0]) in LINKS:
        return 1, True
    if tuple(lower(x) for x in near[:2]) == (("da", "ya") if backwards else ("ya", "da")):
        return 2, True
    return (1, False) if near[0] == "," else (0, False)


def list_members(near, backwards, peers):
    members = []
    while near:
        length, conjunction = separator(near, backwards)
        if not length:
            break
        peer = peers.read(near[length:], backwards)
        if not peer:
            if conjunction:
                members.append(dict(peer=" ".join(near[length:length+1]), kinds=[], conjunction=True))
            break
        width, kinds, text = peer
        members.append(dict(peer=text, kinds=sorted(kinds), conjunction=conjunction))
        near = near[length+width:]
    return members


def coordination(left, right, keys, lex, peers):
    anchor = name_anchor(left, lex)
    # A name prefix belongs to the target member when there is a connector
    # directly before it. Do not skip an intervening modifier to find a list.
    before = left[:-anchor[1]] if anchor and separator(left[:-anchor[1]][::-1], True)[0] else left
    members = list_members(before[::-1], True, peers) + list_members(right, False, peers)
    if not members or (len(members) < 2 and not members[0]["conjunction"]):
        return vote()
    if any(not m["kinds"] for m in members):
        return vote(evidence=members, reason="bağlaçla bağlı öğe sözlükte tanınmadı")
    common_types = set.intersection(*(set(m["kinds"]) for m in members))
    if not common_types:
        return dict(stance="conflict", keys=[], evidence=members, reason="bağlı öğelerin anlam sınıfları çelişiyor")
    if len(common_types) != 1:
        return vote(evidence=members, reason="komşu öğelerde tek bir ortak anlam sınıfı yok")
    kind, = common_types
    compatible = []
    for key in keys:
        lemma, pos = root(key)
        if kind == "person":
            match = pos == "PROPN" and (anchor is not None or lemma in lex.given)
        elif kind == "month":
            match = lemma in MONTHS and pos in {"NOUN", "PROPN"}
        else:
            expected = "PROPN" if kind == "territory" else "NOUN"
            match = pos == expected and kind in lex.peer_types(lemma)
        if match:
            compatible.append(key)
    return vote(compatible, members, "paralel öğe: " + kind)


def decide(left, right, keys, lex, peers):
    a = person(left, right, keys, lex)
    b = coordination(left, right, keys, lex, peers)
    proper = [k for k in keys if root(k)[1] == "PROPN"]
    capital = bool(left and bare_title(left[-1]))
    linked = separator(left[::-1], True)[0] or separator(right, False)[0]
    return dict(person=a, coordination=b, combined=merged(a,b),
                capital=vote(proper if capital else (), reason="yalnız soldaki büyük harf"),
                connector=vote(proper if linked else (), reason="yalnız komşu bağlaç veya virgül"))
