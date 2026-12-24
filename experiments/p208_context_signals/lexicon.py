"""Lexical resources for the two cues; no P207 labels are used to build them."""
from collections import defaultdict
import json
from pathlib import Path
import re
import unicodedata

from stable_p21 import ROOT

BASE = Path(__file__).resolve().parent
NAMES = ROOT/"upstream/base/data/person-names.dict"
UD = [ROOT/f"data/a1a2a3-sources-v1/{t}/tr_{t.lower()}-ud-train.conllu" for t in ("IMST", "BOUN")]
HONORIFICS = {"bey", "hanım"}
TITLES = set("doktor avukat gazeteci yazar yönetmen sanatçı profesör general albay şair oyuncu ressam müzisyen".split())
NON_PERSON = TITLES | set("üniversitesi mahkemesi bakanlığı bankası kurulu kurumu derneği başkanı müdürü bey hanım".split())
MATERIALS = set("""ahşap alçı alüminyum altın bakır bambu bazalt beton bronz cam çamur çelik çimento çini çinko
demir deri elmas epoksi fiber granit gümüş ipek kadife kağıt kâğıt kalay kauçuk keçe keten kil kireç krom kumaş
kurşun kuvars lateks lif mermer metal mika naylon nikel odun pamuk pirinç plastik polimer polietilen polyester
porselen reçine sac saten seramik silikon sünger tahta taş titanyum tunç tuğla yün zift""".split())
MONTHS = set("ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split())


def lower(raw):
    return unicodedata.normalize("NFC", raw).replace("I", "ı").replace("İ", "i").lower()


def unmark(raw):
    return lower(raw).replace("'", "").replace("’", "")


def fingerprint(text):
    return "".join(c for c in lower(text) if c.isalnum())


def ud_sentences(path):
    doc, text, rows = "all", None, []
    with path.open(encoding="utf8") as stream:
        for raw in stream:
            s = raw.rstrip("\r\n")
            if s.startswith("# newdoc id = "):
                doc = s.split(" = ", 1)[1]
            elif s.startswith("# text = "):
                text = s.split(" = ", 1)[1]
            elif not s and rows:
                yield doc, text, rows
                text, rows = None, []
            elif s and s.split("\t", 1)[0].isdecimal():
                rows.append(s.split("\t"))
    if rows:
        yield doc, text, rows


class Lexicon:
    def __init__(self, given, pairs, territories):
        self.given = frozenset(given)
        self.pairs = pairs
        self.territories = frozenset(territories)
        self.max_territory_words = max((len(x.split()) for x in self.territories), default=1)

    def peer_types(self, lemma):
        kinds = set()
        if lemma in self.territories:
            kinds.add("territory")
        if lemma in MATERIALS:
            kinds.add("material")
        if lemma in MONTHS:
            kinds.add("month")
        return kinds


def build(excluded_texts):
    given = {lower(fields[0]) for s in NAMES.read_text("utf8").splitlines()
             if (fields := s.split()) and fields[0].isalpha() and fields[0].istitle()}
    countries = {lower(s) for s in json.loads((BASE/"territories.json").read_text("utf8"))["territories"].values()}
    names_from_file = len(given)
    surnames = defaultdict(set)
    human = set()
    blocked = {}
    for path in UD:
        skip = {doc for doc, text, _ in ud_sentences(path) if text and fingerprint(text) in excluded_texts}
        blocked[path.parent.name] = sorted(skip)
        for doc, _, rows in ud_sentences(path):
            if doc in skip:
                continue
            for j, t in enumerate(rows):
                if t[3] != "PROPN" or not t[1].istitle() or not t[1].isalpha() or lower(t[1]) != lower(t[2]):
                    continue
                first = lower(t[1])
                if first in NON_PERSON or first in countries:
                    continue
                nxt = rows[j+1] if j+1 < len(rows) else None
                if t[7].split(":")[0] == "vocative" or (nxt and lower(nxt[1]) in HONORIFICS):
                    human.add(first)
                if not nxt or nxt[3] != "PROPN" or not nxt[2].isalpha():
                    continue
                linked = ((nxt[6] == t[0] and nxt[7].split(":")[0] == "flat") or
                          (t[6] == nxt[0] and t[7].split(":")[0] == "flat"))
                if linked and lower(nxt[2]) not in NON_PERSON:
                    surnames[first].add(lower(nxt[2]))
    # 'flat' also includes organizations. These are candidate first names;
    # the pilot measures their false supports on the same common-noun rows.
    repeated = {n for n, seconds in surnames.items() if len(seconds) >= 2}
    given = (given | human | repeated) - NON_PERSON - countries
    pairs = {n:frozenset(seconds) for n, seconds in surnames.items() if n in given}
    return Lexicon(given, pairs, countries), dict(dictionary_names=names_from_file, human_context=len(human),
               repeated_flat=len(repeated), given=len(given), excluded_UD_documents=blocked,
               full_pairs=sum(map(len, pairs.values())))
