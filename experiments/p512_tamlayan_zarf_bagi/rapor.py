"""Kullanıcı koşusunun Türkçe özeti."""
from .bag import SECOND,THIRD


def report(result):
    t=result["totals"]
    groups=result["groups"]
    def short(value):
        return {SECOND:"2T",THIRD:"3T","":"—"}[value]
    def safe(s):
        return s.replace("|",r"\|").replace("\r"," ").replace("\n"," ")
    g=groups["main"]
    def hints(g,col):
        return g["n"]-g[col].get("öneri yok",0)
    a=groups["adverb"]
    lines=["# P512 · Tamlayan, zarf ve fiilimsi","",
        f"46 ana konumda P511’de {hints(g,'previous')}, yakınlık ölçümünde {hints(g,'near')}, "
        f"P512’de {hints(g,'current')} kişi ipucu var. P512’de {g['current'].get('uyum',0)} uyum, "
        f"{g['current'].get('incele',0)} uyuşmazlık ve {g['current'].get('dayanak yok',0)} "
        "doğrudan karşılaştırılamayan ipucu kaydedildi.","",
        f"10 zarf bağlamında {hints(a,'current')} kişi ipucu ve "
        f"{a['links'].get('ilerideki fiilimsi',0)} olası fiilimsi bağlantısı bulundu. "
        f"185 karşılaştırmada {groups['comparison']['old_hits_lost']} eski uyum kaybı var.","",
        f"{t['correct_kept']}/69 doğru seçim özgün anahtarıyla korundu. Bu grupta "
        f"{t['guard_conflicts']} çelişki ve {t['guard_unlinked']} karşılaştırılamayan kişi ipucu var.","",
        "## Aynı adreslerde üç ölçüm","",
        "Yakınlık ölçümü, soldaki olası ilgiye dayanarak üçüncü kişi önerir. Kişi zamirleri ve "
        "dönüşlülükte önceki ipucu korunur. P512 sözcük türlerini ve sağdaki fiilimsiyi de inceler.","",
        "| Grup | Konum | Ölçüm | İpucu | Uyum | İncele | Dayanak yok | Çekimser |",
        "|---|---:|---|---:|---:|---:|---:|---:|"]
    labels=(("rival","Tamlayan"),("adverb","Zarf"),("main","Ana"),("comparison","Karşılaştırma"),
            ("pairs","Birleşim"),("correct","Koruma"))
    for k,title in labels:
        r=groups[k]
        for field,mode in (("previous","P511"),("near","Yakınlık"),("current","P512")):
            q=r[field]
            lines.append(f"| {title} | {r['n']} | {mode} | {hints(r,field)} | {q.get('uyum',0)} | "
                         f"{q.get('incele',0)} | {q.get('dayanak yok',0)} | {q.get('öneri yok',0)} |")
    lines.extend(["","Kaynakla aynı kişi uyum, farklı kişi inceleme olarak sayılır. Dayanak yok sütununda "
                  "öneri bulunan ama kaynak ad görünümüne bağlanmayan kayıtlar yer alır. "
                  "Öneri yoksa zarf veya fiilimsi ipucu bulunsa da kişi bakımından çekimser sayılır.","",
                  "## P511’den geçiş","",
                  "| Grup | Yeni | Aynı kişi | Geri çekilen | Kişi değişti | Eski uyum kaybı | Yeni uyuşmazlık |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for k,title in labels:
        r=groups[k]
        q=r["changes"]
        lines.append(f"| {title} | {q.get('yeni',0)} | {q.get('sürdü',0)} | {q.get('geri çekildi',0)} | "
                     f"{q.get('kişi değişti',0)} | {r['old_hits_lost']} | {r['new_conflicts']} |")
    lines.extend(["","## 46 ayrı konum","",
                  "T tamlayan grubunu, Z zarf grubunu gösterir. T+Z ortak adrestir. "
                  "2T ikinci tekil, 3T üçüncü tekil, çizgi ise kişi önerisi yok anlamına gelir. "
                  "Sağdaki aday bir olasılıktır. Fiilimsi bağlantısının doğruluğu ayrıca etiketlenmedi.","",
                  "| Adres | Grup | Yazım | P511 / Yakınlık / P512 | Bağ | Gerekçe | Sağ aday | Kişi durumu |",
                  "|---|---|---|---|---|---|---|---|"])
    for r in result["main"]:
        mark="T+Z" if r["adverb_group"] and r["rival"] else "Z" if r["adverb_group"] else "T"
        values=" / ".join(short(r[k]) for k in ("previous","proximity","person"))
        lines.append(f"| {r['address']} | {mark} | {safe(r['raw'])} | {values} | {r['attachment']} | "
                     f"{safe(r['reason'])} | {safe(r['head'])} | {r['status']} |")
    lines.extend(["","## 185 karşılaştırmada değişen kişi önerileri",""])
    if not result["comparison_changes"]:
        lines.append("Kişi önerisi değişmedi.")
    for r in result["comparison_changes"]:
        lines.append(f"- {r['address']} · {safe(r['raw'])} · {short(r['previous'])} → {short(r['person'])}"
                     f" · {r['old_status']} → {r['status']} · {safe(r['reason'])}")
    lines.extend(["","## Ajanın inceleme notları","","Notlar otomatik kararlar sabitlendikten sonra eşlendi.",""])
    lines.extend(f"- {r['address']} · **{safe(r['raw'])}** · {safe(r['note'])}" for r in result["main"])
    lines.extend(["","## Kapsam","",
        "37 + 10 − 1 = 46 ana konum. 185 karşılaştırma ile 231 kişi çifti konumu var. "
        "69 koruma adresinin 6’sı ana grupta, 19’u karşılaştırmada, 44’ü ikisinin dışında. "
        "807 konumda 89 eski seçim denetlendi. Koruma eski anahtarların sabit kaldığını ölçer.","",
        f"{len(result['checks'])} yapay sınama geçti. {t['neighbors']} yazımın {t['cached']} tanesinde tam "
        "aday kaydı var. TRAIN üzerinde iç geliştirme incelemesi. Bağımsız insan doğrulaması, model puanlama, "
        "eğitim, kalibrasyon, etiket değişikliği, ağ sorgusu ve kapalı TEST kullanımı yok.","",
        "[46 ana](ana_46.tsv) · [37 tamlayan](tamlayan_37.tsv) · [10 zarf](zarf_10.tsv) · "
        "[185 karşılaştırma](karsilastirma_185.tsv) · [231 konum](kisi_231.tsv) · [69 koruma](koruma_69.tsv) · "
        "[Kişi değişimleri](degisimler.tsv) · [Kontroller](kontroller.json) · [Sonuç](result.json) · "
        "[Makbuz](receipt.json)",""])
    return "\n".join(lines)
