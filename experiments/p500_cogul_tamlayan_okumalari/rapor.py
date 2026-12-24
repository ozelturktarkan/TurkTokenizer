"""P500 sonuç metni."""


def report(result):
    t=result["totals"]
    m=t["modes"]
    j=m["ortak"]
    s=["# P500 · Çoğul tamlayan ve alternatif okumalar","",
       f"{t['status']['mevcut']} karşılaştırılabilir bağlantıda kaynak çifti desteği "
       f"{m['once']['hit']} → {j['hit']}. Ortak koşulda {j['gain']} ek destek, {j['lost']} kayıp var. "
       f"Önceden kaynakla aynı tek çifti olan {j['opened_match']} bağlantıda artık birden çok seçenek bulunuyor.","",
       "## Ad tamlaması olasılıkları","",
       "| Koşul | Çift | Kaynak çifti | Ek destek | Tekten çokluya | Tek ve uyumlu | Tek ve farklı |",
       "|---|---:|---:|---:|---:|---:|---:|"]
    for code,label in (("once","P498’in korunan çiftleri"),("eylem","Eylem adı"),
                       ("zamir","Çoğul zamir"),("ortak","Birleşik")):
        x=m[code]
        s.append(f"| {label} | {x['pairs']} | {x['hit']} | {x['gain']} | {x['opened']} | "
                 f"{x['single_hit']} | {x['single_miss']} |")
    s+=["",f"Ortak koşulda {j['changed']} bağlantıya toplam {j['pairs']-m['once']['pairs']} çift eklendi. "
        f"P499’da çoğul ilgi koşulunun elediği beş kaynak çiftinin {t['narrow_kept']} tanesi korundu.","",
        "## Önceki 36 ayrışma","",
        "| Kaynak biçimi | Bağlantı | Ortak koşulda destek | Ayrı yan cümle desteği |",
        "|---|---:|---:|---:|"]
    for g in result["comparison"]["groups"]:
        s.append(f"| {g['group']} | {g['total']} | {g['joint']} | {g['side']} |")
    s+=["",f"Yan cümle olasılıkları {t['clause_links']} bağlantıda {t['clauses']} ayrı çift içeriyor. "
        f"{t['clause_match']} tanesi kaynakla eşleşiyor. Bu çiftler ad tamlaması sayacına girmedi. "
        f"Her iki incelemede de kaynak çifti bulunamayan {t['unresolved']} bağlantı kaldı.","",
        f"Odakta {t['focus']} bağlantı var. {t['status']['eksik']} bağlantıda kaynak adayı eksik, "
        f"{t['status']['kapsam dışı']} bağlantı değerlendirme dışı. {t['other']} karşılaştırma ve "
        f"{t['controls']} önceki kontrol taşındı.","",
        "[36 ayrışma](ayrisma_36.tsv) · [Çiftler](aday_ciftleri.tsv) · [Etki](etki.tsv) · "
        "[Bütün bağlantılar](baglantilar.tsv) · [Kontroller](koruma.tsv)","",
        "Geliştirme arşivinde aday kapsamı ölçüldü. Ek çiftlerin varlığı doğru bağın seçildiğini göstermez. "
        "Üretim, eğitim, kalibrasyon ve kapalı TEST kullanımı yok."]
    return "\n".join(s)+"\n"
