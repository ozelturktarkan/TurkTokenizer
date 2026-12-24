"""Local, text-only attachment of a title or a personal predicate to a name pair."""
from experiments.p191_person_pair.model import surname_form, title
from path_ranker_p21 import lower

TITLES = frozenset("""başkan başkanı müdür müdürü yönetmen yönetmeni üsteğmen orgeneral general albay
doktor profesör gazeteci yazar avukat oyuncu sanatçı solist müzisyen denetmen denetmeni
görevlisi sözcüsü şarkıcı sekreteri""".split())
HEADS = frozenset("""mahkemesi dairesi başkanlığı caddesi sokağı mahallesi meydanı üniversitesi
hastanesi orkestrası senfoni bankası vakfı derneği kurumu kurulu bakanlığı belediyesi
topluluğu lisesi galerisi merkezi ajansı müdürlüğü şirketi gazetesi""".split())
NON_NAMES = TITLES | HEADS | {"hedef", "konu", "nihayet"}
GEN = {"ın", "in", "un", "ün", "nın", "nin", "nun", "nün"}
PARTICIPLES = {"yönettiği", "seslendirdiği", "yazdığı", "oynadığı", "söylediği", "bestelediği"}
ACTIONS = (("düet", "yaptı"), ("sahneye", "çıktı"), ("röportaj", "verdi"),
           ("şarkı", "söyledi"), ("ile", "bir", "ikili", "kurarak"), ("konuştu",), ("seslendirdi",))
QUOTES = {'"':'"', "'":"'", "“":"”", "‘":"’"}
REPORT = {"dedi", "diyor", "söyledi"}


def word(raw):
    return lower(raw.replace("’", "'").split("'")[0])


def entity_head(raw):
    stem = word(raw)
    return stem in HEADS or any(stem == head+suffix for head in HEADS
                                for suffix in ("na","ne","nı","ni","nın","nin","nda","nde","ndan","nden"))


def tail_is_entity(words, j):
    # Scan only the continuous title-case sequence after this surname.
    for raw in words[j:]:
        if entity_head(raw):
            return True
        if not surname_form(raw) or "'" in raw or "’" in raw:
            break
    return False


def quoted_speech(tail):
    q = 1 if tail[:1] == (",",) else 0
    if (len(tail) > 3 and tail[0].islower() and tail[0].endswith(("da","de","ta","te"))
            and tail[1:3] == ("kendi", "kendine")):
        q = 3
    if len(tail) <= q or tail[q] not in QUOTES:
        return False
    close = QUOTES[tail[q]]
    for k in range(q+1, min(q+32, len(tail)-1)):
        if tail[k] == close:
            return k > q+1 and tail[k+1] in REPORT
    return False


def attachment(words, j):
    if j < 0 or j+1 >= len(words):
        return None
    first, last = words[j:j+2]
    if not title(first) or not surname_form(last):
        return None
    if word(first) in NON_NAMES or word(last) in NON_NAMES or entity_head(first) or entity_head(last):
        return None
    if title(last) and (tail_is_entity(words, j+2) or
                        (j+2 < len(words) and surname_form(words[j+2]))):
        return None
    # A two-word fragment of a longer proper name does not identify its boundary.
    if j and surname_form(words[j-1]) and word(words[j-1]) not in TITLES:
        return None
    prev = lower(words[j-1]) if j else ""
    if prev in TITLES:
        return "title", words[j-1]
    if j >= 2 and prev == "olan" and lower(words[j-2]) in TITLES:
        return "title", words[j-2]+" "+words[j-1]
    tail = tuple(words[j+2:j+38])
    parts = last.replace("’", "'").split("'")
    if len(parts) == 2:
        if parts[1] in GEN and tail[:1] and tail[0] in PARTICIPLES:
            return "action", last+" "+tail[0]
        return None
    if tail[:1] in (("da",), ("de",)):
        tail = tail[1:]
    for action in ACTIONS:
        if tail[:len(action)] == action:
            return "action", " ".join(action)
    if quoted_speech(tail):
        return "action", "alıntı ve söyleme fiili"
    return None
