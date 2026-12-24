from collections import Counter
from pathlib import Path

from experiments.p180_bulk_admission.run import sig
from experiments.p198_input_lm.data import DEV_PLAN, TRAIN, read, records
from experiments.p208_context_signals.lexicon import fingerprint, lower
from morphology_p21 import make_path, source_path


BASE = Path(__file__).resolve().parent
TAG = "+Noun+Prop+Noun+A3sg+Pnon+Nom"


def correction(raw, gold):
    lemma, _, tags = gold.partition("+")
    if not raw.isalpha() or lower(raw) != lower(lemma) or "+" + tags != TAG:
        return None
    old = source_path(gold)
    new = source_path(lemma + "+Noun+Prop+A3sg+Pnon+Nom")
    if (old["events"] != [["UNSUPPORTED:Noun", "-"]]
            or new["key"] != make_path(raw, "PROPN", [], "PROPN")["key"]):
        raise ValueError("Kaynak yolu tek bir Noun düzeltmesiyle eşleşmiyor")
    return old["key"], new["key"]


def load_panel():
    groups = read(BASE / "panel.json")
    positions = {line: group for group, lines in groups.items() for line in lines}
    if len(positions) != sum(map(len, groups.values())):
        raise ValueError("Panelde yinelenen kaynak satırı")
    plan = read(DEV_PLAN)
    held = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    held_text = set(plan["context_by_id"].values())
    found = []
    for sentence in records(TRAIN):
        tokens = sentence["tokens"]
        targets = [(i, t) for i, t in enumerate(tokens) if t["source_line"] in positions]
        if not targets:
            continue
        words = [t["raw"] for t in tokens]
        text = " ".join(words)
        doc = sentence["document"]
        if doc in held or sig(text) in held_text:
            raise ValueError("TRAIN belge veya içerik ayrımı bozuldu")
        for i, t in targets:
            line, raw, gold = t["source_line"], t["raw"], t["gold"]
            group = positions[line]
            if t["quality_status"] != "ORIGINAL" or gold != t["original_gold"] or "+Noun+Prop+Noun+" not in gold:
                raise ValueError(f"Özgün etiket değişti ({line})")
            keys = correction(raw, gold)
            if group == "target" and (not keys or doc == "3.12"):
                raise ValueError(f"Yalın hedef tanımı uyuşmuyor ({line})")
            start = sum(len(w) + 1 for w in words[:i])
            found.append(dict(line=line, group=group, document=doc, sentence=sentence["id"], text=text,
                              mark=fingerprint(text), start=start, end=start+len(raw), raw=raw, gold=gold,
                              original_key=source_path(gold)["key"], corrected_key=keys[1] if keys else None))
    if Counter(r["line"] for r in found) != Counter(positions.keys()):
        raise ValueError("TRAIN panelindeki konumlar değişti")
    targets = [r for r in found if r["group"] == "target"]
    if (len(targets), len({r["document"] for r in targets}), len({r["raw"] for r in targets})) != (76, 33, 43):
        raise ValueError("P221 önceki 76 geçişi yeniden oluşturamadı")
    return found
