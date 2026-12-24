"""Yerel rapor. Kaynak desteği, biçim ve ilişki ayrı gösterilir."""


def report(result):
    t=result["totals"]
    r=t["reading"]
    rows=result["comparison"]["readings"]
    s=["# P498 · Eylem adı, eksiz ad ve tamlama başı","",
       f"P497’de incelemeye ayrılan üç konumdan {r['recovered']} tanesinde yeniden öneri var. "
       f"Beş öbekte kayıtlı hedef ve baş yolunun aynı seçenekte desteği {r['modes']['birlikte']['match']}/5. "
       f"Açık eşgüdüm kapsamı {r['scope_open']}. İncelemeye ayrılan öbek sayısı {r['blocked']}.","",
       "## Seçeneklerin karşılaştırması","",
       "| Koşul | Hedef yolu | Hedef ve baş çifti | Kaynak çifti desteklenen öbek |",
       "|---|---:|---:|---:|"]
    for mode,label in (("eylem","Yalnız eylem adı"),("ucuncu","Her başta üçüncü kişi"),
                       ("birlikte","Her okuma kendi başlarıyla"),("kesisim","Paketlerin ortak hedef yolları")):
        x=r["modes"][mode]
        s.append(f"| {label} | {x['targets']} | {x['pairs']} | {x['match']}/5 |")
    s+=["","Hedef yolu sayıları beş öbeğin toplamıdır. Eşgüdümdeki diğer sözcük ayrı tutuldu. "
        "Kesişim, dar kapsamlı bir paketin incelemediği seçenekleri dışarıda bırakabilir.","",
        "| Öbek | Hedef yolu | Çift | Kaynak çifti | Kesişim dışında yol | Kapsam |",
        "|---|---:|---:|---|---:|---|"]
    for v in rows:
        x=v["scores"]["birlikte"]
        scope=" / ".join(v["issues"]) or ("açık" if v["scope_open"] else "yerel")
        s.append(f"| {v['raw']} {v['head']} | {x['targets']} | {x['pairs']} | "
                 f"{'var' if x['match'] else 'yok'} | {len(v['not_shared'])} | {scope} |")
    s+=["",f"Seçenekleri ayırmak {r['avoided']} kayıtsız çapraz çifti dışarıda tuttu. "
        f"Beş hedefte kaynak sözcük yolunun desteği P497’de {r['source_before']}/5, "
        f"paket kesişiminde {r['source_after']}/5. Önceki destek kaybı {r['source_lost']}.","",
        "## 26 dal ve koruma","",
        f"K08.2 kapsamında {r['positions']} adreste {r['traces']} iz var. "
        f"{t['train']} TRAIN konumunda {t['single']} tek ve {t['multiple']} çoklu ortak öneri. "
        f"Beş öbek dışında değişmeyen TRAIN konumu {r['other_unchanged']}/343. "
        f"CALIB bölümünde {t['calib']} sözcük ayrı. Bağlantı karşılaştırması değişen kayıt {r['changed_links']}/{t['links']}.","",
        "[Beş okuma](okumalar.tsv) · [Aday çiftleri](ciftler.tsv) · [K08.2](k08.tsv) · "
        "[Dallar](dallar.tsv) · [Kesişimler](kesisimler.tsv) · [Uyarılar](uyarilar.tsv) · [Koruma](koruma.tsv)","",
        "Arşiv üzerinde geliştirme denetimi. Kaynak çiftinin bulunması tek doğru çözüm veya bağımsız bağ doğruluğu göstermez. "
        "Eğitim, kalibrasyon, etiket değişikliği, üretime uygulama ve kapalı TEST kullanımı yok."]
    return "\n".join(s)+"\n"
