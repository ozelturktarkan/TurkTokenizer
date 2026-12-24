def report(s):
    c = s["counts"]
    lines = ["# P433 · İyelikli baş ile niteleyiciyi birlikte değerlendirme","",
             f"18 niteleyici uyarısının {c['primary']['LOCAL']['n']} tanesinde yerel iyelik yorumu da desteklendi. "
             f"{c['primary']['LATER']['n']} tanesinde ileride iyelik ve ek fiil taşıyan bir ad yolu görüldü.","",
             "| İşaret | 18 uyarı | 8 P431 kontrolü | 29 P429 kontrolü | 3.532 bağ |",
             "|---|---:|---:|---:|---:|"]
    for m in c["all"]:
        lines.append("| "+m+" | "+" | ".join(str(c[g][m]["n"]) for g in ("primary","guard","regression","all"))+" |")
    lines += ["","OWNER_ALT tamlayanın ilgeç veya zarf rakibini, GEN ilgi yolunun ortaklığını, LEFT aradaki "
              "niteleyicileri gösterir. ADJ_END ve INF_END yüklemsel sonları, WHOLE bir bütün olarak niteleyen "
              "tamlamayı, LATER daha sağdaki olası başı gösterir. LOCAL ilk iki son işaretiyle WHOLE birleşimidir.",
              "","## Adresler","", "| Adres | Kesit | İşaretler |","|---|---|---|"]
    for r in s["cases"]:
        marks = ", ".join(k for k,v in r["proof"]["flags"].items() if v) or "—"
        context = r["context"].replace("|","&#124;")
        lines.append(f"| {r['addresses'][0]} | {context} | {marks} |")
    lines += ["", f"{len(s['checks'])} yapısal sınama geçti. İlk iki grup geniş kümenin alt kümeleridir. "
              "İşaretler birlikte görülebilir. Bir işaretin yokluğu adayın yanlış olduğunu göstermez. "
              "Ana TRAIN üzerindeki bu gözlemde bağ veya etiket değiştirilmedi. Eğitim ve kapalı TEST yok.","",
              "[Tablo](inceleme.tsv) · [İzler](baglar.jsonl) · [Kontroller](kontroller.json) · "
              "[Ayrıntı](karsilastirma.json) · [Özet](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
