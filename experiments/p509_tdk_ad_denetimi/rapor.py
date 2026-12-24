"""Konum ve ad sayılarını, yanıt açığını ve rakipleri ayrı göster."""
def report(r):
    t,g=r["totals"],r["groups"]
    a,c,h=g["targets"],g["controls"],g["correct"]
    receipt="receipt.partial.json" if t["pending"] else "receipt.json"
    lines=["# P509 · 318 ad önerisi ve 807 TRAIN konumu",""]
    if t["pending"]:
        lines.append(f"**Kısmi sonuç.** {t['pending']} ad için yanıt bekleniyor. "
                     f"Bu adlara bağlı {g['all']['pending']} konumun kanıt durumu açık.")
        if r["stop"]:
            lines.append(f"Sorgular {r['stop']['query']} maddesinde durdu ({r['stop']['reason']}).")
        lines+=["Erişim düzeldiğinde BASLAT.cmd kayıtlı yanıtları kullanarak devam eder.",""]
    lines+=[f"TDK yanıtı kaydedilen {t['answered']}/318 adın **{t['supported_words']}** tanesinde uygun isim kanıtı var. "
            f"{r['cached']} yanıt önbellekten geldi, {r['added']} yeni yanıt kaydedildi.","",
            f"**90 hedefte {a['aligned']} yapısal eşleşme** ({a['matched_words']} farklı ad). "
            f"{a['only_new_hit']} konumda tek yeni okuma, {a['mixed']} konumda hedefle birlikte rakip var. "
            f"{a['pending']} hedefin yanıtı bekleniyor.","",
            f"**717 kontrolde {c['rival']} yeni rakipli konum** var. "
            f"69 eski doğru önerinin {h['choice_kept']} tanesi özgün listede kaldı. "
            f"{h['rival']} doğru öneriye yeni rakip geldi. Bunların {h['from_choice']} tanesi doğrudan eski doğru yoldan çıktı.",
            "","## Kanıt ve ek okumalar","",
            "| Grup | Konum | Ad | Bekleyen konum | Destekli konum | Destekli ad | Tam eşleşme | Yeni rakipli konum |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,label in [("all","Tümü"),("targets","Önceden biçimi uyuşan"),("fresh_targets","İnceleme geçmişi dışındaki hedefler"),
                    ("controls","Kontrol"),("control_available","Kontrolde ham yol var"),("control_absent","Kontrolde ham yol eksik"),
                    ("correct","Kayıtlı doğru öneri"),("inner_unseen","P436 geçmişi dışında")]:
        x=g[k]
        lines.append(f"| {label} | {x['n']} | {x['words']} | {x['pending']} | {x['supported']} | "
                     f"{x['supported_words']} | {x['aligned']} | {x['rival']} |")
    lines+=["","Gruplar örtüşüyor. 69 doğru öneri 717 kontrolün içinde. Bekleyen konumlar için karar verilmedi.",
            "",f"Doğru öneriler içinde kuralın açıldığı {h['supported']} konum var. "
            f"Zorunlu yeniden yazım {h['rewrite_risk']} konumda kaynaktan uzaklaşırdı. "
            "Özgün adayların korunması ek okumaların ayrı saklanmasının sonucu. A3 kararı yeniden ölçülmedi.",
            "","## TDK yanıtları","",
            "| Durum | Ad | Konum |","|---|---:|---:|"]
    for name,n in sorted(r["states"].items()):
        lines.append(f"| {name} | {n} | {g['all']['states'][name]} |")
    lines+=["","90 hedef, P508’de biçimsel uyuşma görülen konumlardan seçildi. "
            "Sözlük kanıtının bu uyuşmaları ne ölçüde desteklediği ölçüldü. "
            "Tam eşleşme, adayın üretime eklendiğini veya doğru anlamın seçildiğini göstermez.",
            "",f"{len(r['checks'])} ağsız sınama geçti. İç geliştirme ve ajan taslağı. "
            "P21, etiketler ve üretim sabit. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",
            "","[Adlar](adlar_318.tsv) · [Hedefler](hedef_90.tsv) · [Kontroller](kontrol_717.tsv) · "
            "[Doğru öneriler](dogru_69.tsv) · [Tüm konumlar](konumlar_807.tsv) · [Ek izleri](ek_izleri.tsv) · "
            "[TDK kayıtları](tdk.json) · [Sayaçlar](result.json) · [Makbuz]("+receipt+")",""]
    return "\n".join(lines)
