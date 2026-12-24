"""P504 raporu. Öneriler ve gözlemler ayrı tutulur."""


def report(result):
    t=result["totals"]
    effects=result["comparison"]["effects"]
    lines=["# P504 · TDK ön sözlük ve fiil istemleri","",
        f"{t['pairs']} madde ve tür çiftinin {t['supported_pairs']} tanesi için yerel TDK kayıtları aynı türü gösteriyor. "
        f"Bu çiftler {t['supported']} konuma karşılık geliyor. {t['unchecked']} çift için bu pakette sorgu kaydı yok. "
        "Henüz yeni aday üretilmedi, etiket veya model değiştirilmedi.","",
        "## Ön sözlük","",
        "P503’ün 5.733 yeni ve karşılaştırılabilir yazım konumunda kaynak yolu bulunmayan 767 örnek incelendi. "
        "Kök veya türü eksik 635 konum 48 belgeye ve 423 farklı madde başına ait. "
        "Kök ve türü zaten kayıtlı olan 132 konum ayrı tutuldu.","",
        "| Yerel kanıt | Çift | Konum | Kök eksik | Tür eksik | Belge | Özel ad konumu |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for r in result["rows"]:
        lines.append("| {state} | {pairs} | {positions} | {missing} | {other_pos} | {docs} | {proper} |".format(**r))
    lines+=["","S04’teki 83 sorgu ve elle seçilmiş 14 madde sorgusu kullanıldı. Aynı belge birkaç satırda yer alabilir. "
            "“Sonuç yok” yalnız kayıtlı sorguyu anlatır. TDK’de tür bulunması çekimli bir yolun üretilebildiğini göstermez.","",
            "## Fiil istemleri","",
            f"15 fiilin açıkça işaretli anlamlarıyla {t['observed']} bitişik çift kayda girdi. Dışlanan cümleler TRAIN toplamına girmedi. "
            "Geniş kol herhangi bir açık istemi, ortak kol tek fiil kökü ve işaretli anlamlarda ortak hâli arar. "
            "İki kol da tüm adayları korur.","",
            "| Grup | Kol | Çift | Destekli küme | Alternatif ayıran | Sol kaynak adaylarda¹ | Sol destek | İki uç² | Yanlış tek |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for v in effects:
        lines.append("| {group} | {mode} | {n} | {active} | {discriminating} | {present} | {hit} | {joint} | {wrong_single} |".format(**v))
    lines+=["","¹ Boş olmayan destek kümeleri içinde sol kaynak yolu P21 adaylarında bulunan konum sayısı.",
        "² Soldaki kaynak hâli, sağdaki kaynak fiil kökünün açık istemiyle uyuşuyor. Bu sayı gerçek cümle bağının veya anlamın doğrulandığı anlamına gelmez.",
        "Alt gruplar örtüşür. Belirtme ve iyelik satırı solda iki okumanın da bulunduğu konumları gösterir.","",
        "## Eski seçimin yerine tek destekli yol geçseydi","",
        "| Grup | Kol | Kıyaslanabilir | Olası düzeltme | Olası bozulma | Net |",
        "|---|---|---:|---:|---:|---:|"]
    for v in effects:
        if v["group"] in ("iç","iç_yeni","belirtme_iyelik","sağ_doğrulandı"):
            lines.append("| {group} | {mode} | {tracked} | {corrected} | {harmed} | {net} |".format(**v))
    lines+=["","Yalnız iç geliştirmede eski seçim kayıtlı, kaynak yolu erişilir, birden fazla adayı bulunan ve tek aday desteklenen "
            "konumlar kıyaslandı. Kıyas sayısı sıfırsa o grupta etki ölçülemedi. Uyuşmayan adaylar elenmedi. "
            "A2 kabulü ölçülmedi. Otomatik seçim için öneri yok.","",
            "Bu çalışma önceki geliştirme örneklerine ve sınırlı sözlük kayıtlarına dayanan ajan taslağıdır. "
            "P21, etiketler ve üretim sabit. Eğitim, kalibrasyon, ağ sorgusu ve kapalı TEST kullanımı yok.","",
            "[Ön sözlük](on_sozluk.tsv) · [635 konum](konumlar_635.tsv) · [132 yol](yol_132.tsv) · "
            "[Fiil istemleri](istemler.tsv) · [Bağlar](baglar.tsv) · [Etki](etki.tsv) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
