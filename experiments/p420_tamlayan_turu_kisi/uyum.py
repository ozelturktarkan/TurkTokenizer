"""P420. Tamlayanın türü ve sağdaki fiilimsi için salt okunur belirsizlik denetimi."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import THIRD, lower, reading

MODES = ("P419", "T", "K", "TK")
OUTER = {"CASE_DAT", "CASE_LOC", "CASE_ACC", "CASE_ABL", "CASE_INS"}
EMBEDDED = {"VN_MA", "PART_DIK", "PART_FUT"}
PERSONAL = {"POSS_1_SING", "POSS_2_SING", "POSS_1_PLUR", "POSS_2_PLUR"}
ALLOWED_SCOPE = {"multiple_heads", "inner_role", "opaque_gap", "clause"}


@dataclass(frozen=True)
class Path:
    key: str
    lemma: str
    root: str
    events: tuple
    final: str
    owners: frozenset
    poss: str | None
    embedded: bool

    def plain(self, tag):
        return self.root == self.final == tag and not self.events

    def person_head(self):
        # Yalnız doğrudan fiilimsi + (adlaşma) + iyelik + isteğe bağlı dış hâl.
        if self.final != "NOUN" or not self.poss:
            return False
        rest = self.events[:-1] if self.events[-1] in OUTER else self.events
        if not rest or rest[-1] != self.poss:
            return False
        stem = rest[:-1]
        if stem[-1:] == ("ZERO_NOUN",):
            stem = stem[:-1]
        return bool(stem) and stem[-1] in EMBEDDED


@lru_cache(maxsize=8192)
def parse(key):
    lemma, root, events, final = _parse(key)
    form = reading(key)
    return Path(key, lemma, root, events, final, form.owners, form.possessive, form.embedded)


def paths(word):
    if not word or word.complete is not True or not word.keys:
        return ()
    return tuple(parse(k) for k in sorted(set(word.keys)))


def exact_nouns(word):
    return [p.key for p in paths(word) if p.plain("NOUN") and lower(p.lemma) == lower(word.raw)]


def pos_evidence(left, before, middle, local):
    """Bir yolun tek başına varlığı ile bağlamda desteklenmesini ayır."""
    start = paths(left)
    bare = exact_nouns(left)
    post = [p.key for p in start if p.plain("ADP")]
    pron = [p.key for p in start if p.root == p.final == "PRON" and p.owners & PERSONAL]
    infinitives = [p.key for p in paths(before) if p.final == "NOUN" and p.events[-1:] == ("INF_MAK",)]
    # Aynı yüzeyin yalın ad okuması ve hemen yanındaki iyelikli baş.
    compound = [[p, a.key, b.key] for p in bare for a, b in local
                if not middle and lower(parse(p).lemma) != lower(a.lemma)
                and b.final == "NOUN" and b.poss in THIRD and b.events[-1] == b.poss]
    internal = exact_nouns(middle[-1]) if middle else []
    return dict(bare=bare, postposition=post, personal_genitive=pron,
                preceding_infinitive=infinitives, compound=compound, inner_noun=internal)


def verbal_evidence(local, far, owner_paths, far_paths):
    """Uzak uç aynı P418 çiftinde kişi uyumlu olmalı. Ayrı adayları çarpma."""
    available = {p.key for p in owner_paths}
    right = {p.key for p in far_paths}
    witnesses = []
    for g, h in sorted({tuple(pair) for pair in far}):
        if g not in available or h not in right:
            raise ValueError("Uzak çift kayıtlı adaylara uymuyor")
        a, b = parse(g), parse(h)
        if a.embedded or not b.person_head() or b.poss not in a.owners:
            continue
        for x, y in local:
            if y.poss not in THIRD or y.events[-1] not in OUTER or y.embedded:
                continue
            # Aynı ilgi anahtarının iki farklı başa uyduğu durum.
            shared = g == x.key
            # Kişi denetiminde zamir alternatifi ayrı bir çözüm olarak saklanır.
            pronoun = (a.root == a.final == "PRON" and b.poss in PERSONAL
                       and x.root == x.final == "NOUN" and lower(x.lemma) == lower(a.lemma)
                       and y.poss not in a.owners)
            if shared or pronoun:
                witnesses.append(dict(local=[x.key, y.key], alternative=[g, h],
                                      local_person=y.poss, verbal_person=b.poss,
                                      kind="same_owner" if shared else "pronoun"))
    return witnesses


def evaluate(words, first, head, local_pairs, far_pairs):
    """Bir P419 varsayımı için dört görünüm. Sıralar cümle içidir.

    words yalnız eksiksiz, hizalı ve kontrol dışı birimleri içerir. Sağda yalnız
    başın hemen ardından gelen, P418'de aynı tamlayanla kayıtlı çift incelenir.
    """
    if not 0 <= first < head or not all(paths(words.get(i)) for i in range(first, head + 1)):
        raise ValueError("Yerel öbekte eksik veya hizasız birim")
    left, right = words[first], words[head]
    middle = [words[i] for i in range(first + 1, head)]
    starts, ends = paths(left), paths(right)
    local = [(parse(g), parse(h)) for g, h in sorted({tuple(p) for p in local_pairs})]
    if not local or any(a not in starts or b not in ends or b.poss not in a.owners for a, b in local):
        raise ValueError("Yerel aday çifti doğrulanamadı")
    pos = pos_evidence(left, words.get(first - 1), middle, local)
    # Aynı kökte belirtme ve P3 rakipleri. İlgeci yalnız mastar destekliyorsa kullan.
    acc = sorted({p.key for p in ends if p.root == p.final == "NOUN" and p.events == ("CASE_ACC",)
                  and any(q.lemma == p.lemma and q.events == ("POSS_3_SING",) for _, q in local)})
    pos["accusative"] = acc
    type_flags = []
    if pos["compound"]:
        type_flags.append("bare_compound")
    if not middle and pos["postposition"] and pos["preceding_infinitive"] and acc:
        type_flags.append("infinitive_postposition")

    far_word = words.get(head + 1)
    witnesses = verbal_evidence(local, far_pairs, starts, paths(far_word)) if paths(far_word) else []
    person_flags, combined = [], []
    if any(p["kind"] == "same_owner" for p in witnesses):
        person_flags.append("competing_verbal_head")
    if (pos["inner_noun"] and pos["personal_genitive"]
            and not any(a.key in pos["personal_genitive"] for a, _ in local)
            and any(p["kind"] == "pronoun" and p["alternative"][0] in pos["personal_genitive"]
                    for p in witnesses)):
        combined.append("personal_subject")
    outcomes = {}
    for mode, reasons in (("P419", []), ("T", type_flags), ("K", person_flags),
                          ("TK", type_flags + person_flags + combined)):
        outcomes[mode] = dict(state="defer" if reasons else "hypothesis", reasons=reasons)
    return dict(pos=pos, person=witnesses, modes=outcomes, evidence={}, applied=False)


def review(edge, source, by_pair, words, index):
    """Kayıtlı 196 çiftin dışına çıkma. Önceden kapalı bir ilişkiyi açma."""
    was = edge["modes"]["RF"]["state"]
    g, h = edge["owner"], edge["head"]
    if was == "blocked":
        return dict(owner=g, head=h, phrase=edge["phrase"], evidence={}, applied=False,
                    modes={m: dict(state="blocked", reasons=edge["modes"]["RF"]["remaining"]) for m in MODES})
    if was != "hypothesis":
        raise ValueError("Beklenmeyen P419 durumu")
    first, head = index[g], index[h]
    if [index[p] for p in edge["between"]] != list(range(first + 1, head)):
        raise ValueError("Kesintili öbek")
    pairs = edge["joint_nonfinite_free"] or source["support_pairs"]
    if not set(map(tuple, pairs)) <= set(map(tuple, source["support_pairs"])):
        raise ValueError("P418 dışı anahtar çifti")
    following = words.get(head + 1)
    peer = by_pair.get((g, following.position)) if following else None
    far = []
    if (peer and "clause" in peer["scope"] and set(peer["scope"]) <= ALLOWED_SCOPE
            and peer["between"] == [*edge["between"], h]):
        far = peer["support_pairs"]
    result = evaluate(words, first, head, pairs, far)
    result.update(owner=g, head=h, phrase=edge["phrase"], local_pairs=pairs,
                  next_head=following.position if far else None)
    return result
