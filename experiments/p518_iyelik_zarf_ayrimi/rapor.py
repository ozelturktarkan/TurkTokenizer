"""Önerinin eski kişiye maliyeti ve yeni ertelemelerdeki risk birlikte okunur."""
from .hazirla import require


def report(summary,out):
    t=summary["totals"]
    groups=summary["groups"]
    m=groups["main"]["joint"]
    require(m["lost"]+m["kept"]==112 and t["kept"]+m["lost"]==1834 and
            m["corrected"]+m["unresolved"]==22 and t["proposed"]==t["right"]+t["wrong"],"Rapor paydası")
    lines=["# P518 · İyelikli ad ve eksiz zarf","",
      f"Birleşik kural 22 çelişkinin {m['corrected']} tanesinde kaynak zarfı önerdi. "
      f"{m['unresolved']} çelişki açık kaldı. Önceki 112 kişi uyumunun {m['kept']} tanesi korundu, "
      f"{m['lost']} tanesi kayboldu. Toplam 1.834 uyumdan {t['kept']} tanesi kaldı.","",
      f"2.205 eski ertelemede {m['new_right']} yeni zarf uyumu, {m['new_wrong']} yeni yanlış zarf önerisi "
      f"ve {m['still_pending']} erteleme var. Toplam {t['proposed']} zarf önerisinin {t['right']} tanesi "
      f"kaynak anahtarıyla aynı. {t['wrong']} tanesi başka bir çözümle yarışıyor.","",
      "## Aynı konumlarda üç karşılaştırma","",
      "| Kapsam | Yöntem | Zarf önerisi | Çelişki giderildi | Uyum kaybı | Yeni zarf uyumu | Yeni yanlış | Doğru seçime ters |",
      "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name,label in (("main","2.339 ana"),("clean","2.216 süzülmüş"),("mixed","204 iki okuma")):
        for f,title in (("local","Yerel"),("joint","Birleşik"),("wide","Geniş")):
            g=groups[name][f]
            lines.append(f"| {label} | {title} | {g['proposed']} | {g['corrected']} | {g['lost']} | "
                         f"{g['new_right']} | {g['new_wrong']} | {g['prior_at_risk']} |")
    lines.extend(["","Yerel yöntem eylem adı ile ayrılma veya eşitlik ile yüklem arar. Birleşik yöntem "
        "başka iki belgede cümle başı ve virgül kanıtı bulunan biçimleri de sağ bağlamla değerlendirir. "
        "Geniş karşılaştırma cümle başı için tek dış belgeyle yetinir. Alt gruplar ana grubun içindedir.","",
        "P517’de kalınca 22 çelişki de sürer ve 112 uyum korunur. 134 işaretin hepsini kaldırmak 112 uyumu "
        "da siler. P518 bir çelişkiyi ancak özgün eksiz zarfı önerdiğinde giderilmiş sayar.","",
        "## İki farklı kaynak okuması görülen biçimler","",
        "| Biçim | İyelik | Zarf | Zarf önerisi | Zarf uyumu | Yanlış zarf |",
        "|---|---:|---:|---:|---:|---:|"])
    for r in summary["by_form"]:
        if r["noun"] and r["adverb"]:
            lines.append(f"| {r['form']} | {r['noun']} | {r['adverb']} | {r['proposed']} | {r['adverb_right']} | {r['adverb_wrong']} |")
    lines.extend(["","## Koruma ve kapsam","",
        f"1.834 eski uyumun 112’si ana grupta. Diğer 1.722 uyum kapsam dışında sabit kaldı. "
        f"16.869 karşılaştırılabilir çiftte önceki {t['existing_mismatches']} kişi uyuşmazlığı sürüyor. "
        f"İkinci tekil kaynakla yarışan zarf önerisi {m['second_risk']}, diğer ad yollarıyla yarışan {m['other_noun_risk']}.","",
        f"Ana grupta eski seçicinin kaynakla aynı yolu seçtiği 257 konumun {m['prior_at_risk']} tanesinde yeni öneri "
        f"kaynakla çelişiyor. Beş eski doğru zarf seçiminin bulunduğu çelişkilerden {m['risk_match_fixed']} tanesinde "
        "aynı zarf önerildi. Hiçbir fiziksel seçim değişmedi.","",
        "- [Ana grup](ana_2339.tsv), [çelişkiler](celiski_22.tsv), [uyumlar](uyum_112.tsv), [tüm korumalar](koruma_1834.tsv)",
        "- [Ertelemeler](ertelemeler_2205.tsv), [öneriler](degisimler.tsv), [biçimler](bicimler_39.tsv), [iki okuma](cift_okuma_204.tsv)",
        "- [Denetimler](kontroller.json), [sonuç](result.json), [makbuz](receipt.json)","",
        f"{len(summary['checks'])} yapay sınama geçti. Kişi ipucu ile zarf anahtarı ayrı ölçümlerdir. "
        "İç TRAIN incelemesi ve ajan taslağı. P21 ve etiketler değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""])
    return "\n".join(lines)
