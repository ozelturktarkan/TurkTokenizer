"""Preparation checks on invented examples, separate from the registered panel."""
import io
import json

from experiments.p208_context_signals.lexicon import unmark
from .pilot import measure
from .report import render
from .rules import day_evidence, extend


def path(lemma, tag="PROPN", event="CASE_LOC"):
    return json.dumps([lemma, tag, [[event, "-"]], tag], ensure_ascii=False, separators=(",", ":"))


def check():
    march = path("mart")
    pool = {march: [[10, 20]]}
    for prefix in ("toplantı 12 ", "ayın 13 – 16 ", "tarih: 7 ", "29 "):
        hit = day_evidence(prefix, pool)
        assert hit.strict and hit.loose and hit.key == march, prefix
    for prefix in ("yüzde 4,7 ", "yüzde 4 , 7 ", "4.7 ", "% 7 ", "binde 7 ",
                   "eksi 7 ", "19:07 ", "3/7 ", "22–7 ", "100-7 ", "%2,6–7 "):
        hit = day_evidence(prefix, pool)
        assert hit.loose and not hit.strict, prefix
    for prefix in ("abc7 ", "0 ", "32 ", "2026 ", "12", ""):
        assert not day_evidence(prefix, pool).loose, prefix
    for lemma, day in (("şubat", 30), ("eylül", 31)):
        hit = day_evidence(f"{day} ", {path(lemma): [[11, 20]]})
        assert hit.loose and not hit.strict
    assert day_evidence("29 ", {path("şubat"): [[11, 20]]}).strict
    for alternatives in ({}, {path("mart", "NOUN"): [[9, 20]]},
                         {path("mart", event="CASE_ACC"): [[10, 21]]},
                         {march: [[10, 20], [11, 20]]}, {march: []},
                         {march: [[10, 20]], path("nisan"): [[12, 20]]}):
        hit = day_evidence("15 ", alternatives)
        assert extend("abstain", [], hit, strict=True) == ("abstain", [])
    hit = day_evidence("12 ", pool)
    for stance in ("PROPN", "NOUN", "conflict"):
        assert extend(stance, ["old"], hit, strict=True) == (stance, ["old"])

    common = path("ocak", "NOUN")
    proper = path("ocak")
    person = path("ekin", event="CASE_DAT")
    pools = {
        "ocakta": {"inventory": {"proper": {proper: [[30, 20]]}, "noun": [common]}},
        "ekine": {"inventory": {"proper": {person: [[40, 21]]}, "noun": []}},
    }

    def sample(sentence, prefix, target, gold, is_person=False):
        return dict(sentence=sentence, token=1, document="belge-" + sentence, word=unmark(target),
                    source=target, text=prefix + target + " oldu.", start=len(prefix),
                    end=len(prefix + target), reference=gold, person=is_person,
                    stance="PROPN" if is_person else "abstain",
                    after=[person] if is_person else [], physical_after=is_person)

    rows = [sample("tarih", "Buluşma 12 ", "ocakta", proper),
            sample("oran", "Beklenti yüzde 1,4 ", "Ocak’ta", proper),
            sample("cins", "İlk ", "ocakta", common),
            sample("kişi", "Ece ", "Ekin’e", person, True)]
    log = io.StringIO()
    result = measure(rows, pools, log, {("tarih", 1)}, ("oran", 1))
    checks = result["checks"]
    assert checks["days_gained"] == checks["people_preserved"] == checks["percent_blocked"] == 1
    assert checks["controls_preserved"] == 3 and checks["new_false_proper"] == 0
    assert result["gained_documents"] == ["belge-tarih"]
    details = [json.loads(line) for line in log.getvalue().splitlines()]
    assert details[0]["physical_ids"][proper] == [[30, 20]]
    assert details[1]["number_only"][0] == "PROPN" and details[1]["calendar"][0] == "abstain"
    assert "yüzde karşı örneği" in render(dict(result, success=False))
    # Spelling alone cannot change the decision when the input pool is shared.
    guarded_case = sample("tarih", "Buluşma 12 ", "Ocak’ta", proper)
    alt_log = io.StringIO()
    measure([guarded_case], pools, alt_log, set(), None)
    assert json.loads(alt_log.getvalue())["calendar"] == details[0]["calendar"]
    # A numeral can also count common nouns. Make sure such an opening is
    # counted as a false positive, even when the candidate inventory is identical.
    noun = sample("adet", "Kullandığımız 3 ", "ocakta", common)
    failure = measure([noun], pools, io.StringIO(), set(), None)
    assert failure["checks"]["new_false_proper"] == failure["checks"]["new_wrong_path"] == 1
