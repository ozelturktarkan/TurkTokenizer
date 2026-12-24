def report(s):
    g = s["groups"]
    lines = ["# P432 · Adılın ötesindeki fiilimsi başı","",
             f"P430’un sekiz adıl uyarısında {g['primary']['LOCAL']['n']} yerel, "
             f"yalın ad geçişine izin verince toplam {g['primary']['EXTENDED']['n']} olası bağlantı var. "
             "Öneriler gözlem olarak tutuldu.","",
             "| Ölçüt | Tüm bağlar / 3.532 | Adıl uyarısı / 8 | Diğer adıl yolları / 11 | P429 / 29 |",
             "|---|---:|---:|---:|---:|"]
    for m in g["all"]:
        lines.append("| "+m+" | "+" | ".join(str(g[k][m]["n"]) for k in ("all","primary","extra","regression"))+" |")
    lines += ["","ANY iyelikli fiilimsi adayını, MATCH kişi uyumunu, OBJECT ayrıca belirtme durumunda adılı "
              "arar. ADJACENT bitişik başı, LOCAL buna ek olarak tek zarf veya -Ip geçişini, EXTENDED ayrıca "
              "yalın ad geçişini kapsar. Son sütunlardaki PREDICATE satırı sonraki çekimli fiil desteğini gösterir.",
              "","## Belirtme durumunda doğrudan adıl yolu olanlar","",
              "| Adres | Kesit | Uyumlu fiilimsi | Yerel | Geniş | Sonraki çekim |","|---|---|---|---|---|---|"]
    for r in s["cases"]+s["controls"]:
        x = r["evidence"]
        def tokens(m):
            return ", ".join(site["raw"] for site in x["sites"] if site["flags"][m]) or "—"
        text = r["context"].replace("|","&#124;")
        lines.append(f"| {r['addresses'][0]} | {text} | {tokens('MATCH')} | {tokens('LOCAL')} | "
                     f"{tokens('EXTENDED')} | {tokens('PREDICATE')} |")
    lines += ["",f"En sondaki üç satır ayrı P429 kontrol grubundadır. {len(s['checks'])} yapısal sınama geçti. "
              "Yeni bir bağ seçilmedi. Ana TRAIN geliştirme verisidir. Etiketleme, eğitim, kalibrasyon ve kapalı TEST yok.","",
              "[Tablo](inceleme.tsv) · [Bağlar](baglar.jsonl) · [Kontroller](kontroller.json) · "
              "[Ayrıntı](karsilastirma.json) · [Özet](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
