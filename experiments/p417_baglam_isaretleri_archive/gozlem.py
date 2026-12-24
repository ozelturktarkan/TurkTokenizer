"""P417 · Salt okunur gözlem taslağı. Üretimde çağrılmaz, seçim yapmaz.

Girdi, P21 Context ve aynı metin için önceden elde edilmiş propose alanlarıdır.
Konum haritası yalnızca kontrol ayrımı içindir. Bilinmeyen bir işaret döndürülmez.
"""
from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path

SURFACE = ("madan_bicimi", "maksizin_bicimi", "ca_bicimi")
CONSENSUS = ("ad_cekimi", "dis_hal_yok", "ad_cogul_kanitli",
             "olumsuzluk_hedef_fiilde", "genis_zaman_govdesi", "gelecek_sifat_fiili")
PAIR = ("ayni_tabanli_karsit_cift", "ilk_oge", "ikinci_oge")


def endings(word):
    """B. Yalnız hedefin son harfleri. Ham aralıkları değiştirme."""
    form = unicodedata.normalize("NFC", word).translate(str.maketrans("Iİ", "ıi")).lower()
    tails = (("madan", "meden"), ("maksızın", "meksizin"), ("ca", "ce", "ça", "çe"))
    return frozenset(k for k, suffixes in zip(SURFACE, tails) if form.endswith(suffixes))


def _parse(key):
    row = json.loads(key)
    if not isinstance(row, list) or len(row) != 4:
        raise ValueError("Geçersiz P21 anahtarı")
    lemma, root, pairs, final = row
    if (not all(isinstance(x, str) and x for x in (lemma, root, final))
            or not isinstance(pairs, list) or any(
                not isinstance(p, list) or len(p) != 2
                or not all(isinstance(x, str) and x for x in p) for p in pairs)):
        raise ValueError("Geçersiz P21 olay dizisi")
    return lemma, root, tuple(e for e, _ in pairs), final


def _paths(proposal):
    if not proposal or proposal.get("search_complete") is not True:
        return ()
    keys = proposal.get("candidate_keys")
    if not isinstance(keys, (list, tuple)) or not keys:
        return ()
    if not all(isinstance(k, str) for k in keys):
        raise ValueError("Kanonik anahtarlar dizge olmalı")
    return tuple(_parse(k) for k in dict.fromkeys(keys))


def _nominal(events):
    return all(e == "NUMBER_PL" or e.startswith(("POSS_", "CASE_")) for e in events)


def _common(paths):
    """A. Her anahtarın desteklediği dar biçim koşulları."""
    flags = set()
    if not paths:
        return flags
    chains = [p[2] for p in paths]
    if all(r in ("NOUN", "PROPN") and t == r and _nominal(c) for _, r, c, t in paths):
        if all(chains):
            flags.add("ad_cekimi")
        if not any(e.startswith("CASE_") for c in chains for e in c):
            flags.add("dis_hal_yok")
        if all("NUMBER_PL" in c for c in chains):
            flags.add("ad_cogul_kanitli")
    if len({p[0] for p in paths}) == 1 and all(p[1] == "VERB" for p in paths):
        if all(c[:1] == ("POLARITY_NEG",) and c.count("POLARITY_NEG") == 1 for c in chains):
            flags.add("olumsuzluk_hedef_fiilde")
        if all(c == ("TAM_AOR", "CONV_KEN") and t == "ADV" for _, _, c, t in paths):
            flags.add("genis_zaman_govdesi")
        if all(t in ("ADJ", "NOUN") and "PART_FUT" in c and "TAM_FUT" not in c
               for _, _, c, t in paths):
            flags.add("gelecek_sifat_fiili")
    return flags


def _opposites(left, right):
    if not left or not right or len({p[0] for p in left + right}) != 1:
        return False
    for pool, stem in ((left, ("TAM_AOR",)), (right, ("POLARITY_NEG", "TAM_AOR"))):
        if not all(r == t == "VERB" and c in (stem, stem + ("AGR_3_SING",))
                   for _, r, c, t in pool):
            return False
    return True


@lru_cache(maxsize=1)
def _controls():
    data = json.loads(Path(__file__).with_name("summary.json").read_text(encoding="utf-8-sig"))
    groups = data["controls"]
    held = frozenset(groups["spelling"] + groups["no_native_path"])
    if len(held) != 55:
        raise ValueError("Kontrol listesi eksik")
    return held


def observe(plan, proposals, positions, j):
    """P21 birim dizini j için yalnız olumlu gözlemler. Puan ve seçili yol okunmaz.

    positions ve proposals aynı planın birim diziniyle anahtarlanmış sözlüklerdir.
    Kayıtlı konum yoksa o birimi hedef ya da komşu olarak kullanma.
    """
    held = _controls()

    def usable(k):
        pos = positions.get(k)
        return (0 <= k < len(plan.units) and plan.units[k].kind in ("WORD", "ABBREVIATION")
                and isinstance(pos, str) and bool(pos.strip()) and pos == pos.strip()
                and pos not in held)

    if not usable(j):
        return frozenset()
    target = plan.units[j]
    own = _paths(proposals.get(j))
    found = set(endings(plan.text[target.start:target.end])) | _common(own)
    if not own or target.group is None or target.index is None:
        return frozenset(found)
    for direction in (-1, 1):
        k = j + direction
        while 0 <= k < len(plan.units) and plan.units[k].kind == "LAYOUT":
            k += direction
        if not usable(k):
            continue
        other = plan.units[k]
        if other.group != target.group or other.index != target.index + direction:
            continue
        a, b = (other, target) if direction < 0 else (target, other)
        gap = plan.text[a.end:b.start]
        if not gap or any(ch not in " \t" for ch in gap):
            continue
        near = _paths(proposals.get(k))
        left, right = (near, own) if direction < 0 else (own, near)
        if _opposites(left, right):
            found.update(("ayni_tabanli_karsit_cift", "ilk_oge" if direction > 0 else "ikinci_oge"))
    return frozenset(found)
