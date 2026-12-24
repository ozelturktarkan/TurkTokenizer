"""P422. Yalnız bağlam tanığı üretir. Sözcük veya konum listesiyle karar vermez."""
from dataclasses import dataclass
from functools import lru_cache
from unicodedata import category

from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import THIRD, lower

MODES = ("TK", "U", "Z", "ZE", "ZED")
OUTER = {"CASE_DAT", "CASE_LOC", "CASE_ACC", "CASE_ABL", "CASE_INS", "CASE_GEN"}
MAX_CHAIN = 3
MAX_NOTE = 12


@dataclass(frozen=True)
class Unit:
    raw: str
    keys: tuple
    ready: bool = True
    gap: str = ""


parse = lru_cache(maxsize=4096)(_parse)


class Missing(Exception):
    pass


def keys(seq, i, coord=False):
    if i >= len(seq):
        return ()
    u = seq[i]
    if u.raw and all(category(c).startswith("P") for c in u.raw):
        return ()
    if not u.ready or not u.keys or (u.gap and not (coord and u.gap == "coordination")):
        raise Missing(i)
    return u.keys


def forms(available, kind):
    """Her okumanın kökü ve bütün olayları aynı P21 anahtarından gelir."""
    found = {}
    for k in available:
        lemma, root, events, final = parse(k)
        if root != "NOUN" or final != "NOUN":
            continue
        rest = events[1:] if events[:1] == ("NUMBER_PL",) else events
        if kind == "bare" and not events:
            found[(lower(lemma),)] = k
        if kind == "inner" and (not rest or len(rest) == 1 and rest[0] in THIRD):
            found[(lower(lemma),)] = k
        if kind == "end" and len(rest) == 2 and rest[0] in THIRD and rest[1] in OUTER:
            found[(lower(lemma), *events)] = k
    return found


def local(seq, start):
    """Ek kesitlerde sadece iki yerel okumanın bulunabildiğini denetle."""
    a, b = keys(seq, start), keys(seq, start+1)
    bare = forms(a, "bare").get((lower(seq[start].raw),))
    gen = [k for k in a if parse(k)[1:] == ("NOUN", ("CASE_GEN",), "NOUN")
           and lower(parse(k)[0]) != lower(seq[start].raw)]
    heads = [k for k in b if parse(k)[1] == parse(k)[3] == "NOUN"
             and parse(k)[2] and parse(k)[2][-1] in THIRD]
    return [[bare, g, h] for g in gen for h in heads if bare]


def after_note(seq, i):
    if i >= len(seq) or seq[i].raw != "(":
        return i
    for j in range(i+1, min(len(seq), i+MAX_NOTE+2)):
        if seq[j].raw == ")" and j > i+1:
            return j+1
        if seq[j].raw in {"(", ")", "[", "]", ".", "!", "?", ";"} or not seq[j].ready or seq[j].gap:
            break
    raise Missing(i)


def parallel(seq, begin, branch):
    """Yalnız sağdaki iki ad dizisini karşılaştır. Uzak uçla yeni bağ kurma."""
    end = begin + len(branch)
    join = after_note(seq, end)
    conjunction = next((k for k in keys(seq, join, coord=True)
                        if parse(k)[1:] == ("CONJ", (), "CONJ")), None)
    if not conjunction:
        return None
    base = forms(keys(seq, join+1), "bare")
    if not base:
        return None
    paired = []
    for offset, first in enumerate(branch):
        j = join + 2 + offset
        second = forms(keys(seq, j), "end" if offset == len(branch)-1 else "inner")
        same = sorted(first.keys() & second.keys())
        if not same:
            return None
        # İlk ara ad yalından üçüncü kişi iyeliğine geçebiliyorsa ayrı tanık sakla.
        shift = []
        if offset == 0 and len(branch) > 1:
            for k in keys(seq, begin):
                lemma, root, events, final = parse(k)
                if events or root != "NOUN" or final != "NOUN" or (lower(lemma),) not in same:
                    continue
                for other in keys(seq, j):
                    base_lemma, other_root, suffix, last = parse(other)
                    if (other_root == last == "NOUN" and lower(base_lemma) == lower(lemma)
                            and len(suffix) == 1 and suffix[0] in THIRD):
                        shift.append((k, other))
        a, b = shift[0] if shift else (first[same[0]], second[same[0]])
        paired.append(dict(left=begin+offset, right=j,
                           signature=[lower(parse(a)[0])] if shift else list(same[0]),
                           left_key=a, right_key=b, bare_to_third=bool(shift)))
    return dict(join=join, conjunction=conjunction, skipped=list(range(end, join)),
                bare_position=join+1, bare_key=next(iter(base.values())), pairs=paired,
                shift=paired[0]["bare_to_third"])


def inspect(seq, head):
    result = dict(chain=None, parallel=None, finite=False, unknown_at=[])
    begin = head + 1
    inner = []
    for i in range(begin, min(len(seq), begin+MAX_CHAIN)):
        try:
            available = keys(seq, i)
        except Missing as exc:
            result["unknown_at"].append(exc.args[0])
            break
        if i == begin:
            result["finite"] = bool(available) and all(
                parse(k)[3] == "VERB" and parse(k)[2] and parse(k)[2][-1].startswith("AGR_")
                for k in available)
        terminal = forms(available, "end")
        if terminal:
            branch = [*inner, terminal]
            witness = [dict(index=begin+n, candidates=sorted(d.values())) for n, d in enumerate(branch)]
            if not result["chain"]:
                result["chain"] = witness
            try:
                paired = parallel(seq, begin, branch)
            except Missing as exc:
                result["unknown_at"].append(exc.args[0])
                paired = None
            if paired:
                result.update(chain=witness, parallel=paired)
                break
        more = forms(available, "inner")
        if not more:
            break
        inner.append(more)
    result["signal"] = ("parallel" if result["parallel"] else "unknown" if result["unknown_at"]
                        else "chain_only" if result["chain"] else "finite" if result["finite"]
                        else "none")
    return result


def decide(tk, info):
    # Varsayım listesine geri dönüş otomatik kabul anlamına gelmez.
    states = dict.fromkeys(MODES, tk["state"])
    if tk["state"] != "defer" or tk["reasons"] != ["bare_compound"]:
        return states
    states["U"] = "hypothesis"
    if info["signal"] != "unknown":
        states["Z"] = "defer" if info["chain"] else "hypothesis"
        states["ZE"] = "defer" if info["parallel"] else "hypothesis"
        states["ZED"] = "defer" if info["parallel"] and info["parallel"]["shift"] else "hypothesis"
    return states
