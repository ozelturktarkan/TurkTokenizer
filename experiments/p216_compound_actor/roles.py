"""Decide from masked text, a document-separated given name and frozen candidate paths."""
import json

from experiments.p208_context_signals.lexicon import lower
from experiments.p213_person_action.rules import STOPS
from experiments.p215_reported_actor.rules import GEN, GEN_ENDINGS, GEN_SUFFIXES


def has_path(paths, lemma, start, ends, events):
    return any(p["root"] == lemma and p["root_pos"] == start and p["final_pos"] in ends
               and tuple(e for e, _ in p["events"]) == events for p in paths)


def matrix_action(tail, readings):
    for i in range(len(tail) - 1):
        if tail[i] in STOPS:
            break
        if tail[i:i+2] != ("tadına", "baktık"):
            continue
        if i + 2 < len(tail) and tail[i+2] not in STOPS:
            continue
        if has_path(readings(tail[i+1]), "bak", "VERB", {"VERB"}, ("TAM_PAST", "AGR_1_PLUR")):
            return dict(phrase="tadına baktık", actor="first_person_plural", offset=i)
    return None


def decide(previous, word, left, right, document, witness, proper, complete, readings):
    tail = tuple(lower(t) for t in right)
    result = dict(current=previous, witness_used=False, relative=None, matrix=matrix_action(tail, readings),
                  reason="önceki karar")
    if previous[0] != "abstain":
        return result
    result["reason"] = "bağımsız ön ad tanığı yok"
    if not witness or not left or lower(left[-1]) != witness["first"] or document == witness["document"]:
        return result
    surname = witness["surname"]
    if (word == surname or any(word == surname + s for s in GEN_SUFFIXES)
            or any(json.loads(k)[0] == surname for k in proper)):
        return result
    result["witness_used"] = True
    result["reason"] = "tamlayan ile bitişik ikram etme eylemi bulunmadı"
    if (not word.endswith(GEN_ENDINGS) or tail[:2] != ("ikram", "ettiği")
            or len(tail) < 3 or not tail[2].isalpha()):
        return result
    if not has_path(readings(tail[1]), "et", "VERB", {"NOUN", "ADJ"}, ("PART_DIK", "POSS_3_SING")):
        result["reason"] = "ettiği için etken fiilimsi ve üçüncü tekil kişi yolu bulunmadı"
        return result
    result["relative"] = dict(phrase="ikram ettiği", actor="surname", offset=0)
    if not complete:
        result["reason"] = "soyadının fiziksel aday araması tamamlanmadı"
        return result
    keys = [k for k in proper if json.loads(k)[1:] == ["PROPN", GEN, "PROPN"]]
    if len(keys) == 1 and len(proper[keys[0]]) == 1 and proper[keys[0]][0]:
        result.update(current=["PROPN", keys], reason="ikram eden kişi ve tek fiziksel tamlayan yolu")
    else:
        result["reason"] = "eylem bağı bulundu, tek fiziksel PROPN + CASE_GEN yolu bulunamadı"
    return result
