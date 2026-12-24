"""Read Kalbur data as external root evidence; never infer an affix ID or modify a tokenizer."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import unicodedata

BASE = Path(__file__).resolve().parent
VOWELS = frozenset("aeıioöuü")
SOFT = {"p":"b", "ç":"c", "t":"d", "k":"ğ", "g":"ğ"}
METHODS = ("dictionary", "listed")


def normal(s):
    return unicodedata.normalize("NFC", s).translate(str.maketrans({"I":"ı", "İ":"i"})).lower()


class Witness:
    def __init__(self, roots, suffixes, listed):
        self.stems = defaultdict(set)
        self.bare = set()
        self.suffixes = defaultdict(set)
        self.listed = defaultdict(set)
        for line in suffixes:
            fields = line.split()
            if len(fields)==2 and fields[0].isalpha() and fields[1] not in {"OZ","OZEL"}:
                self.suffixes[normal(fields[0])].add(fields[1])
        for line in roots:
            fields = line.split()
            if len(fields)<2 or not fields[0].isalpha() or not fields[0].islower():
                continue
            raw,kind,*flags = fields
            if raw!=normal(raw) or kind in {"OZ","OZEL","KIS"}:
                continue
            self.bare.add(raw)
            if "YAL" in flags:
                continue
            self.stems[raw].add((raw,kind,False))
            # Only explicit flags license a surface alternation before a vowel.
            if "YUM_NK" in flags and raw.endswith("nk"):
                self.stems[raw[:-1]+"g"].add((raw,kind,True))
            elif "YUM" in flags and raw[-1] in SOFT:
                self.stems[raw[:-1]+SOFT[raw[-1]]].add((raw,kind,True))
            if "DUS" in flags and len(raw)>2 and raw[-2] in VOWELS:
                self.stems[raw[:-2]+raw[-1]].add((raw,kind,True))
        for line in listed:
            word,sep,analysis = line.strip().partition(",")
            root = analysis.partition(":")[0]
            if sep and word.isalpha() and word.islower() and root.isalpha() and root.islower():
                self.listed[normal(word)].add(normal(root))

    @classmethod
    def load(cls):
        src=BASE/"kalbur"
        def lines(name):
            return (src/name).read_text(encoding="utf-8-sig").splitlines()
        return cls(lines("KOKLER.txt"), lines("EKLER.txt"), lines("KOKBULTEST.txt"))

    @lru_cache(maxsize=16384)
    def dictionary(self, raw):
        # Enumerate all supported roots rather than rewarding a longer or shorter one.
        roots = {raw} if raw in self.bare else set()
        for i in range(1,len(raw)):
            tail = raw[i:]
            types = self.suffixes.get(tail)
            if types:
                for root,kind,vowel_only in self.stems.get(raw[:i],()):
                    if kind in types and (not vowel_only or tail[0] in VOWELS):
                        roots.add(root)
        return frozenset(roots)

    def evidence(self, raw):
        return {"dictionary": self.dictionary(raw), "listed": self.listed.get(raw,frozenset())}


def vote(baseline, competitors, external):
    if baseline not in competitors:
        raise ValueError("Taban kök aday envanterinde yok")
    if len(competitors)<2:
        return baseline, "same_root"
    if not external:
        return baseline, "no_evidence"
    if len(external)>1:
        return baseline, "ambiguous"
    choice, = external
    if choice not in competitors:
        return baseline, "outside_candidates"
    return choice, "supports_baseline" if choice==baseline else "switch"


def effect(before,after,gold):
    if gold is None:
        return "unscored"
    if before==after:
        return "unchanged"
    if after==gold:
        return "fixed"
    if before==gold:
        return "lost"
    return "wrong_to_wrong"
