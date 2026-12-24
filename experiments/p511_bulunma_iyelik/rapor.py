"""Koşu özeti ve inceleme tablosu."""
from .kisi import SECOND,THIRD


def report(result):
    t=result["totals"]
    groups=result["groups"]
    main=groups["locative"]
    def safe(value):
        return str(value).replace("|",r"\|").replace("\n"," ").replace("\r"," ")
    def short(p):
        return {SECOND:"2T",THIRD:"3T","":"—"}.get(p,p)
    lines=["# P511 · Bulunma hâlinde iyelik kişisi","",
           f"19 konumda P510'un {main['previous']} kişi ipucuna karşı P511'de {main['current']} ipucu var. "
           f"{main['after'].get('incele',0)} ipucu kaynakla farklı, "
           f"{main['after'].get('dayanak yok',0)} ipucu doğrudan karşılaştırılamıyor. "
           f"{main['n']-main['current']} konumda karar ertelendi.","",
           f"212 karşılaştırma konumunda {groups['comparison']['current']} ipucu var. "
           f"{t['correct_kept']}/{t['correct']} kayıtlı doğru seçim özgün anahtarıyla korundu. "
           f"Bu grupta kaynakla çelişen {t['guard_conflicts']}, doğrudan karşılaştırılamayan "
           f"{t['guard_unlinked']} kişi ipucu var.","",
           "## Kaynakla kişi karşılaştırması","",
           "| Grup | Konum | Sürüm | İpucu | Uyum | İncele | Dayanak yok | Çekimser |",
           "|---|---:|---|---:|---:|---:|---:|---:|"]
    labels=[("locative","Bulunma"),("comparison","Diğer"),("pairs","Birleşim"),
            ("previous","Önceki öneriler"),("correct","Koruma")]
    for key,label in labels:
        g=groups[key]
        for version,s,n in (("P510","before","previous"),("P511","after","current")):
            q=g[s]
            lines.append(f"| {label} | {g['n']} | {version} | {g[n]} | {q.get('uyum',0)} | "
                         f"{q.get('incele',0)} | {q.get('dayanak yok',0)} | {q.get('öneri yok',0)} |")
    lines.extend(["","İncele, bağlı kaynak okuması ile kişi ipucunun ayrıldığını gösterir. "
                  "Kaynağın veya ipucunun hatalı olduğu sonucuna tek başına varılamaz. "
                  "Dayanak yok sütununda doğrudan bağlı kaynak okuması bulunmayan ipuçları yer alır.","",
                  "## Aynı adreslerde değişim","",
                  "| Grup | Yeni | Sürdü | Geri çekildi | Kişi değişti | Çekimser kaldı | Eski uyum kaybı | 2T | 3T |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for key,label in labels:
        g=groups[key]
        q=g["changes"]
        lines.append(f"| {label} | {q.get('yeni',0)} | {q.get('sürdü',0)} | {q.get('geri çekildi',0)} | "
                     f"{q.get('kişi değişti',0)} | {q.get('çekimser kaldı',0)} | "
                     f"{g['lost_agreement']} | {g['second']} | {g['third']} |")
    lines.extend(["","2T ikinci tekil, 3T üçüncü tekil iyeliği gösterir. Çizgi, önerinin boş olduğunu gösterir. "
                  "Geri çekilen uyumlar da kayıp sütununa girer. Eski seçimler ayrıca korunur.","",
                  f"Eski ikinci tekil ipuçlarından {t['second_kept']} tanesi korundu. "
                  +", ".join(safe(r["proof"]+" "+r["raw"]) for r in result["previous_second"])+".","",
                  "## Bulunma hâli içeren 19 konum","",
                  "Eski seçim sütunu, seçimin bağlı olduğu ad görünümündeki kişiyi gösterir. "
                  "Kişi ipucu ile kaynak karşılaştırması son sütunda.","",
                  "| Adres | Yazım | Kaynak zinciri | Eski seçim | P510 → P511 | Gerekçe | Bağlam ipucu | Durum |",
                  "|---|---|---|---|---|---|---|---|"])
    for r in result["locative"]:
        old=short(r["selected_person"]) if r["selected_person"] else ("bağ yok" if r["selector"] else "—")
        lines.append(f"| {r['address']} | {safe(r['raw'])} | {safe(r['anchor_tail'] or 'bağ yok')} | "
                     f"{old} | {short(r['suggest'])} → {short(r['person'])} | {safe(r['rule'])} | "
                     f"{safe(r['proof'])} | {r['status']} |")
    lines.extend(["","## Değişen kişi veya gerekçe",""])
    if not result["changes"]:
        lines.append("Değişim yok.")
    for r in result["changes"]:
        lines.append(f"- {r['address']} · {safe(r['raw'])} · {short(r['suggest'])} → {short(r['person'])}"
                     f" · {safe(r['rule'])} · {r['status']}")
    lines.extend(["","## Ajanın bağlam notları","",
                  "Notlar ipuçları sabitlendikten sonra eklendi. Bağımsız insan incelemesi yapılmadı.",""])
    lines.extend(f"- {r['address']} · **{safe(r['raw'])}** · {safe(r['note'])}" for r in result["locative"])
    lines.extend(["","## Kapsam ve kayıtlar","",
                  "19 + 212 = 231 ayrı konum. 69 doğru önerinin 2’si bulunmada, 23’ü karşılaştırmada, "
                  "44’ü bu iki grubun dışında. Önceki 14 ipucu da 231 konumun içinde. "
                  "807 adresin tamamında 89 eski seçimin anahtarları denetlendi. "
                  "Koruma sayısı geçmiş anahtarların korunduğunu ölçer. Yeni bir seçicinin başarımı ölçülmedi.","",
                  f"{len(result['checks'])} yapay sınama geçti. Sol bağlamdaki {t['neighbors']} ayrı yazımın "
                  f"{t['cached']} tanesi için tam önbellek kaydı bulundu. "
                  "TRAIN üzerinde iç geliştirme incelemesi. P21, adaylar, etiketler ve üretim değişmedi. "
                  "Ağ sorgusu, model puanlaması, eğitim, kalibrasyon ve kapalı TEST kullanımı yok.","",
                  "[19 örnek](bulunma_19.tsv) · [212 karşılaştırma](karsilastirma_212.tsv) · "
                  "[231 kişi çifti](kisi_231.tsv) · [Koruma](koruma_69.tsv) · [Değişimler](degisimler.tsv) · "
                  "[Denetimler](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
