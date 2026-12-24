"""P513 kullanıcı koşusu için sonuç raporu."""
from .bag import SECOND,THIRD


def report(result):
    g=result["groups"]
    t=result["totals"]
    def safe(s):
        return str(s).replace("|",r"\|").replace("\r"," ").replace("\n"," ")
    def short(p):
        return {SECOND:"2T",THIRD:"3T","":"—"}[p]
    def yes(flag):
        return "evet" if flag else "hayır"
    lines=["# P513 · İyelik için ek bağlam","",
        f"Yakınlığın kaynakla uyuştuğu 12 ertelemenin {t['recovered']} tanesinde P513 aynı kişiyi önerdi. "
        f"Dört bağlam kontrolünde {t['control_hints']} kişi önerisi çıktı. "
        f"İki türetme örneğinin {t['same_suffix']} tanesinde son iki olay ve son tür uyuştu.","",
        f"213 karşılaştırmada {g['comparison']['lost']} eski uyum kaybı ve "
        f"{g['comparison']['new_conflicts']} yeni uyuşmazlık var. "
        f"69 doğru seçimin {t['correct_kept']} tanesi özgün anahtarıyla korundu. Bu grupta "
        f"{t['guard_conflicts']} çelişki ve {t['guard_unlinked']} doğrudan karşılaştırılamayan ipucu var.","",
        "## Aynı adreslerde kişi ölçümü","",
        "| Grup | Konum | Ölçüm | İpucu | Uyum | İncele | Dayanak yok | Çekimser |",
        "|---|---:|---|---:|---:|---:|---:|---:|"]
    labels=(("pending","Erteleme"),("controls","Bağlam kontrolü"),("paths","Türetme"),
            ("main","Ana"),("comparison","Karşılaştırma"),("pairs","Birleşim"),("correct","Koruma"))
    for k,label in labels:
        r=g[k]
        for field,mode in (("near","Yakınlık"),("previous","P512"),("signal","Yalnız ek ipucu"),("current","P513")):
            q=r[field]
            skip=q.get("öneri yok",0)
            lines.append(f"| {label} | {r['n']} | {mode} | {r['n']-skip} | {q.get('uyum',0)} | "
                         f"{q.get('incele',0)} | {q.get('dayanak yok',0)} | {skip} |")
    lines.extend(["","P513 önceki dolu öneriyi korur. Ek ipucu yalnız başına ayrıca ölçülür. "
                  "Kaynakla farklı kişi inceleme, bağlantısız görünümdeki ipucu dayanak yok olarak sayılır. "
                  "Bağlantısız örnekler doğrudan uyum sayısına eklenmez.","",
                  f"Ek ipucu 231 konumun {g['pairs']['conflicts']} tanesinde P512’nin dolu önerisiyle çelişti. "
                  f"{g['pairs']['extra']} konumda boş kişi alanına ipucu ekledi. "
                  f"Birleşik ölçümde {t['current']} öneri var.","",
                  "## Ana gruptaki 18 konum","",
                  "2T ikinci tekili, 3T üçüncü tekili, çizgi boş öneriyi gösterir. Sağ baş P512’nin adayıdır.","",
                  "| Adres | Yazım | Grup | P512 / Ek / P513 | Gerekçe | Bağlam | Sağ baş | Durum |",
                  "|---|---|---|---|---|---|---|---|"])
    for r in result["main"]:
        persons=" / ".join(short(r[f]) for f in ("previous","signal","person"))
        lines.append(f"| {r['address']} | {safe(r['raw'])} | {r['subgroup']} | {persons} | "
                     f"{safe(r['reason'])} | {safe(r['proof'])} | {safe(r['old_head'])} | {r['status']} |")
    lines.extend(["","## Türetme yolları","",
                  "| Yazım | Kaynak kök | Diğer tabanlar | Kaynak P21’de | Son iki olay ve tür aynı | Doğrudan bağ |",
                  "|---|---|---|---|---|---|"])
    for r in result["paths"]:
        lines.append(f"| {safe(r['raw'])} | {safe(r['source_root'])} | {safe(', '.join(r['via_roots']))} | "
                     f"{yes(r['source_present'])} | {yes(r['same_suffix'])} | {yes(r['direct_path'])} |")
    lines.extend(["","## 213 karşılaştırmada değişen kişi önerileri",""])
    if not result["comparison_changes"]:
        lines.append("P512’ye göre kişi değişimi yok.")
    for r in result["comparison_changes"]:
        lines.append(f"- {r['address']} · {safe(r['raw'])} · {r['old_status']} → {r['status']} · {safe(r['reason'])}")
    lines.extend(["","## Ajanın inceleme notları","","Notlar otomatik ipuçları kaydedildikten sonra eşlendi.",""])
    lines.extend(f"- {r['address']} · **{safe(r['raw'])}** · {safe(r['note'])}" for r in result["main"])
    lines.extend(["","## Kapsam ve dosyalar","",
        "12 erteleme, yakınlık ölçümünün kaynakla uyuştuğu bilinen örneklerden seçildi. Bu grupta tüm "
        "kaynaklar üçüncü tekil. Bu ölçüm bağımsız başarı veya kişi ayrımı doğruluğu sağlamaz. "
        "P512’nin mevcut ipuçlarını korumak tasarım gereğidir. 69 korumanın dördü ana, 21’i karşılaştırma "
        "grubunda ve 44’ü dışarıda. 807 adreste 89 özgün seçim denetlendi.","",
        f"Kullanıcı koşusunda {len(result['checks'])} yapay sınama geçti. TRAIN üzerinde iç inceleme. "
        "P21, etiketler ve üretim sabit. Yeni model, eğitim, kalibrasyon, TDK sorgusu veya kapalı TEST yok.","",
        "[Ana](ana_18.tsv) · [Erteleme](erteleme_12.tsv) · [Bağlam](bag_kontrol_4.tsv) · "
        "[Türetme](turetme_2.tsv) · [Karşılaştırma](karsilastirma_213.tsv) · [Birleşim](kisi_231.tsv) · "
        "[Koruma](koruma_69.tsv) · [Değişimler](degisimler.tsv) · [Kontroller](kontroller.json) · "
        "[Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
