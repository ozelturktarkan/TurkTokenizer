"""P416. Açıkça sağlanan bağlam işaretleri ile mevcut P21 adaylarını karşılaştırır.

Üretim girişine bağlanmaz. Özellik çıkarmaz, kaynak etiketi almaz, yol üretmez.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def parse_key(key):
    """P21 anahtarı [kök, başlangıç türü, sıralı olaylar, son tür]."""
    if not isinstance(key, str):
        raise ValueError("Kanonik aday anahtarı bir JSON dizgesi olmalı.")
    row = json.loads(key)
    if not isinstance(row, list) or len(row) != 4:
        raise ValueError("P21 anahtarında dört alan bekleniyor.")
    lemma, start, events, end = row
    if not all(isinstance(v, str) and v for v in (lemma, start, end)):
        raise ValueError("Kök, başlangıç türü veya son tür eksik.")
    if not isinstance(events, list) or any(
        not isinstance(e, list) or len(e) != 2 or
        not all(isinstance(s, str) and s for s in e) for e in events
    ):
        raise ValueError("Olay dizisi geçersiz.")
    return start, tuple(e[0] for e in events), end


def matches(parsed, spec):
    start, events, end = parsed
    if ("root" in spec and start not in spec["root"]) or (
        "final" in spec and end not in spec["final"]
    ):
        return False
    bag = set(events)
    if not bag.issuperset(spec.get("has", [])) or bag.intersection(spec.get("none", [])):
        return False
    if "any" in spec and bag.isdisjoint(spec["any"]):
        return False
    seq = tuple(spec.get("seq", []))
    return not seq or any(events[i:i+len(seq)] == seq for i in range(len(events)-len(seq)+1))


class Rules:
    """Tek bir sözcüğün kanonik adayları için salt okunur taslak süzgeç."""

    def __init__(self):
        self.rules = [r for r in read("kurallar.json")["rules"] if r["id"].startswith("K")]
        self.features = frozenset(f for r in self.rules for b in r["branches"] for f in b["requires"])
        self.controls = {}
        for group in ("yazim", "aday_eksigi"):
            for row in read("kontrol_" + group + ".json")["rows"]:
                address = row["position"]
                if address in self.controls:
                    raise ValueError("Kontrol grupları kesişiyor.")
                self.controls[address] = group

    def review(self, position, keys, evidence, *, unresolved=(), source="Ana TRAIN"):
        """Kanıtı dışarıdan ver. Bir işaretin yokluğu onun tersi anlamına gelmez.

        position arşivin tekil adresidir. Garantili dışlama için kaynak etiketi
        değişse de ayrılmış 55 adres yalnız kontrol olarak tutulur.
        unresolved doluysa bağlam, kök veya kapsam belirsizliği kararı durdurur.
        """
        if not isinstance(position, str) or not position.strip() or position != position.strip():
            raise ValueError("Adres gerekli.")
        if not isinstance(source, str) or not source.strip() or source != source.strip():
            raise ValueError("Veri kaynağı gerekli.")
        if isinstance(evidence, str) or isinstance(unresolved, str):
            raise ValueError("İşaretler ve belirsizlikler liste olmalı.")
        result = dict(position=position, source=source, status="abstain",
                      branches=[], compatible=[], reasons=[], applied=False)
        if position in self.controls:
            result.update(status="control_only", reasons=[self.controls[position]])
            return result
        if not isinstance(keys, (list, tuple)) or any(not isinstance(k, str) for k in keys):
            raise ValueError("Adaylar bir anahtar listesi olmalı.")
        if not keys:
            result.update(status="no_candidates", reasons=["G02"])
            return result
        fixes = sorted(set(unresolved))
        signals = set(evidence)
        unknown = signals - self.features
        if unknown:
            raise ValueError("Bilinmeyen işaretler " + ", ".join(sorted(unknown)))
        if fixes:
            result["reasons"] = fixes
            return result
        paths = {key: parse_key(key) for key in keys}
        remaining = set(paths)
        missing = []
        constrained = False
        for rule in self.rules:
            for i, branch in enumerate(rule["branches"], 1):
                if not signals.issuperset(branch["requires"]):
                    continue
                code = rule["id"] + "." + str(i)
                spec = branch["match"]
                compatible = [k for k, path in paths.items() if matches(path, spec)] if spec else []
                result["branches"].append(dict(code=code, reading=branch["interpretation"],
                                               relation_only=not spec, compatible=compatible))
                if spec:
                    constrained = True
                    if not compatible:
                        missing.append(code)
                    remaining.intersection_update(compatible)
        if missing:
            result.update(status="unsupported_reading", reasons=missing)
        elif not constrained:
            result["reasons"] = ["relation_only" if result["branches"] else "insufficient_evidence"]
        elif not remaining:
            result["reasons"] = ["conflicting_constraints"]
        else:
            result["compatible"] = [k for k in paths if k in remaining]
            if len(remaining) == 1:
                result["status"] = "draft_only"
            else:
                result["reasons"] = ["multiple_candidates"]
        return result
