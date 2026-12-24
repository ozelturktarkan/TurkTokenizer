"""Türkçe koşu raporu. Ölçülen işaret ile doğru bağı ayrı tut."""
from .baglam import MODES


GROUPS = {"target": "P420 · önceki hedef", "plausible": "P420 · uygun varsayım",
          "misleading": "P420 · yanıltıcı", "unresolved": "P420 · belirsiz",
          "blocked": "P420 · önceki engel", "positive": "P421 · beklenen",
          "negative": "P421 · yanıltıcı"}
STATE = {"hypothesis": "varsayım", "defer": "askıda", "blocked": "engelli"}


def signal(info):
    if not info:
        return "yerel tetik yok"
    if info["signal"] == "unknown":
        return "incelenemedi"
    if info["parallel"]:
        return "paralel + ek değişimi" if info["parallel"]["shift"] else "paralel"
    if info["chain"]:
        return "yalnız ad zinciri"
    return "çekimli fiil" if info["finite"] else "ek işaret yok"


def report(summary, rows):
    targets = rows["tracked"]
    a, = [r for r in targets if r["source"] == "P421" and r["sid"] == "A"]
    other, = [r for r in targets if r["source"] == "P420" and r["owner"] == "2.1.2004/10"
              and r["head"] == "2.1.2004/11"]
    lines = ["# P422 · Belirtisiz tamlama için ek bağlam", ""]
    for r in (a, other):
        lines.append(f"- **{r['phrase']}** için {signal(r['info'])}. " +
                     " · ".join(f"{m} {STATE[r['modes'][m]]}" for m in MODES))
    lines += ["", "Varsayım, yalnızca bağın incelemeye açık kaldığını gösterir. "
              "Her iki sözcük çiftinde de yerel belirsizlik sürüyor. Hiçbir seçim uygulanmadı.",
              "", "## Önceki ilişkiler", "",
              "Her hücrede sırasıyla varsayım / askıda / engelli sayıları var. "
              "P420 kayıtları ve P421 kurma metinleri ayrı tutuldu.", "",
              "| Grup | TK | U | Z | ZE | ZED |", "|---|---|---|---|---|---|"]
    for group, title in GROUPS.items():
        cells = []
        for mode in MODES:
            c = summary["modes"][mode]["groups"][group]
            cells.append(f"{c['hypothesis']} / {c['defer']} / {c['blocked']}")
        lines.append("| " + " | ".join([title]+cells) + " |")
    lines += ["", "TK eski kararı korur. U yalın adı uyarı sayar. Z sağda ad zinciri arar. "
              "ZE ayrıca paralel öbek, ZED ise ilk ara adda yalın biçimden iyelikli biçime geçiş arar.",
              "", "## Denetim bağları", "", "| Konum | Öbek | İşaret | TK | U | Z | ZE | ZED |",
              "|---|---|---|---|---|---|---|---|"]
    for r in targets:
        if r["source"] == "P421" or r["info"] is not None:
            cells = [r["owner"]+" → "+r["head"], r["phrase"], signal(r["info"])]
            lines.append("| " + " | ".join(cells+[STATE[r["modes"][m]] for m in MODES]) + " |")
    lines += ["", "## Yalnız bağlam algılayıcısı", "",
              "Bu beş örnekte P418–P420 bağı kurulmadı. Evet, ilgili işaretin bulunduğunu gösterir. "
              "X’te belirtisiz, Y ve W’de belirtili tamlama okuması amaçlandı.", "",
              "| Kaynak | Kesit | İşaret | Z | ZE | ZED |", "|---|---|---|---|---|---|"]
    for r in rows["probes"]:
        v = r["info"]
        if not v or v["signal"] == "unknown":
            marks = ["?"]*3
        else:
            p = v["parallel"]
            marks = ["evet" if item else "hayır" for item in (v["chain"], p, p and p["shift"])]
        cells = [r["source"]+" "+r["sid"], " ".join(r["words"]), signal(v)]
        lines.append("| " + " | ".join(cells+marks) + " |")
    lines += ["", "## Eşleşen adaylar", ""]
    for r in [a, other, *rows["probes"]]:
        v = r["info"]
        if v and v["parallel"]:
            p = v["parallel"]
            text = " · ".join(r["words"][w["left"]]+" ↔ "+r["words"][w["right"]] for w in p["pairs"])
            lines.append(f"- {r['sid']} · {text}")
    lines += ["", "## Yorum sınırı", "",
              "A ile X aynı fiili paylaşır. W’deki iki nesne ayrı bir öbek kurabilir. "
              "W ile kısa TRAIN örneği aynı işareti veriyorsa yalnız paralellik yeterli olmaz. "
              "Tek sözcüklü devamda ara ad değişimi gözlenemez. Ek işaretin yokluğu ilgi ekini kanıtlamaz.",
              "", f"{len(summary['checks'])} yapısal sınama geçti. Üç yazım ve 52 aday eksikliği ayrı tutuldu. "
              "Geliştirme gözlemi ve ajan taslağıdır. Bağımsız başarı ölçülmedi. P21 ve modeller değişmedi.",
              "", "[Bağ izleri](baglar.jsonl) · [İnceleme](hedefler.json) · [Sayımlar](result.json) · "
              "[Makbuz](receipt.json)", ""]
    return "\n".join(lines)
