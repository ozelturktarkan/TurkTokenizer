"""Read-only narrowing of P209 person votes. No reference labels enter these functions."""
from functools import lru_cache
import json

from experiments.p208_context_signals.lexicon import lower
from experiments.p177_document_train.valency import PREDICATES

ACC, GEN = "CASE_ACC", "CASE_GEN"
P2, P3 = "POSS_2_SING", "POSS_3_SING"
ROLE_GOALS = {"başına", "göreve", "makama", "görevine", "başkanlığına", "müdürlüğüne"}
APPOINT = {"getir", "seç"}
OWNERS = {"benim", "senin", "sizin", "bizim", "onun", "onların", "kendi", "kendinin"}


def shortest(keys):
    if not keys:
        return []
    lengths = {key:len(json.loads(key)[2]) for key in keys}
    minimum = min(lengths.values())
    return [k for k in keys if lengths[k] == minimum]


class Morphology:
    def __init__(self):
        self.analyzer = None

    @lru_cache(maxsize=512)
    def __call__(self, token):
        if self.analyzer is None:
            from typed_candidates_p21 import Analyzer
            self.analyzer = Analyzer()
        readings = self.analyzer.candidates(token)
        if not readings["search_complete"]:
            return ()
        return [(p["root"], p["root_pos"], p["final_pos"], tuple(e for e, _ in p["events"]))
                for p in readings["paths"]]


def bare_modifier(readings):
    return any(pos in {"ADJ", "NOUN"} and pos == final and not events
               for _, pos, final, events in readings)


def possessed_head(right, morph):
    for index, token in enumerate(right[:3]):
        if not token.isalpha() or token != lower(token):
            break
        readings = morph(token)
        for _, _, final, events in readings:
            if final in {"NOUN", "ADJ"} and any(e in {P3,"POSS_3_PLUR"} for e in events):
                return " ".join(right[:index+1])
        if not bare_modifier(readings):
            break
    return None


def clause_tail(left):
    tail = []
    for token in reversed(left):
        if not token.isalpha() or lower(token) in {"ama", "fakat", "ve", "yahut", "veya"}:
            break
        tail.append(lower(token))
    return tail[::-1]


def appointment(left, right, morph):
    if not right or not right[0].isalpha() or right[0] != lower(right[0]):
        return None
    if len(right) > 1 and right[1] not in {".", "!", "?", "…"}:
        return None
    # Require an overt goal and a complete predicate, not just any nearby verb.
    # Only a particle and/or a relative modifier may intervene after the goal.
    goal = next((i for i in range(len(left)-1, -1, -1) if left[i] in ROLE_GOALS), None)
    if goal is None or len(left) - goal > 8:
        return None
    middle = left[goal+1:]
    if middle[:1] in (["da"], ["de"]):
        middle = middle[1:]
    if middle and not any("PART_DIK" in ev and (P3 in ev or "POSS_3_PLUR" in ev)
                          for _, _, _, ev in morph(middle[-1])):
        return None
    for lemma, pos, final, ev in morph(right[0]):
        if (lemma in APPOINT and lemma in PREDICATES and pos == final == "VERB"
                and any(e.startswith("TAM_") for e in ev)
                and not any(e.startswith(("VOICE_", "PART_", "CONV_")) for e in ev)):
            return left[goal] + " … " + right[0]
    return None


def narrow(person, combined, left, right, morph):
    keys = combined["keys"]
    if person["stance"] != "PROPN" or combined["stance"] != "PROPN" or len(keys) != 2:
        return keys, "P209 kararı korundu", ""
    if not set(keys).issubset(person["keys"]):
        return keys, "yollar kişi tanığıyla örtüşmüyor", ""
    parsed = [json.loads(k) for k in keys]
    if (len({(p[0],p[1],p[3]) for p in parsed}) != 1 or parsed[0][1] != "PROPN"
            or parsed[0][3] != "PROPN" or any(bound != "-" for p in parsed for _,bound in p[2])):
        return keys, "farklı kök, tür veya türetim", ""
    anchor = None
    for e in person["evidence"]:
        if e.get("basis") in {"unvan","ad sözlüğü"}:
            words = tuple(e["anchor"].split())
            if words and tuple(left[-len(words):]) == words:
                anchor = words
                break
    if not anchor:
        return keys, "bitişik ön ad tanığı yok", ""
    before = clause_tail(left[:-len(anchor)])
    if OWNERS.intersection(before):
        return keys, "aynı bölümde görünür iyelik zamiri", ""
    paths = {tuple(e for e, _ in p[2]):k for k, p in zip(keys, parsed)}
    if paths.keys() == {(ACC,), (P3,)}:
        link = appointment(before, right, morph)
        if link:
            return [paths[(ACC,)]], "görev bildiren yönelme ve bitişik etken yüklem", link
    if paths.keys() == {(GEN,), (P2, GEN)}:
        head = possessed_head(right, morph)
        if head:
            return [paths[(GEN,)]], "tanıklı soyad ve sağda iyelikli baş", head
    return keys, "rol veya tam yol kanıtı yetersiz", ""
