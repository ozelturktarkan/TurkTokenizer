"""Read-only inventories for informal spellings. References never enter the probe."""
from collections import defaultdict
from functools import lru_cache
from typing import NamedTuple

from candidates_p21 import encodable, encode_path
from path_ranker_p21 import lower


def nominal(events):
    return bool(events) and all(target == "-" and (mid == "NUMBER_PL" or mid.startswith(("CASE_", "POSS_")))
                                for mid, target in events)


def unmark(text):
    return lower(text.replace("'", "").replace("’", ""))


def known_index(runtime):
    lexemes = runtime.analyzer.replay_lexemes
    promoted = runtime.analyzer.name_readings
    forms = defaultdict(set)
    lemmas, known_ids = set(), set()
    for row in runtime.codec.entries:
        if row["kind"] != "ROOT":
            continue
        ident = row["lexeme_id"]
        lex = lexemes.get(ident)
        if lex is None or lex.pos != "PROPN" or ident in promoted or "P11NameReading" in lex.attrs:
            continue
        surface = bytes.fromhex(row["surface_hex"]).decode("utf8")
        if surface.isalpha() and surface.istitle():
            forms[lower(surface)].add(surface)
            lemmas.add(lower(lex.lemma))
            known_ids.add(ident)
    if not forms or not known_ids:
        raise ValueError("Fiziksel sözlükte özel ad kökü bulunamadı")
    return forms, lemmas, known_ids


def spellings(word, forms):
    if not word.isalpha() or word != lower(word):
        raise ValueError("Küçük harfli, kesmesiz bir sözcük gerekiyor")
    candidates = set()
    for end in range(1, len(word)):
        for stem in forms.get(word[:end], ()):
            marked = stem + word[end:]
            candidates.add(marked)
            # The native analyzer checks which root/plural/possessive boundaries
            # can carry the apostrophe. No reference boundary is supplied here.
            for cut in range(len(stem), len(marked)):
                candidates.add(marked[:cut] + "'" + marked[cut:])
    return sorted(candidates)


class Reading(NamedTuple):
    key: str
    ids: tuple  # Physical ROOT followed by all physical AFFIX IDs, layout excluded.


class Inventory(NamedTuple):
    complete: bool
    keys: frozenset
    proper: frozenset


class Probe:
    def __init__(self, runtime):
        self.runtime = runtime
        self.forms, self.lemmas, self.known_ids = known_index(runtime)

    @lru_cache(maxsize=8192)
    def inventory(self, text):
        codec = self.runtime.codec
        native = self.runtime.analyzer.candidates(text)
        keys, proper = set(), set()
        for p in native["paths"]:
            if not encodable(p, codec):
                continue
            keys.add(p["key"])
            parts = p["parts"]
            if (p["root_pos"] != "PROPN" or p["final_pos"] != "PROPN" or not nominal(p["events"])
                    or parts[0]["lexeme_id"] not in self.known_ids
                    or not any(t["kind"] == "AFFIX" and t["surface"] for t in parts)):
                continue
            encode_path(p, codec, text)  # Validates exact reconstruction of this spelling.
            ids = tuple(codec.lookup[t["kind"], t["key"]] for t in parts if t["kind"] != "LAYOUT")
            proper.add(Reading(p["key"], ids))
        return Inventory(native["search_complete"], frozenset(keys), frozenset(proper))

    @lru_cache(maxsize=None)
    def observe(self, word):
        original = self.inventory(word)
        complete = original.complete
        variants = {}
        for marked in spellings(word, self.forms):
            if unmark(marked) != word:
                raise ValueError("Kaynak yazıma dönüş bozuldu " + marked)
            inv = self.inventory(marked)
            complete = complete and inv.complete
            for path in inv.proper:
                variants.setdefault(path, marked)
        return original, variants, complete
