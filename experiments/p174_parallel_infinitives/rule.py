"""Read-only evidence from local P21 inventories and accepted neighbour paths."""
from experiments.p169_poss_acc_evidence.rules import pairs, parse


def plain_object(path):
    _, pos, events, final = parse(path)
    if final != "NOUN" or not events or events[-1] != ["CASE_ACC", "-"]:
        return False
    stem = events[:-1]
    if pos == "NOUN":
        return stem in ([], [["NUMBER_PL", "-"]])
    return pos == "VERB" and stem in (
        [["PART_AN", "NOUN"]], [["PART_AN", "ADJ"], ["ZERO_NOUN", "NOUN"]])


def infinitive(keys, lemma):
    return len(keys) == 1 and parse(keys[0]) == [lemma, "VERB", [["INF_MAK", "NOUN"]], "NOUN"]


def inspect(words, i, keys, accepted):
    """All arrays refer to one unbroken P21 context group. None means incomplete search."""
    if not 0 <= i < len(words) or not len(words) == len(keys) == len(accepted):
        raise ValueError("Hedef ve bağlam uyuşmuyor")
    result = {"structural_acc": None, "proposal": None, "witnesses": {}, "unresolved": []}

    def stop(reason):
        return dict(result, reason=reason)

    if not keys[i]:
        return stop("Eksiksiz hedef envanteri yok")
    pair_list = pairs(keys[i])
    if len(pair_list) != 1:
        return stop("Tek bir aynı köklü iyelik–belirtme çifti yok")
    pair, = pair_list
    if len({parse(k)[0] for k in keys[i]}) != 1:
        return stop("Hedefte rakip kök var")
    if i < 4 or i+1 >= len(words) or words[i-2] != ",":
        return stop("İki mastarı ayıran bitişik virgül düzeni yok")
    obj, first, mod, second = i-4, i-3, i-1, i+1
    if not all(keys[j] for j in (obj, first, mod, second)):
        return stop("Komşu aday envanteri eksik")
    if not infinitive(keys[first], "bul") or not infinitive(keys[second], "çöz"):
        return stop("Bulmak ve çözmek için iki tek etken mastar yolu yok")
    if len({parse(k)[0] for k in keys[obj]}) != 1 or len({parse(k)[0] for k in keys[mod]}) != 1:
        return stop("İlk nesnede veya niteleyicide rakip kök var")
    objects = [k for k in keys[obj] if plain_object(k)]
    modifiers = [k for k in keys[mod] if parse(k)[1:] == ["ADJ", [], "ADJ"]]
    if not objects or not modifiers:
        return stop("İlk nesne için belirtme veya ikinci nesne için yalın sıfat yolu yok")
    result["structural_acc"] = pair["acc"]
    result["witnesses"] = {"first_object": objects, "first_infinitive": keys[first][0],
                           "modifier": modifiers, "second_object": pair["acc"], "second_infinitive": keys[second][0]}
    # An available adjective can also be the noun heading a compound. A possible
    # first object can also carry a possessive. Never break either tie by gold.
    for j, role, options in ((obj, "ilk nesne", objects), (mod, "niteleyici", modifiers)):
        if set(keys[j]) != set(options) and accepted[j] not in options:
            result["unresolved"].append(role)
    if result["unresolved"]:
        return stop("Yapı bulundu; komşu okumaları açık kaldı")
    result["proposal"] = pair["acc"]
    return stop("İki ayrı nesne–mastar bağı desteklendi")
