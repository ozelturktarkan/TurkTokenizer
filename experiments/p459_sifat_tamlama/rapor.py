"""Doğal karşılaştırmayı ve bağımsız olmayan bağlam tercihlerini raporla."""
def report(result):
    totals=result["totals"]
    side=result["controls"]
    cmp=result["comparison"]
    rows=result["rows"]
    joint=totals["stages"]["ortak"]
    def verdict(v):
        if not v["branch"]:
            return "erteleme"
        if not v["typed"]:
            return "tür farkı"
        if not v["left"]:
            return "sol yol farkı"
        if not v["head"]:
            return "baş farkı"
        return "tek çift" if v["single"] else "çoklu uyum"
    def show(seq):
        return ", ".join(seq) or "yok"
    labels={"olcu_rakibi":"ölçü öbeği","kalip_rakibi":"kalıp olasılığı","derece":"derece zarfı",
            "derece_ve_turetim":"türetim belirsiz","yalin_ad_ve_farkli_hal":"başka hâlde tekrar",
            "esgudum_ve_zarf":"eşgüdüm ve zarf","tur_acik":"tür belirsiz",
            "farkli_bas_ve_zarf":"farklı baş ve zarf","ayni_bas_derece":"aynı baş ve derece"}
    lines=["# P459 · Sıfat nitelemesi ve belirtisiz ad tamlaması","",
           f"19 konumda ortak kural {joint['proposals']} öneri verdi, {joint['deferred']} kararı erteledi. "
           f"Sol tür uyumu {joint['typed']}/19, tam kaynak çifti {joint['pair']}/19, tek çift {joint['single']}/19. "
           f"{joint['wrong_type']} öneride sol tür kaynaktan ayrıldı.",
           "", "## Aynı konumlarda koşullar","",
           "| Koşul | Sıfat | Ad | Erteleme | Tür uyumu | Tür farkı | Sol yol | Sağ yol | Çift | Tek çift |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for mode,name in (("sifat","Yalnız sıfat varsayımı"),("ad","Yalnız ad varsayımı"),("yerel","Yerel derece"),
                      ("ortak","Ortak"),("genis","Geniş karşılaştırma")):
        x=totals["stages"][mode]
        lines.append(f"| {name} | {x['by_branch']['K01.1']} | {x['by_branch']['K03.3']} | "+
                     " | ".join(str(x[k]) for k in ("deferred","typed","wrong_type","left","head","pair","single"))+" |")
    lines += ["", "Sol tür, kaynak anahtarının son türüyle karşılaştırılır. Tam çiftte iki kaynak anahtarı da "
              "öneride bulunur. Tek çiftte her iki tarafta birer yol kalır. Geniş karşılaştırma ayrı tutulur.",
              "", "## Ortak kuralın gruplara göre sonucu","",
              "| Grup | Konum | Tür uyumu | Tür farkı | Çift | Erteleme |","|---|---:|---:|---:|---:|---:|"]
    for name,x in (("P458 ertelemeleri",cmp["by_group"]["erteleme"]),("Ek konumlar",cmp["by_group"]["ek"]),
                   ("Kaynak sıfat",cmp["by_type"]["K01.1"]),("Kaynak ad",cmp["by_type"]["K03.3"])):
        v=x["ortak"]
        lines.append(f"| {name} | {v['total']} | {v['typed']} | {v['wrong_type']} | {v['pair']} | {v['deferred']} |")
    lines += ["", "İlk iki satır ile son iki satır aynı 19 konumu farklı biçimde gruplar.",
              "", "## Konumlar","",
              "| Baş adresi | Sözcükler | Kaynak türü | Ortak | Gerekçe | Sonuç | Geniş |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        v=r["scores"]["ortak"]
        lines.append(f"| {r['position']} | {r['left_raw']} {r['raw']} | {r['expected']} | {v['branch'] or '—'} | "
                     f"{labels[v['reason']]} | {verdict(v)} | {r['scores']['genis']['branch'] or '—'} |")
    lines += ["", "## Dayanak ve koruma","",
              f"- Tek bir dış cümle çıkarıldığında ortak kararı değişen konumlar {show(cmp['sensitivity']['ortak'])}. "
              f"Geniş karşılaştırmada {show(cmp['sensitivity']['genis'])}. Dayanak adresleri ayrı kayıtta.",
              f"- P458 baş kümesinde kaynak yolu bulunmayan konumlar {show(totals['head_differences'])}. "
              f"Üç teknik ad için P349’un önerdiği baş yolu ortak kararda {totals['prior_349']}/3 kez yer aldı. "
              "Bu ölçüm kaynak çifti sayısına eklenmedi.",
              f"- P458’in {totals['kept']}/3 ana önerisi ve {len(side['extras'])} ek önerisi korundu. "
              f"Dış baş uyumu {totals['outer']}/2. Altı eski üçlü fiziksel adaylar içinde kaldı.",
              f"- {side['retained']} sözcükte fiziksel adaylar değişmedi. {len(result['checks'])} yapay sınama geçti. "
              "İki ‘belirtmedikçe’ kaydındaki sınır sorunu ayrıca saklandı.",
              "", "Tek TRAIN belgesinde geliştirme incelemesi. Kaynak türü, öbeğin gerçek ilişkisini tek başına doğrulamaz. "
              "P21 ve etiketler sabit. Bağımsız değerlendirme, eğitim, kalibrasyon ve kapalı TEST yok.",
              "", "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Aşamalar](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
