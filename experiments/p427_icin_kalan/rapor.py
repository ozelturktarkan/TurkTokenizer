"""İnsan tarafından okunabilir P427 koşu özeti."""
from .baglam import MODES, HOLD

GROUPS = {"nominal_or_negative_aorist":"İyelik ve olumsuz geniş zaman",
          "bare_verbal_noun":"İyeliksiz -ma / -me", "other_context":"Diğer bağlamlar",
          "source_review":"Kaynak kontrolü"}
REASONS = {"no_pair":"Bağlı ilgi–iyelik çifti ile ilgeç birlikte yok", "left":"Sol destek yok",
           "right":"Sağ destek yok", "predicate":"Yakın çekimli fiil yok", "joint":"Üç koşul birlikte"}
LABELS = {"modifier":"niteleyici", "compound":"iyelikli öbek", "parallel_ma":"eşgüdümlü -ma",
          "coordination":"eşgüdüm", "acc":"belirtme", "local_modifier":"niteleyici",
          "local_compound":"yerel tamlama", "personal_acc":"kişi uyumlu adıl"}


def report(summary):
    methods = summary["methods"]
    joint = methods["BIRLIKTE"]
    rows = summary["cases"]
    lines = ["# P427 · Kalan 30 “için” bağlantısı", "",
             "Ana TRAIN · 30 bağlantı, 29 farklı içerik, dokuz belge · Ajan taslağı", "",
             f"Üç koşul birlikte arandığında 29 değerlendirilebilir bağın **{joint['new']['n']}** tanesi "
             f"yeni askıya alındı. **{joint['remaining']['n']}** varsayım açık kaldı. "
             "“Bunu için” ayrıca kaynak kontrolünde tutuldu.", "",
             "## P426 ile aynı 143 bağlantı", "",
             "P425’in koşullu EK hesabındaki 15 askı ve P426 COMMON’ın eklediği 98 askı korundu. "
             "Her yöntem aynı 29 bağda sınandı. Son sütun kaynak kontrolünü de içerir.", "",
             "| Koşul | Yeni askı | Farklı içerikte yeni askı | Açık / 29 | Toplam askı / 143 | Açık / 143 |",
             "|---|---:|---:|---:|---:|---:|"]
    for mode in MODES:
        s = methods[mode]
        lines.append(f"| {mode} | {s['new']['n']} | {s['new']['contents']} | {s['remaining']['n']} "
                     f"| {s['total_hold']} | {s['open_with_source']} |")
    lines += ["", "SOL bir sol öbek veya eşleşen kişi çifti arar. IKI_YAN sağda ek okuma desteği ister. "
              "BIRLIKTE ayrıca önerilen baştan sonraki beş konumda çekimli fiil adayı arar.",
              "", "## Ön gruplara göre yeni askılar", "",
              "| Grup | Bağ | SOL | IKI_YAN | BIRLIKTE |", "|---|---:|---:|---:|---:|"]
    for k, label in GROUPS.items():
        g = summary["by_group"][k]
        cols = "— | — | —" if k == "source_review" else f"{g['SOL']} | {g['IKI_YAN']} | {g['BIRLIKTE']}"
        lines.append(f"| {label} | {g['size']} | {cols} |")
    lines += ["", "## Bağlamın hangi koşulda durduğu", ""]
    for name, label in REASONS.items():
        lines.append(f"- {label} · {summary['reasons'].get(name,0)}")
    lines += ["", "## Adreslere göre kanıtlar", "",
              "Köşeli ayraç içindeki sayı aynı gövde için bulunan isim-fiil ve olumsuz çekim çifti sayısıdır. "
              "Son sütun BIRLIKTE koşulunu gösterir. Sağda görülen çekim bir yüklem adayıdır.", "",
              "| Adres | Kesit | Sol | Sağ | Çekimli fiil | Durum |",
              "|---|---|---|---|---|---|"]
    for r in rows:
        info, words, i, j = r["info"], r["words"], r["i"], r["j"]
        snippet = " ".join(words[max(0,i-2):j+1]).replace("|","&#124;")
        left = [LABELS[k] for k in info["support"]]
        if info["personal"]:
            left.append(f"iyelik / geniş zaman [{len(info['personal'])}]")
        if info["bare"]:
            left.append(f"-ma / emir [{len(info['imperatives'])}]")
        right = [LABELS[k] for k in info["right"]]
        verbs = [words[x["index"]] for x in info["predicates"]]
        result = "kaynak" if r["source_review"] else "askı" if r["states"]["BIRLIKTE"] == HOLD else "açık"
        lines.append(f"| {r['addresses'][0]} | {snippet} | {', '.join(left) or '—'} | "
                     f"{', '.join(right) or '—'} | {', '.join(verbs) or '—'} | {result} |")
    doc = summary["by_document"]["2.1"]
    lines += ["", "## Kontroller ve sınırlar", "",
              f"2.1 belgesinde {doc['size']} uygun bağın {doc['BIRLIKTE']} tanesi üç koşulu karşıladı. "
              "İki “tek bir öğe için” kaydının aynı içeriği taşıdığı hesaba katıldı. Bu yoğunluk ve "
              "kayıtların geliştirmede kullanılması bağımsız genelleme yorumu yapmayı sınırlar.", "",
              f"{len(summary['checks'])} yapısal sınama geçti. Dört eski örnek askıda, “Bizim düşüncemiz” "
              "ve “teröristlerin liderlerini” açık kaldı. Beş kurma örnekte beklenen adaylar mevcut. "
              "P417’nin üç yazım ve 52 aday eksikliği kontrolü ayrı tutuldu.", "",
              "P424 eşgüdüm engeli sürüyor. Yeni askılar yalnız varsayımsal bağlantıları ölçer. Doğru "
              "çözüm ve hata düzeltme sayısı ölçülmedi. P21 değişmedi. Eğitim ve kapalı TEST kullanılmadı.", "",
              "[Tablo](inceleme.tsv) · [Bağ izleri](baglar.jsonl) · [Karşılaştırma](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
