"""Sabitlenmiş P494 ölçümlerinden kullanıcı özeti üret."""


def report(result):
    t=result["totals"]
    v=t["verb"]
    lines=[
        "# P494 · Geniş zamandan sonra -ken",
        "",
        f"Fiilde CONV_KEN tercihiyle 146 yalın çiftten {v['ken']['one']} adres tek yola indi. "
        f"293 öneri adresinde {v['addresses']['one']} tek ve {v['addresses']['multi']} çoklu öneri kaldı. "
        f"389 soruda {v['all']['source_lost']} kaynak yolu ve {v['all']['support_lost']} P484 desteği kaybedildi.",
        "",
        "Bunlar aynı TRAIN kayıtlarında ölçülen yol sayılarıdır. Tek yol kalması doğruluğu kanıtlamaz. "
        "Sonuçlar yalnız karşılaştırma için üretildi.",
        "",
        "## Dört görünüm",
        "",
        "| Tercih | Tek adres | Çoklu adres | Daralan adres | 218 soruda tek | 156 fiilde P484 ile tam eşleşme | 156 fiilde kaynak yolu |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    views=(("base","P493"),("verb","Fiil → CONV_KEN"),("reverse","Fiil → COP_WHILE"),
           ("both","Fiil → CONV_KEN ve durum → COP_WHILE"))
    for m,title in views:
        a,f,q=t[m]["addresses"],t[m]["focus"],t[m]["verbs"]
        lines.append(f"| {title} | {a['one']} | {a['multi']} | {a['narrowed']} | {f['one']} | {q['exact']} | {q['source']} |")
    lines.extend([
        "",
        "6.887 izde 346 öneri ve 6.541 erteleme bulunuyor. 5.966 adresin 293’ünde öneri var. "
        "156 fiil sorusu 135 adrese karşılık geliyor. 21 “ederken” iki görevde sayılıyor. "
        "Diğer paketlerle birlikte 146 adreste yalnız son etiket farklı. "
        "Bu 156 sorunun kaynak çözümlemeleri 140 ad ve 16 sıfat kökünden başlıyor. "
        "Son etiket tercihi bu kök farkını çözemez.",
        "",
        "## Kayıp ve koruma",
        "",
        "| Tercih | 389 soruda kaynak kaybı | Tercih kaybı | P484 desteği kaybı | 122 kontrolde kaynak kaybı | Beş durumda kalan kaynak |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for m,title in views:
        a=t[m]["all"]
        lines.append(f"| {title} | {a['source_lost']} | {a['preferred_lost']} | {a['support_lost']} | "
                     f"{t[m]['controls']['source_lost']} | {t[m]['state']['source']} |")
    lines.extend([
        "",
        "Kaynak ve tercih, önceki kümede bulunan bir kaynağın ya da tercih edilen adayların tümünün "
        "yeni kümeden çıkmasına göre izlenir. P484 desteği için en az bir ortak yol yeterlidir. "
        "Tam eşleşme için iki kümenin de aynı ve dolu olması gerekir.",
        "",
        f"Durum tercihi eklendiğinde beş örnekte {t['both']['state']['source_lost']} kaynak yolu kayboldu. "
        f"Bu tercih ana öneriye eklenmedi. Varlık grubunda {t['var_unchanged']}/60 adres dört görünümde aynı kaldı.",
        "",
        "## Fiziksel denetim",
        "",
        f"152 adreste {t['raw_forms']} yazım ve {t['pairs']} kök ve ek grubu var. "
        f"İki etiketi de taşıyan {t['complete']} grubun {t['verified']} tanesinde fiziksel ön dizi ve son yüzey doğrulandı. "
        f"Doğrulanan grupların {t['same_record']} tanesinde son kayıt numarası da ortak. "
        "Kayıt numaraları ve P21 yolları aynen korundu.",
        "",
        "“Kapatırken” için kapat- ve kapa- + ettirgen seçenekleri ayrı kaldı. "
        "Ad ve sıfatlarda kök türü, “yaşındayken” için iyelik kişisi ve karşı etiketi bulunmayan özel adlar korunuyor.",
        "",
        "## Diğer TRAIN belgelerindeki kaynak etiketleri",
        "",
        f"Kararlar kapandıktan sonra {t['extra_docs']} belgede {t['extra_rows']} uygun kaynak çözümlemesi bulundu. "
        f"Eleme sonrası -ken ile biten {t['extra_counts'].get('suffix',0)} sözcüğün "
        f"{t['extra_counts'].get('other',0)} tanesi iki yapının dışında kaldı. "
        "Ortak yazım, Türkçe küçük harfe çevrilince 152 adresin birinde de bulunan biçimdir.",
        "",
        "| Yapı | Son etiket | Ortak yazım | Diğer yazım |",
        "|---|---|---:|---:|",
    ])
    hist={(r["kind"],r["terminal"],r["spelling"]):r["n"] for r in t["extra_labels"]}
    for kind in ("fiil","durum"):
        for tag in ("CONV_KEN","COP_WHILE"):
            lines.append(f"| {kind} | {tag} | {hist[kind,tag,'ortak']} | {hist[kind,tag,'diğer']} |")
    lines.extend([
        "",
        "Bu tablo kaynak etiketleme alışkanlığını gösterir. Yeni sözcük başarımı veya bağımsız değerlendirme ölçülmedi.",
        "",
        f"{len(result['checks'])} yapay sınama geçti. P21, sözlük, etiketler ve üretim sabit. "
        "Üç yazım ve 52 eski aday eksikliği ayrı tutuldu. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",
        "",
        "[152 adres](ken.tsv) · [Fiziksel çiftler](aday_ciftleri.tsv) · [Kalan çoklular](coklu.tsv) · "
        "[389 soru](inceleme.tsv) · [Kayıplar](kaynak_kaybi.tsv) · [Kaynak kontrolleri](kaynak_kontrol.tsv) · "
        "[24 çift](ciftler.tsv) · [Ek TRAIN](ek_train.tsv) · [Ölçümler](result.json) · [Makbuz](receipt.json)",
    ])
    return "\n".join(lines)+"\n"
