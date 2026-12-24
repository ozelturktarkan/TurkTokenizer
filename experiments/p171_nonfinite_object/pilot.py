"""Read sealed TRAIN records, apply the diagnostic without labels, then tabulate."""
from collections import Counter, defaultdict
from pathlib import Path

from experiments.p169_poss_acc_evidence.rules import pairs
from experiments.p170_local_genitive.pilot import P162, ROOT, read_json, records, uid
from experiments.p171_nonfinite_object.rule import inspect, object_frames

BASE = Path(__file__).resolve().parent
P170 = ROOT / "experiments/p170_local_genitive/runs/20261128T070003862589Z"
FRAMES = ROOT / "upstream/base/registry/valency-frames-v0.1.json"
# Exact target identities. These annotations are only used after the rule has returned.
SUSPECT = {
    ("3.169.18", 40): ("sınırları", "poss"),
    ("3.143.76", 40): ("talebi", "poss"),
    ("3.272.19", 16): ("gündemi", "acc"),
    ("3.56.22", 8): ("bakanı", "acc"),
}


def compare(prior, cache, transitive):
    pending = defaultdict(list)
    for row in prior:
        pending[uid(row)].append(row)
    result = []
    for item in cache:
        old_rows = pending.pop(uid(item), [])
        if not old_rows:
            continue
        words, index, keys = item["words"], item["index"], item["context_keys"]
        if (len(words) != len(keys) or set(keys[index]) != set(item["keys"]) or
            {(p["poss"], p["acc"]) for p in pairs(keys[index])} !=
            {(r["poss"], r["acc"]) for r in old_rows}):
            raise ValueError(f"Farklı aday çifti: {uid(item)}")
        for row in old_rows:
            if row["words"] != words or row["index"] != index or row["document"] != item["document"]:
                raise ValueError(f"P162 ve P170 kaydı uyuşmuyor: {uid(item)}")
            pair = {side: row[side] for side in ("poss", "acc")}
            signal = inspect(words, index, keys, pair, transitive)
            if signal["link_class"] != row["link"]["class"]:
                raise ValueError(f"Sol aday kümesi değişmiş: {uid(row)}")
            suspect = SUSPECT.get(uid(row))
            side = row["reference_side"]
            expected_side = next((s for s in pair if pair[s] == item["gold_key"]), "outside")
            if row["reference_key"] != item["gold_key"] or side != expected_side:
                raise ValueError(f"Kaynak referansı uyuşmuyor: {uid(row)}")
            if suspect and (suspect[0] != row["target_word"] or side not in ("poss", "acc")):
                raise ValueError(f"Şüpheli hedef kimliği değişmiş: {uid(row)}")
            group = "suspect" if suspect else ("outside" if side == "outside" else "main")
            result.append({"id": row["id"], "unit": row["unit"], "document": row["document"],
                           "words": words, "index": index, "left": row["left_word"], "target": words[index],
                           **pair, **signal, "reference_side": side, "reference_key": row["reference_key"],
                           "group": group, "review_reading": suspect[1] if suspect else None,
                           "previously_reviewed": row["link"]["class"] == "possible_genitive",
                           "p170_poss": row["preferred"] == pair["poss"]})
    if pending:
        raise ValueError("P162 önbelleğinde eksik P170 hedefi")
    return result


def counts(rows):
    tally = Counter()
    for r in rows:
        tally["pairs"] += 1
        tally["p170_poss"] += r["p170_poss"]
        tally["before"] += r["local_bonus_before"]
        tally["after"] += r["local_bonus_after"]
        tally["withheld"] += r["withheld"]
        if r["reference_side"] in ("acc", "poss"):
            for stage in ("before", "after"):
                tally[stage + "_" + r["reference_side"]] += r["local_bonus_" + stage]
            tally["withheld_" + r["reference_side"]] += r["withheld"]
    return {k: tally[k] for k in ("pairs", "p170_poss", "before", "after", "withheld",
            "before_acc", "after_acc", "before_poss", "after_poss", "withheld_acc", "withheld_poss")}


