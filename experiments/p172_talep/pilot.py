"""Evaluate paired diagnostic vetoes, with source judgments applied after scoring."""
from collections import Counter, defaultdict
from itertools import chain
from experiments.p170_local_genitive.pilot import read_json, uid
from experiments.p171_nonfinite_object.pilot import FRAMES
from experiments.p171_nonfinite_object.rule import object_frames
from experiments.p172_talep.inputs import DESIGN, GUARD, other_cases, previous_cases
from experiments.p172_talep.rules import ARMS, compare


def measure(rows, frames):
    evidence = []
    for row in rows:
        case = dict(row)
        keys = case.pop("keys")
        result = compare(case["words"], case["index"], keys, case["pair"], frames)
        arms = result["arms"]
        base = arms["P171"]
        if ("prior_withheld" in case and
            (base["withheld"] != case["prior_withheld"] or result["bonus_before"] != case["prior_bonus"])):
            raise ValueError("P171 başlangıcı farklı: " + case["id"])
        if "prior_witnesses" in case and base["witnesses"] != case.pop("prior_witnesses"):
            raise ValueError("P171 tam yol kanıtı farklı: " + case["id"])
        for name, arm in arms.items():
            if base["withheld"] and not arm["withheld"]:
                raise ValueError(f"P171 vetosu kayboldu: {case['id']}/{name}")
            triple = case.get("source_triple")
            if triple:
                arm["source_triple_match"] = any(all(w[k] == v for k, v in triple.items())
                                                 for w in arm["witnesses"])
        if any(arms[name]["withheld"] and not arms["birlikte"]["withheld"]
               for name in ("cerceve", "baglac")):
            raise ValueError("Birlikte koşulu tek koşulun kanıtını kaybetti: " + case["id"])
        evidence.append({**case, **result})
    return evidence


def evaluate(tick):
    frames = object_frames(read_json(FRAMES))
    tick("P171_kayitlari_ve_TRAIN_karsi_ornekleri")
    rows = measure(chain(previous_cases(), other_cases()), frames)
    counts = Counter(r["group"] for r in rows)
    if counts != {"prior_main":213, "prior_suspect":4, "prior_outside":76, "clean":7,
                  "supplement":2, "attachment_control":15, "near":1, "near_suspect":3}:
        raise ValueError(f"Kayıt paydası değişmiş: {counts}")
    seen = set()
    for r in rows:
        ident = (r["group"], r["split"], *uid(r), r["pair"]["poss"], r["pair"]["acc"])
        if ident in seen:
            raise ValueError(f"Çift yinelenmiş: {ident}")
        seen.add(ident)
    focus, = [r for r in rows if r["group"] == "clean" and uid(r) == DESIGN]
    guard, = [r for r in rows if r["group"] == "clean" and uid(r) == GUARD]
    if not all(arm["source_triple_match"] for arm in guard["arms"].values()):
        raise ValueError("Yıldırım örneğindeki özne, nesne ve fiilimsi yolları korunmadı")
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"], r["split"]].append(r)
    summary = []
    for (group, split), entries in groups.items():
        for arm in ARMS:
            changed = [r for r in entries if r["arms"][arm]["withheld"] and not r["arms"]["P171"]["withheld"]]
            summary.append({"group": group, "split": split, "arm": arm, "n": len(entries),
                            "before": sum(r["bonus_before"] for r in entries),
                            "withheld": sum(r["arms"][arm]["withheld"] for r in entries),
                            "new": len(changed), "new_acc": sum(r["side"] == "acc" for r in changed),
                            "new_poss": sum(r["side"] == "poss" for r in changed),
                            "new_outside": sum(r["side"] == "outside" for r in changed)})
    return rows, {"focus": focus, "guard": guard, "summary": summary}


def render(result):
    focus, guard = result["focus"], result["guard"]
    lines = ["# P172 · Arzın talebi karşılayamaması", "",
             "| Koşul | Arz örneğinde iyelik desteği | Yıldırım örneğinde üç yol eşleşti |",
             "|---|---:|---|"]
    for name in ARMS:
        lines.append(f"| {name} | {focus['bonus_before']} → {focus['arms'][name]['bonus_after']} | "
                     f"{'evet' if guard['arms'][name]['source_triple_match'] else 'hayır'} |")
    lines.extend(["", "## Arz örneğinin fiilimsi yolları", "",
                  f"Ayrı da/de için yalnızca bağlaç okuması var: {focus['unambiguous_particle']}."])
    for c in focus["predicate_checks"]:
        lines.extend(["", f"- `{c['key']}` için çerçeve {int(c['old_frame'])} → {int(c['new_frame'])}. "
                      f"P171 son ek koşulu {int(c['original_ending_ok'])}. Rakip yollar {len(c['competing_keys'])}."])
        lines.extend(f"  - `{k}`" for k in c["competing_keys"])
    lines.extend(["", "## Kaynak kayıtları", "",
                  "| Grup | Bölüm | Koşul | Çift | Başlangıç desteği | Veto | Yeni veto: belirtme / iyelik / çift dışı |",
                  "|---|---|---|---:|---:|---:|---|"])
    for s in result["summary"]:
        lines.append(f"| {s['group']} | {s['split']} | {s['arm']} | {s['n']} | {s['before']} | {s['withheld']} | "
                     f"{s['new_acc']} / {s['new_poss']} / {s['new_outside']} |")
    lines.extend(["", "Yeni veto sütunları P171 ile eşlenmiştir. Ana P171 grubu prior_main, eski dört şüpheli "
                  "referans prior_suspect, çift dışı yollar prior_outside grubundadır. clean yedi incelenmiş pozitifi "
                  "ve tasarım örneğini içerir. supplement iki ek okumayı, attachment_control on beş bağlanma "
                  "karşı örneğini, near ve near_suspect dört yeni yakın örneği gösterir. Gruplar ayrı yorumlanır.",
                  "", "## Hedefe yakın doğal karşı örnekler", "",
                  "| İfade | Kaynak | P171 | Çerçeve | Bağlaç | Birlikte |", "|---|---|---:|---:|---:|---:|"])
    for r in result["near_controls"]:
        votes = " | ".join(str(r["arms"][a]["bonus_after"]) for a in ARMS)
        lines.append(f"| {r['note']} | {r['side']} | {votes} |")
    lines.extend(["", f"{len(result['fixtures'])} yapay kontrol ayrıca doğrulandı. Her doğal çift ve dört koşulun "
                  "tam yolları evidence.jsonl içindedir. Puan yalnızca varsayımsal yerel iyelik desteğidir."])
    return "\n".join(lines) + "\n"
