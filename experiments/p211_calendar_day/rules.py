"""A day next to a month with a locative reading. Inputs exclude the target's original spelling."""
from dataclasses import dataclass
import json
import re

from experiments.p208_context_signals.lexicon import MONTHS, lower

# Match the whole number. Never take just the last digits of a year or identifier.
LAST_NUMBER = re.compile(r"(?<!\w)([0-9]+)[ \t]+\Z")
RANGE_START = re.compile(r"(?<!\w)([0-9]+)[ \t]*[-–—][ \t]*\Z")
RATE_OR_SIGN = re.compile(r"(?:[%‰+−-]|\b(?:yüzde|binde|eksi|artı))[ \t]*\Z")
NUMBER_PART = re.compile(r"[0-9][ \t]*[.,:/][ \t]*\Z")
MONTH_LIMITS = {"şubat":29, "nisan":30, "haziran":30, "eylül":30, "kasım":30}


@dataclass(frozen=True)
class Evidence:
    loose: bool = False
    strict: bool = False
    expression: str = ""
    reason: str = "bitişik gün ve ay yolu yok"
    key: str | None = None


def day_evidence(prefix, proper):
    match = LAST_NUMBER.search(prefix)
    if not match or len(match[1]) > 2 or not 1 <= int(match[1]) <= 31:
        return Evidence()
    months = {}
    for key in proper:
        lemma, pos, events, final = json.loads(key)
        if lemma in MONTHS and pos == final == "PROPN" and events == [["CASE_LOC","-"]]:
            months[key] = lemma
    if not months:
        return Evidence()
    day = int(match[1])
    before = lower(prefix[:match.start()])
    start = RANGE_START.search(before)
    expression = match[1]
    preceding = before
    if start:
        expression = start[0].strip() + " " + match[1]
        preceding = before[:start.start()]

    reason = ""
    if RATE_OR_SIGN.search(preceding) or NUMBER_PART.search(preceding):
        reason = "oran, işaret veya bileşik sayının parçası"
    elif start and (len(start[1]) > 2 or not 1 <= int(start[1]) <= day):
        reason = "geçersiz gün aralığı"
    elif not any(day <= MONTH_LIMITS.get(m,31) for m in months.values()):
        reason = "ayda bu gün yok"

    # Both arms share exactly the same path/ID test. The only ablation is
    # whether the number's context and calendar validity are checked.
    key = next(iter(months)) if len(months) == 1 else None
    if key is not None and (len(proper[key]) != 1 or not proper[key][0]):
        key = None
    return Evidence(True, not reason, expression,
                    reason or ("gün aralığı" if start else "bitişik takvim günü"), key)


def extend(stance, paths, evidence, *, strict):
    hit = evidence.strict if strict else evidence.loose
    if stance == "abstain" and hit and evidence.key is not None:
        return "PROPN", [evidence.key]
    return stance, paths
