"""P495 sonuçlarını karşılaştırma ve kaynak desteği olarak raporla."""


def report(result):
    t=result["totals"]
    b,a,n=[t[m]["main"] for m in ("base","adj","noun")]
    lines=["# P495 · Varlık yükleminde kök türü","",
           f"53 varlık adresinde {t['verified']} fiziksel çift doğrulandı. "
           f"Başlangıçta {b['source']} kaynak yolu destekleniyordu. "
           f"Yalnız sıfatı tutmak {a['lost']}, yalnız adı tutmak {n['lost']} kaynak desteğini kaldırdı.",
           "",
           "İki hareket okuması ve beş erteleme korundu. Hiçbir tercih uygulanmadı.",
           "",
           "## Kaynak yoluyla karşılaştırma","",
           "| Görünüm | 53’te tek yol | 32 vardı ile uyum | 21 varsa ile uyum | Toplam uyum | Kayıp | 293’te çoklu |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for m,title in (("base","P494"),("adj","Sıfat tercihi"),("noun","Ad tercihi")):
        u=t[m]
        lines.append(f"| {title} | {u['main']['one']} | {u['past']['source']} | {u['cond']['source']} | "
                     f"{u['main']['source']} | {u['main']['lost']} | {u['addresses']['multi']} |")
    if not t["verified"]:
        message="Fiziksel doğrulama sağlanmadı. Tercihlerin maliyeti bu sonuçtan çıkarılamaz."
    elif a["lost"] and n["lost"]:
        message="Her iki tek tür tercihi de daha önce desteklenen bazı kaynak yollarını kaldırıyor."
    elif a["lost"]!=n["lost"]:
        better="sıfat" if a["lost"]<n["lost"] else "ad"
        message=f"Bu panelde {better} tercihi daha az kaynak kaybı veriyor. Farkı yeni belgelerde ayrıca sınamak gerekir."
    else:
        message="Kaynak desteği bu iki tercihi ayırt etmedi."
    lines.extend(["",message,"",
        f"{t['documents']} belgede {t['verified']} çiftin {t['equal_records']} tanesinde ek kayıt dizileri aynı. "
        "Sözlük kimlikleri ayrı kalıyor. Kaynak kaybı, P494’te bulunan tam anahtarın o seçenekte dışarıda kalmasıdır. "
        "Başlangıçta iki yola da uymayan kaynaklar kayıp hesabına girmez.",
        "",
        "## Kaynaktaki kök türü","",
        "| Grup | Biçim | Sıfat | Ad | Fiil | Diğer | Tanımsız |",
        "|---|---|---:|---:|---:|---:|---:|"])
    for f,label in (("source_types","Ana"),("other_types","Diğer TRAIN")):
        for form,counts in t[f].items():
            if counts:
                cells=" | ".join(str(counts.get(k,0)) for k in ("ADJ","NOUN","VERB","diğer","tanımsız"))
                lines.append(f"| {label} | {form} | {cells} |")
    lines.extend(["",
        f"321 konumda ana ve kontrol paneli dışındaki {t['other_count']} kayıt gösteriliyor. "
        f"Tekrar ve kontrol nedeniyle {sum(t['excluded'].values())} kayıt ayrıldı. "
        f"Diğer kayıtlar {t['other_documents']} belge içeriyor. Ana grupla {t['both_documents']} belge ortak. "
        "Kök türü sıklığı, ek yolu ve cümledeki anlamı tek başına doğrulamaz.",
        "",
        f"6.887 iz, 5.966 adres, 293 dolu öneri. Önceki {t['unchanged_tasks']}/389 soru ile diğer 12 çoklu adres korundu. "
        f"{len(result['checks'])} yapay sınama geçti. Bu bir TRAIN karşılaştırmasıdır. "
        "P21, etiketler ve üretim sabit. Eğitim, kalibrasyon ve kapalı TEST yok.",
        "",
        "[53 adres](varlik.tsv) · [Koruma](koruma.tsv) · [Kayıplar](kayiplar.tsv) · [Diğer TRAIN](diger_train.tsv) · "
        "[Görevler](gorevler.tsv) · [12 çoklu](kalan_coklu.tsv) · [Sonuç](result.json) · [Makbuz](receipt.json)"])
    return "\n".join(lines)+"\n"
