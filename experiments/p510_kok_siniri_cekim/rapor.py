"""Kök sınırı, çekim ve eski seçimi ayrı raporla."""
def report(result):
    g=result["groups"]
    a,b,m,c,h,o=[g[k] for k in ("all","direct","multiple","choices","correct","controls")]
    lines=["# P510 · Kök sınırı ve çekim","",
        f"**{b['n']} kontrolde** kaynak yolundan TDK ad görünümüne geçişte çekim zinciri ve son tür korundu. "
        f"{b['boundary_only']} konumda tek çekim görüldü. {b['additional_tail']} konumda başka bir adaydan farklı çekim de geldi.","",
        f"**{h['kept']}/{h['n']} doğru öneri** özgün anahtarıyla saklandı. {h['rewrite_risk']} konumda doğru yoldan "
        f"farklı kök sınırı, {h['indirect_risk']} konumda yalnız başka adaydan rakip geliyor. "
        f"{h['n']-h['active']} konumda TDK görünümü açılmadı.","",
        "## Sınır ve çekim","",
        f"{a['n']} konumun {a['anchor']} tanesinde kaynak yoluna doğrudan bağlanan veya kaynakla aynı olan bir ek görünüm var. "
        "Aynı zincirdeki bütün ek olayları, ara türleri ve son türü birlikte karşılaştırdık.",
        "", "| Kaynakla ilişki | Konum |","|---|---:|"]
    for label,n in sorted(a["scope"].items()):
        lines.append(f"| {label} | {n} |")
    lines+=["","| Alt grup | Konum | Doğrudan sınır | Başka çekim de var | İyelik farkı | Hâl farkı | Diğer olay farkı |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for k,name in (("direct","Kaynak yolundan"),("correct","Eski doğru öneriler"),("targets","Hedefler"),
                   ("fresh_targets","Yeni ad hedefleri"),("multiple","Çoklu hedefler")):
        r=g[k]
        lines.append(f"| {name} | {r['n']} | {r['direct']} | {r['additional_tail']} | {r['person']} | {r['case']} | {r['other']} |")
    lines+=["","İyelik ve hâl farkları birlikte görülebilir. Bir fark, destekli görünümler arasında en az iki değer bulunduğunu gösterir. "
            "Başka çekim sayısı, kaynakla bağı kurulan görünüme ek bir çekim bulunmasını gerektirir.",
            "","## 57 çoklu hedef",""]
    for label,n in sorted(result["multiple_axes"].items()):
        lines.append(f"- {label.capitalize()} için {n} konum")
    lines+=["","## Kayıtlı öneriler","",
            f"{c['kept']}/{c['n']} eski öneri saklandı. {c['exact']} tam anahtar eşleşmesi korunuyor. "
            f"{c['split_hit']} konumda eski önerinin ad görünümü hedefe ulaşıyor. Bu konumlar tam anahtar sayısına eklenmedi.",
            "","| Eski seçimin kaynakla ilişkisi | Konum |","|---|---:|"]
    for label,n in sorted(c["decisions"].items()):
        lines.append(f"| {label} | {n} |")
    lines+=["","## Beş “başkanlığında” ve bir “uzaklığında”","",
            "Altısında da kaynakta ikinci tekil iyelik ve bulunma var. Üçüncü tekil iyelik aynı hâlle başka bir okumaya izin veriyor. "
            "Aşağıdaki ipuçları aday seçmez. İnceleme notları ajan taslağıdır.",""]
    for r in result["focus"]:
        who={"POSS_2_SING":"ikinci tekil","POSS_3_SING":"üçüncü tekil"}.get(r["suggest"],"belirsiz")
        lines.extend([f"### {r['address']} · {r['raw']}","",
            f"Otomatik ipucu  **{r['cue']}**. Kişi önerisi **{who}**.",
            "",r["agent_note"],""])
    lines+=["Kaynak etiketleri ve fiziksel yollar değiştirilmedi. Aynı TRAIN üzerinde iç geliştirme incelemesi. "
            f"{len(result['checks'])} yapay sınama geçti. Eğitim, kalibrasyon, A3 puanlaması, yeni TDK sorgusu ve kapalı TEST kullanımı yok.",
            "","[Tüm konumlar](konumlar_807.tsv) · [630 kaynak](kaynak_630.tsv) · [Çoklu hedefler](coklu_57.tsv) · "
            "[69 doğru öneri](koruma_69.tsv) · [89 seçim](secimler_89.tsv) · [Altı bağlam](kisi_6.tsv) · "
            "[Fiziksel izler](sinirlar.tsv) · [Sayaçlar](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
