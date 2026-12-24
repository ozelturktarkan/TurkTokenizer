"""Apply the extra actor cue to a masked surname and the previous pilot decision."""
import json

from experiments.p208_context_signals.lexicon import lower, unmark

GEN = [["CASE_GEN", "-"]]
GEN_ENDINGS = ("ın", "in", "un", "ün")
GEN_SUFFIXES = GEN_ENDINGS + tuple("n" + ending for ending in GEN_ENDINGS)


def decide(previous, word, left, right, document, witness, proper, complete=True):
    result = dict(current=previous, witness_used=False, actor=None, predicate=None,
                  reason="önceki etkin karar")
    if previous[0] != "abstain":
        return result
    result["reason"] = "başka soyadından bağımsız ön ad tanığı yok"
    if not witness or witness["document"] == document or not left or lower(left[-1]) != witness["first"]:
        return result
    stem = witness["surname"]
    if (word == stem or any(word == stem + s for s in GEN_SUFFIXES)
            or any(json.loads(key)[0] == stem for key in proper)):
        return result
    result["witness_used"] = True
    tail = tuple(unmark(t) for t in right)
    if (len(left) >= 2 and lower(left[-2]) == "ben" and len(tail) >= 4
            and tail[0] == "ve" and tail[1].isalpha() and tail[2:4] == ("ile", "konuştum")):
        result["reason"] = "ile öbeği muhatabı gösteriyor, konuşan birinci tekil kişi"
        return result
    if tail[:2] != ("dediği", "gibi") or not word.endswith(GEN_ENDINGS):
        result["reason"] = "soyadına bağlı bir aktarım eylemi bulunmadı"
        return result
    result.update(actor="genitive_report", predicate=tail[0])
    if not complete:
        result["reason"] = "bağ var, aday araması tamamlanmadı"
        return result
    keys = [k for k in proper if json.loads(k)[1:] == ["PROPN", GEN, "PROPN"]]
    if len(keys) != 1 or len(proper[keys[0]]) != 1 or not proper[keys[0]][0]:
        result["reason"] = "bağ var, tek fiziksel PROPN + CASE_GEN yolu bulunmadı"
        return result
    result.update(current=["PROPN", keys], reason="tamlayan, dediği gibi ve tek fiziksel yol")
    return result