def evaluate(tick):
    frames = object_frames(read_json(FRAMES))
    parent = read_json(P170 / "result.json")
    by_role, stats = {}, {}
    for role, name in (("train", "train"), ("heldout", "validation")):
        tick("read_" + role)
        rows = compare(records(P170 / (role + "-pairs.jsonl.gz")),
                       records(P162 / (name + "-id-choices.jsonl.gz")), frames)
        expected = parent["roles"][role]
        if (len(rows) != expected["pairs"] or
            sum(r["reference_side"] == "outside" for r in rows) != expected["outside_pair"]):
            raise ValueError("P170 paydası değişmiş")
        main = [r for r in rows if r["group"] == "main"]
        stats[role] = {g: counts([r for r in rows if r["group"] == g])
                       for g in ("main", "suspect", "outside")}
        stats[role]["main_outside_review"] = counts([r for r in main if not r["previously_reviewed"]])
        by_role[role] = rows
    if ({r["document"] for r in by_role["train"]} & {r["document"] for r in by_role["heldout"]}):
        raise ValueError("Belge ayrımı bozulmuş")
    all_rows = [r for rows in by_role.values() for r in rows]
    suspect_ids = [uid(r) for r in all_rows if r["group"] == "suspect"]
    if len(suspect_ids) != 4 or set(suspect_ids) != SUSPECT.keys():
        raise ValueError("Dört şüpheli referans ayrılamadı")
    if sum(r["previously_reviewed"] for r in all_rows) != 18:
        raise ValueError("İncelenmiş 18 çift kaydıyla uyuşmuyor")
    return stats, by_role


def render(stats, by_role):
    lines = ["# P171 fiilimsi ve nesne bağı", "",
             "Sayılar, TRAIN kaynak etiketleriyle karşılaştırılan yerel iyelik desteğini gösterir. "
             "Kaldırılan destek hedefte belirtme seçmez. Modelin ilk aday seçimi veya A2 kabul başarımı ölçülmedi.", "",
             "| Ana ölçüm | TRAIN | Ayrı TRAIN belgeleri |", "|---|---:|---:|"]
    for key, label in (("pairs", "Ana payda"), ("p170_poss", "P170'in iyelik önerisi"),
                       ("before", "Olası tamlayanla varsayımsal iyelik desteği"),
                       ("after", "Fiilimsi denetiminden sonra kalan destek"),
                       ("withheld_acc", "Referansı belirtme olanlarda kaldırılan destek"),
                       ("withheld_poss", "Referansı iyelik olanlarda kaybedilen destek")):
        lines.append(f"| {label} | {stats['train']['main'][key]} | {stats['heldout']['main'][key]} |")
    lines += ["", "| Ayrı döküm | TRAIN | Ayrı TRAIN belgeleri |", "|---|---:|---:|"]
    for group, label in (("main_outside_review", "Önceden incelenen 18 kayıt dışındaki ana çiftler"),
                         ("suspect", "Şüpheli referanslar"), ("outside", "Çift dışı referanslar")):
        for key, sub in (("pairs", "çift"), ("withheld", "veto")):
            lines.append(f"| {label} · {sub} | {stats['train'][group][key]} | {stats['heldout'][group][key]} |")
    lines += ["", "## Önceden incelenen kayıtlar", "",
              "| Bölüm | Kimlik · birim | Tamlayan adayı → hedef | Grup | Kaynak | Yerel iyelik desteği | Fiilimsi |",
              "|---|---|---|---|---|---|---|"]
    for role, rows in by_role.items():
        for r in rows:
            if not r["previously_reviewed"]:
                continue
            verbs = ", ".join(sorted({r["words"][w["predicate_index"]] for w in r["witnesses"]})) or "—"
            lines.append(f"| {role} | {r['id']} · {r['unit']} | {r['left']} → {r['target']} | "
                         f"{r['group']} | {r['reference_side']} | {r['local_bonus_before']} → "
                         f"{r['local_bonus_after']} | {verbs} |")
    lines += ["", "Ana sayımlar bilinen dört şüpheli hedefi ve çift dışı yolları hariç tutar. "
              "İncelenen örnekler tasarımda görüldü. Ayrı belge sütunu da TRAIN içi geliştirme verisidir. "
              "Tam aday zincirleri ve iki bağın konumları koşunun pairs.jsonl dosyasındadır."]
    return "\n".join(lines) + "\n"
