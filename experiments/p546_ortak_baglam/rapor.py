"""Sonuçlar ve koruma denetimi. Genel doğruluk ya da eğitim iddiası yok."""
from .hazirla import table,PANELS

NAMES={"all":"Hepsi","reachable":"Referans var","absent":"A1’de yok","protected":"Koruma",
       "near":"Benzer kontroller","A":"A · Sağ ad başı","B":"B · Kişi ve çoğul",
       "C":"C · Kök ve türetme","D":"D · Cümle görevi","E":"E · Kök yok",
       "F":"F · Kök türü yok","G":"G · Ek zinciri yok"}
OUT={"retained":"Korundu","loss":"Kayıp","gain":"Yeni eşleşme",
     "other_mismatch":"Farklı uyuşmazlık","unchanged_mismatch":"Aynı uyuşmazlık"}


def summary_line(label,v):
    fields=("n","before","after","gain","loss","other_mismatch","same_ids_change","id_change")
    return "| "+label+" | "+" | ".join(str(v[k])for k in fields)+" |"


def report(result,out):
    rows=result["counts"]
    allrows=rows["all"]
    keep=rows["protected"]
    names=("all","reachable","protected","near","absent")
    header=["| Kapsam | Konum | Önce | Sonra | Kazanım | Kayıp | Başka uyuşmazlık | Yalnız anahtar değişti | Kimlik değişti |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    lines=["# P546 · Ortak bağlam ve P185 önerileri","",
        f"515 konumda {allrows['changed']} alternatif. 16 erişilebilir uyuşmazlıkta {allrows['gain']} yeni kaynak eşleşmesi. "
        f"484 kazanımın {keep['retained']} tanesi korundu. {keep['loss']} kayıp var.",
        f"25 benzer kontrolün {rows['near']['retained']} tanesi korundu. "
        f"15 eksik yolda {rows['absent']['changed']} değişiklik var. "
        "A1’de bulunmayan yollar sıralama hatası sayılmadı.","",
        ("**Koruma hedefi sağlandı.**" if result["all_protected"] else
         "**Koruma hedefi sağlanmadı.** Değişen korumaları ayrı incele. Kayıplar sonuçta bırakıldı."),"",
        "P185’in mevcut kabulü ve deney önerisi karşılaştırıldı. A2 yeniden kullanılmadı. "
        "BPE’ye yönlendirme yapılmadı. Yeni model, kalibrasyon veya üretim değişikliği yok.","",
        "## Paneller ve koruma","",*header]
    for panel in PANELS:
        lines.extend(summary_line(panel+" · "+NAMES[k],result["panels"][panel][k]) for k in names)
    lines.extend(summary_line(NAMES[k],rows[k]) for k in names)
    lines+=["","25 benzer kontrol 484 kazanımın içindedir. Erişilebilir örnekler, eksikler ve korumalar ayrık kümelerdir.",
            "","## Önceden belirlenmiş inceleme grupları","",*header]
    lines.extend(summary_line(NAMES[k],rows[k])for k in "ABCDEFG")
    lines+=["","Bu gruplar yalnız değerlendirmede kullanıldı. Bir sözcükte birden fazla türde rakip bulunabilir. "
        "Çalışan kurallar ve gerekçeler konum tablosunda ayrı sütunlarda.",
        f"1.813 aday incelendi. {allrows['compared']} konumda karşılaştırılabilir rakip bulundu. "
        f"{allrows['conflicts']} konumda öneriler çatıştı, {allrows['physical_deferred']} konumda fiziksel kodlama tekil değildi.",
        "","## Morfolojik çözüm ve fiziksel kimlikler","",
        "| Panel | Kanonik son eşleşme | Kimlik karşılaştırılabilir | Kimlik önce | Kimlik sonra |",
        "|---|---:|---:|---:|---:|"]
    for panel in PANELS:
        v=result["panels"][panel]["all"]
        lines.append(f"| {panel} | {v['canonical_after']} | {v['ids_evaluable']} | {v['ids_before_match']} | {v['ids_after_match']} |")
    lines+=["","DEV’de tam eşleşme kanonik anahtardır. DEV’de kimlik denetimi yalnız referans adayı sunulduğunda "
        "yapılır ve olası kodlamaların tümünü dikkate alır. P225 web panelinde tam eşleşme için hem anahtar "
        "hem arşivdeki fiziksel dizi aranır. Aynı kimlikli bir tür düzeltmesi token dizisini değiştirmez.",
        "","## 16 konum ve diğer değişiklikler","",
        "| Panel | Sözcük | İnceleme | P546 sırası | Sonuç | Kimlik farklı | Dayanak veya çekince |",
        "|---|---|---|---:|---|---|---|"]
    for t in table(out/"karsilastirma_515.tsv"):
        if t["subset"]!="reachable" and t["changed"]!="True":
            continue
        why=t["explanation"].replace("|"," / ") or "uygun rakip yok"
        fields=[t["panel"],t["raw"],t["review_group"] or "koruma",t["proposal_rank"],OUT[t["outcome"]],
                "evet" if t["id_change"]=="True" else "hayır",why]
        lines.append("| "+" | ".join(fields)+" |")
    lines+=["","Bu paneller P21’in BPE’ye bıraktığı ve P185’in kabul ettiği seçilmiş geliştirme konumlarıdır. "
            "Kaynakla eşleşme dilsel doğruluğu veya bağımsız genellemeyi kanıtlamaz.",
            "","[515 karşılaştırma](karsilastirma_515.tsv) · [16 inceleme](inceleme_16.tsv) · "
            "[15 eksik](aday_eksikleri_15.tsv) · [484 koruma](koruma_484.tsv) · [25 benzer](benzer_25.tsv) · "
            "[Değişiklikler](degisimler.tsv) · [Öneriler](oneriler.json) · [Sonuç verisi](sonuclar.json) · "
            "[Makbuz](receipt.json)",""]
    return "\n".join(lines)
