"""P420. Kayıtlı çiftleri değerlendir, sonra arşivle karşılaştır."""
from collections import Counter

import json

from experiments.p418_tamlayan_tamlanan.bag import Word
from .hazirla import BASE, HERE, OLD, PREV, RUN, read, records, require
from .uyum import MODES, review

REASONS = {
    "bare_compound": "Yalın ad ile belirtisiz tamlama olasılığı",
    "infinitive_postposition": "Mastar, ilgeç ve belirtme hâlli nesne",
    "personal_subject": "Zamir ile fiilimside kişi uyumu",
    "competing_verbal_head": "Aynı tamlayana uyan iki baş",
}
NOTES = {"plausible": "Uygun", "misleading": "Yanıltıcı", "unresolved": "Belirsiz"}


def predict(path, tick):
    texts = {s["sid"]: s["words"] for s in read(BASE / "metinler.json")}
    cache = {r["raw"]: r for r in read(BASE / "onbellek.json")}
    original = {s["sid"]: s for s in records(OLD / "baglar.jsonl")}
    groups = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    excluded = set(groups["spelling"] + groups["no_native_path"])
    require(len(excluded) == 55, "Kontroller")
    with path.open("w", encoding="utf8", newline="\n") as f:
        for n, sentence in enumerate(records(RUN / "baglar.jsonl"), 1):
            sid = sentence["sid"]
            saved = original[sid]
            by_pair = {(e["owner"], e["head"]): e for e in saved["edges"]}
            words, index = {}, {}
            for i, raw in enumerate(texts[sid]):
                p = f"{sid}/{i}"
                index[p] = i
                require(p not in excluded, p)
                if p not in saved["aligned"] or p in saved["gaps"]:
                    continue
                row = cache.get(raw, {})
                if row.get("search_complete") is True and row.get("candidate_keys"):
                    words[i] = Word(p, raw, tuple(row["candidate_keys"]), True)
            output = []
            for e in sentence["edges"]:
                key = (e["owner"], e["head"])
                item = review(e, by_pair[key], by_pair, words, index)
                require(not item["evidence"] and item["applied"] is False, sid)
                output.append(item)
            f.write(json.dumps(dict(sid=sid, edges=output), ensure_ascii=False) + "\n")
            if n % 25 == 0 or n == len(texts):
                tick(f"Sözcük türü ve kişi uyumu · {n}/{len(texts)} cümle")


def compare(path):
    # Hedefler ve önceki değerlendirmeler yalnız bu aşamada kullanılır.
    data = list(records(path))
    edges = {(e["owner"], e["head"]): e for s in data for e in s["edges"]}
    prior = {(e["owner"], e["head"]): e for s in records(RUN / "baglar.jsonl") for e in s["edges"]}
    require(len(data) == 97 and len(edges) == sum(len(s["edges"]) for s in data) == 196
            and edges.keys() == prior.keys(), "Çift kapsamı")
    for pair, e in edges.items():
        previous = prior[pair]["modes"]["RF"]["state"]
        require(previous == e["modes"]["P419"]["state"], str(pair))
        valid = {"blocked"} if previous == "blocked" else {"hypothesis", "defer"}
        require(all(entry["state"] in valid for entry in e["modes"].values()), str(pair))
    refs = read(BASE / "karsilastirma.json")
    rows = []
    for old in read(RUN / "hedefler.json"):
        p = old["position"]
        candidates = [e for e in edges.values() if e["head"] == p]
        modes = {}
        for mode in MODES:
            live = [e for e in candidates if e["modes"][mode]["state"] == "hypothesis"]
            held = [e for e in candidates if e["modes"][mode]["state"] == "defer"]
            require(len(live) + len(held) <= 1, p)
            owners = [e["owner"] for e in live]
            state = ("hypothesis" if live else "defer" if held else "blocked" if candidates else "none")
            if mode == "P419":
                require(old["modes"]["RF"]["owners"] == owners and old["modes"]["RF"]["state"] == state, p)
            keys = prior[owners[0], p]["if_link"]["head"]["joint_compatible"] if live else []
            modes[mode] = dict(state=state, owners=owners,
                               reasons=held[0]["modes"][mode]["reasons"] if held else [],
                               exact=bool(owners) and owners == sorted(refs[p]["genitives"]),
                               key_retained=refs[p]["preferred_key"] in keys)
        rows.append(dict(position=p, raw=old["raw"], text=old["text"], token=old["token"],
                         previous_owners=refs[p]["genitives"], modes=modes, applied=False))
    require(len(rows) == 101 and {r["position"] for r in rows} == set(refs), "101 hedef")
    return rows, edges


def totals(rows, mode):
    results = [r["modes"][mode] for r in rows]
    counts = Counter(m["state"] for m in results)
    exact = sum(m["exact"] for m in results)
    return dict(count=len(results), hypotheses=counts["hypothesis"], exact=exact,
                mismatch=counts["hypothesis"] - exact, keys=sum(m["key_retained"] for m in results),
                deferred=counts["defer"], blocked=counts["blocked"], none=counts["none"])


