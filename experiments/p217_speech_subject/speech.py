import json

from experiments.p208_context_signals.lexicon import lower
from experiments.p213_person_action.rules import NAME_BOUNDARY, STOPS
from experiments.p216_compound_actor.roles import has_path


def decide(previous, word, left, right, document, witness, lookup, readings, *, allow_gap):
    result = dict(current=previous, witness_used=False, speaker=None, selected_ids={},
                  reason="önceki etkin karar")
    if previous[0] != "abstain":
        return result
    result["reason"] = "başka soyadından bağımsız ön ad tanığı yok"
    if (not witness or not left or document == witness["document"] or lower(left[-1]) != witness["first"]
            or word == witness["surname"]):
        return result
    result["witness_used"] = True
    prefix = tuple(map(lower, left[:-1]))
    tail = tuple(map(lower, right))
    result["reason"] = "ad-soyad ve çekimli konuşma eylemi arasında uygun bağ yok"
    if prefix and prefix[-1] not in NAME_BOUNDARY and prefix[-2:] != ("ifade", "eden"):
        return result
    offset = 2 if allow_gap and tail[:2] == (",", "şöyle") else 0
    if (tail[offset:offset+1] != ("konuştu",)
            or (tail[offset+1:] and tail[offset+1] not in STOPS | {":"})):
        return result
    if not has_path(readings("konuştu"), "konuş", "VERB", {"VERB"}, ("TAM_PAST", "AGR_3_SING")):
        result["reason"] = "çekimli fiilin üçüncü tekil kişi yolu bulunamadı"
        return result
    proper, complete = lookup(word)
    if any(json.loads(k)[0] == witness["surname"] for k in proper):
        result.update(witness_used=False, reason="tanık aynı soyadını içeriyor")
        return result
    bare = [k for k in proper if json.loads(k)[1:] == ["PROPN", [], "PROPN"]]
    if complete and proper and not bare:
        result["reason"] = "mevcut özel ad yolları yalnız çekimli biçimi destekliyor"
        return result
    result["speaker"] = dict(predicate="konuştu", actor="surname", offset=offset)
    if not complete:
        result["reason"] = "bağ bulundu, aday araması eksik"
    elif len(bare) != 1 or len(proper[bare[0]]) != 1 or len(proper[bare[0]][0]) != 1:
        result["reason"] = "bağ bulundu, tek fiziksel yalın özel ad kökü yok"
    else:
        key = bare[0]
        result.update(current=["PROPN", [key]], selected_ids={key:proper[key]},
                      reason="özne bağı ve tek fiziksel yalın özel ad kökü")
    return result
