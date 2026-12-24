"""P423 Türkçe koşu özeti."""
PERSON = {"AGR_1_SING": "1. tekil", "AGR_2_SING": "2. tekil", "AGR_3_SING": "3. tekil",
          "AGR_1_PLUR": "1. çoğul", "AGR_2_PLUR": "2. çoğul", "AGR_3_PLUR": "3. çoğul"}
JOINT = {"split_weaker": "özne yorumu zayıflıyor", "split_possible": "özne olabilir",
         "unknown": "ayrım yok"}
AGR = {"possible": "uyumlu", "conflict": "uyumsuz", "unknown": "belirsiz"}
REASON = {"scope": "kapsam dışı", "unavailable": "aday veya hizalama eksik",
          "boundary": "sınır", "cut": "kesit bitti", "nonfinite_or_mixed": "ortak çekim yok",
          "conflicting": "kişi çelişkisi", "consensus": "ortak kişi"}


def report(summary, rows):
    signals = summary["observations"]
    changes = len(summary["changed"])
    lines = ["# P423 · Öbek sınırı ve yüklem kişisi", ""]
    for label, name in [("2.1.3367", "Kısa TRAIN"), ("T+", "TRAIN · isterseniz"),
                        ("W", "Kurma · engelliyor")]:
        s = signals[label]
        lines.append(f"- **{name}** · {PERSON.get(s['person'], REASON[s['reason']])} · {JOINT[s['EK']]}")
    lines += ["", f"Önceki 201 bağın {changes} tanesinde ZED’e göre deneme kararı değişti. "
              "11 ek kesit bağ sayımına alınmadı. Hiçbir seçim uygulanmadı.", "",
              "## İlk öbek ayrı bir özne olabilir mi?", "",
              "E, belirtme hâlinde biten iki paralel öbeğin ortak tanığıdır. K, tekil ad öbeği ile "
              "yüklemin kişi uyumudur. EK iki işareti birleştirir. Uyum, özne olasılığını açık bırakır. "
              "Uyumsuzluk tek başına belirtisiz tamlamayı kanıtlamaz.", "",
              "| Kayıt | E | İncelenen devam | Kişi | K | EK |", "|---|---|---|---|---|---|"]
    records = {r["sid"]: r for r in rows["tracked"] + rows["probes"] if r["observation"]}
    order = ("2.1.3367", "T+", "T3", "W", "F3", "F2", "TEK", "GEN", "Y", "1.15.172", "A", "X", "2.1.2004")
    for label in order:
        s = signals[label]
        pred = records[label]["observation"]["predicate"]
        tail = " ".join(p["raw"] for p in pred["paths"]) or "—"
        cells = [label, {True: "var", False: "yok", None: "?"}[s["E"]], tail,
                 PERSON.get(s["person"], REASON[s["reason"]]), AGR[s["K"]], JOINT[s["EK"]]]
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "## İki olası öbek sınırı", "",
              "İlk satırda özne ayrı, ikinci satırda ilk adlar nesnenin içinde düşünülüyor. "
              "Köşeli ayraçlar yalnızca iki okuma olasılığını gösteriyor.", ""]
    for label in ("T+", "W"):
        record = records[label]
        spans = record["observation"]["spans"]
        if "second" in spans:
            words = record["words"]
            cut, end = spans["initial"][1], spans["second"][1]
            left, right, tail = (" ".join(part) for part in (words[:cut], words[cut:end], words[end:]))
            lines += [f"**{label}**", "", f"- `[{left}] [{right}] {tail}`",
                      f"- `[{left} {right}] {tail}`", ""]
    lines += ["## Karşılaştırmalar", ""]
    for pair in summary["comparisons"]:
        a, b = pair["first"], pair["second"]
        difference = "ayrıştı" if "EK" in pair["differences"] else "aynı kaldı"
        lines.append(f"- {a} ve {b} için birleşik işaret {difference}.")
    lines += ["", "T+ ve T3 yalnız son sözcükteki kişi bakımından karşılaştırılır. "
              "F3 ve F2’de kip de değişir. F2 ile TEK paralel öbeğin katkısını gösterir. "
              "A ve X aynı fiille biter. Kısa TRAIN ile T+ aynı kaydın iki görünümüdür.",
              "", "## Ek kesitler", ""]
    for r in rows["probes"]:
        lines.append(f"- {r['sid']} · {r['source']} · " + " ".join(r["words"]))
    lines += ["", "## Kayıtlı 201 bağ", "",
              "Sıra varsayım / askıda / engelli. P422 ZED temel alındı. Yalnız iki eski bağ yeniden "
              "gözlenebilir. Diğer 199 bağın kararı korunur.", "",
              "| Grup | ZED | ZED ve EK |", "|---|---|---|"]
    names = {"target": "Eski hedef", "plausible": "Uygun varsayım", "misleading": "Yanıltıcı",
             "unresolved": "Belirsiz", "blocked": "Engelli", "positive": "P421 beklenen",
             "negative": "P421 yanıltıcı"}
    for group, name in names.items():
        counts = summary["groups"][group]
        cells = [" / ".join(str(counts[m].get(s, 0)) for s in ("hypothesis", "defer", "blocked"))
                 for m in ("ZED", "shadow")]
        lines.append("| " + " | ".join([name]+cells) + " |")
    lines += ["", f"{len(summary['checks'])} yapısal sınama geçti. Ajan taslağı ve geliştirme gözlemidir. "
              "Genel doğruluk ölçülmedi. Üç yazım ve 52 aday eksikliği ayrı kaldı.",
              "", "[Bağlar](baglar.jsonl) · [Kesitler](hedefler.json) · [Sayımlar](result.json) · "
              "[Makbuz](receipt.json)", ""]
    return "\n".join(lines)
