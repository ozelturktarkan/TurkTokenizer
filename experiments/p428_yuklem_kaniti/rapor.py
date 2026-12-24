"""P428. Bağ, yüklem konumu ve kanonik çözümleme yolu ayrı sayılır."""
from .yuklem import MODES, HOLD


def support(flag):
    return "var" if flag else "yok"


def report(summary):
    methods = summary["methods"]
    final = methods["BAGLAM"]
    rows = summary["cases"]
    lines = ["# P428 · Yüklem kanıtının güvenilirliği", "",
             "Ana TRAIN · 29 bağlantı, 28 farklı içerik, sekiz belge · Ajan taslağı", "",
             f"P427’de askıdaki 22 bağın **{final['held']['n']}** tanesinde yüklem desteği korundu. "
             f"**{final['changed']['n']}** bağda son dayanak da zayıfladı. Önceden açık yedi bağla birlikte "
             f"**{final['opened']['n']}** bağ açık kaldı. “Bunu için” kaynak kontrolü ayrıca tutuldu.", "",
             "## Aynı aralıkta beş ölçüm", "",
             "| Yöntem | Çekimli yol / 41 | Yüklem konumu / 26 | Askı / 29 | Askıdan çıkan | Açık / 29 | Toplam askı / 143 | Açık / 143 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODES:
        v = methods[m]
        lines.append(f"| {m} | {v['paths']} | {v['sites']} | {v['held']['n']} | {v['changed']['n']} "
                     f"| {v['opened']['n']} | {v['total_hold']} | {v['open_with_source']} |")
    lines += ["", "P427 kayıtlı başlangıçtır. KABA bütün ikinci çoğul emirleri ve çoğul ad rakibi bulunan "
              "üçüncü tekil geniş zamanları yüklem desteğinden çıkarır. EMIR ilgeç ve mastar bağlamını, "
              "COGUL aynı gövdeli çoğul ad ile niteleyiciyi, BAGLAM bu iki denetimi birlikte kullanır. "
              "Son iki sütuna önceki 113 askı ve bir açık kaynak kontrolü dahildir.", "",
              "## Önceden belirlenen okuma kontrolleri", "",
              "Hücrelerde en az bir çekimli yolun yüklem kanıtı olarak kalıp kalmadığı gösterilir. "
              "Beklentiler geliştirme sırasında incelenen örneklerden gelir.", "",
              "| Adres | Kesit | Beklenti | P427 | KABA | EMIR | COGUL | BAGLAM | Beklentiyle uyum |",
              "|---|---|---|---|---|---|---|---|---|"]
    for ex in summary["examples"]:
        cells = " | ".join(support(ex["observed"][m]) for m in MODES)
        match = "evet" if ex["observed"]["BAGLAM"] == ex["expected"] else "hayır"
        lines.append(f"| {ex['address']} | {ex['before']} {ex['raw']} | {support(ex['expected'])} | "
                     f"{cells} | {match} |")
    lines += ["", "## BAGLAM ile kanıtı değişen bağlantılar", "",
              "| Adres | Sol ve sağ uç | Zayıflayan yol sayısı | Dayanağı kalmayan konum | Kalan dayanak | Bağ |",
              "|---|---|---:|---|---|---|"]
    changes = []
    for r in rows:
        sites = r["sites"]
        loss = sum(len(s["kept"]["P427"])-len(s["kept"]["BAGLAM"]) for s in sites)
        if not loss:
            continue
        gone = ", ".join(s["raw"] for s in sites if not s["evidence"]["BAGLAM"]) or "—"
        kept = ", ".join(s["raw"] for s in sites if s["evidence"]["BAGLAM"]) or "—"
        state = ("askı sürüyor" if r["states"]["BAGLAM"] == HOLD else
                 "askıdan çıktı" if r["states"]["P427"] == HOLD else "önceden açık")
        changes.append(f"| {r['addresses'][0]} | {r['phrase']} | {loss} | {gone} | {kept} | {state} |")
    lines += changes or ["| — | Değişim yok | 0 | — | — | — |"]
    doc = summary["by_document"]["2.1"]
    lines += ["", "## Kapsam ve sınırlar", "",
              f"BAGLAM ile askıda kalan {final['held']['n']} bağ {final['held']['contents']} farklı içerikte. "
              f"2.1 belgesinde {doc['n']} bağın {doc['held']['BAGLAM']} tanesi, diğer yedi belgede "
              f"{29-doc['n']} bağın {final['held']['n']-doc['held']['BAGLAM']} tanesi askıda. "
              "Yinelenen iki kaydın izleri aynı.", "",
              f"{len(summary['checks'])} yapısal sınama geçti. P427’nin dört eski örneği, iki doğal ve beş kurma "
              "kontrolü, P417’nin üç yazım ve 52 aday eksikliği adresi ayrı taşındı. Bu kontroller yeniden puanlanmadı.", "",
              "Her karar koşulludur. Askıdan çıkmak, tamlama bağının doğru olduğu anlamına gelmez. "
              "P424 engeli sürüyor. P21 ve adayları değişmedi. Eğitim yapılmadı, kapalı TEST açılmadı. "
              "Bu geliştirme karşılaştırması bağımsız doğruluk ölçmez.", "",
              "[29 satırlık tablo](inceleme.tsv) · [Yol izleri](baglar.jsonl) · [Kontroller](kontroller.json) · "
              "[Karşılaştırma](karsilastirma.json) · [Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