def summarize(rows, edges, checks):
    audit = read(PREV / "kosu_incelemesi.json")
    watch = read(PREV / "preparation.json")["tracking"]
    goals = {(v["owner"], v["head"]) for v in audit["target_hypotheses"]}
    outside = {(v["owner"], v["head"]): v["agent_draft"] for v in audit["outside_hypotheses"]}
    baseline = {q for q, e in edges.items() if e["modes"]["P419"]["state"] == "hypothesis"}
    require(baseline == goals.union(outside) and len(goals) == 22 and len(outside) == 10, "Başlangıç")
    unique = {}
    for r in rows:
        prev = unique.setdefault((r["text"], r["token"]), r)
        for mode in MODES:
            require(prev["modes"][mode]["state"] == r["modes"][mode]["state"], "Metin tekrarı")
    require(len(unique) == 98, "Tekrarsız konum")
    modes = {}
    for mode in MODES:
        live = {q for q, e in edges.items() if e["modes"][mode]["state"] == "hypothesis"}
        require(live <= baseline, "Yeni ilişki")
        kept = {tag: sum(q in live for q, note in outside.items() if note == tag) for tag in NOTES}
        loss = [dict(owner=q[0], head=q[1], phrase=edges[q]["phrase"],
                     reasons=edges[q]["modes"][mode]["reasons"]) for q in sorted(goals - live)]
        modes[mode] = dict(targets=totals(rows, mode), unique=totals(list(unique.values()), mode),
                           all_hypotheses=len(live), retained=len(goals & live), lost=loss,
                           outside_kept=kept, prior5=sum(h in watch["prior"] for g, h in live),
                           extra_active=len(live.intersection(map(tuple, watch["extra"]))),
                           obligatory_active=sum(h in watch["obligatory_marker"] for g, h in live),
                           deferred_reasons=dict(Counter(k for e in edges.values()
                               if e["modes"][mode]["state"] == "defer" for k in e["modes"][mode]["reasons"])))
    controls = [dict(pair=list(pair), prior_note=tag, phrase=edges[pair]["phrase"],
                     modes=edges[pair]["modes"], next_head=edges[pair]["next_head"])
                for pair, tag in sorted(outside.items())]
    return dict(phase="P420", split="Ana TRAIN", source_run=RUN.name, modes=modes, outside=controls,
                checks=checks, sentences=97, pairs=len(edges), applied=False, agent_draft=True,
                independent_evaluation=False, production_changed=False, sealed_test_used=False,
                training_applied=False, new_selector_errors_counted=0, source_changes=0)


def report(summary):
    modes = summary["modes"]
    lines = ["# P420 · Tamlayanın türü ve fiilimsinin kişi uyumu", "",
             "Ana TRAIN · P419’daki 196 çift · 101 hedef · 10 hedef dışı varsayım", "",
             "T sözcük türünü, K aynı tamlayanın kişi uyumunu, TK ikisini ve zamir etkileşimini denetler. "
             "Aşağıdaki sayılar koşullu varsayımları gösterir. Otomatik seçim yapılmadı.", "",
             "| Görünüm | Korunan 22 | Anahtarı kalan | Askıda | Uyuşmazlık | 98 hedefte kalan | Tüm çiftlerde kalan |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for mode, v in modes.items():
        t = v["targets"]
        lines.append(f"| {mode} | {v['retained']} | {t['keys']} | {t['deferred']} | {t['mismatch']} | "
                     f"{v['unique']['hypotheses']} | {v['all_hypotheses']} |")
    lines += ["", "## Kontroller", "",
              "Önceki inceleme notlarına göre **varsayım olarak kalan** ilişki sayıları. "
              "Yanıltıcı ve belirsiz gruplarda düşük sayı, uygun grupta yüksek sayı izlenir.", "",
              "| Görünüm | Yanıltıcı / 3 | Belirsiz / 1 | Uygun / 6 | Eski / 5 | Fazla / 12 | Fiilimsi / 4 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for mode, v in modes.items():
        c = v["outside_kept"]
        lines.append(f"| {mode} | {c['misleading']} | {c['unresolved']} | {c['plausible']} | "
                     f"{v['prior5']} | {v['extra_active']} | {v['obligatory_active']} |")
    lines += ["", "## Hedef dışındaki on ilişki", "",
              "V varsayımın sürdüğünü, A askıya alındığını gösterir. Aynı disk cümlesi iki ayrı adrestedir.", "",
              "| Adres | Öbek | P419 notu | T | K | TK | Birlikte değerlendirme |",
              "|---|---|---|---|---|---|---|"]
    for r in summary["outside"]:
        marks = ["V" if r["modes"][m]["state"] == "hypothesis" else "A" for m in MODES[1:]]
        why = ", ".join(REASONS[k] for k in r["modes"]["TK"]["reasons"]) or "—"
        lines.append(f"| {r['pair'][1]} | {r['phrase']} | {NOTES[r['prior_note']]} | "
                     + " | ".join(marks) + f" | {why} |")
    lines += ["", "## 22 eşleşmeden askıya alınanlar", ""]
    for mode in MODES[1:]:
        lost = modes[mode]["lost"]
        if not lost:
            lines.append(f"- {mode} görünümünde kayıp yok.")
        for v in lost:
            labels = ", ".join(REASONS[k] for k in v["reasons"])
            lines.append(f"- {mode} · {v['head']} · {v['phrase']} · {labels}")
    lines += ["", "Askıya alma doğru başı bulduğumuz anlamına gelmez. Fiilimsi adayları inceleme için kaydedildi. "
              "Önceki taslaklar aynı geliştirme arşivinden geliyor. P21, A2/A3 ve etiketler değişmedi. Kapalı TEST kullanılmadı.", "",
              "[Çiftler ve adaylar](baglar.jsonl) · [Hedefler](hedefler.json) · [Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
