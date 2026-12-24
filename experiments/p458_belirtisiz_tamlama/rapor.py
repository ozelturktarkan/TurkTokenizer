"""K03.3 için baş adayı, sol ad ve iki uçtaki kaynak uyumunu ayır."""
def report(result):
    totals=result["totals"]
    side=result["controls"]
    stats=result["comparison"]
    joint=totals["stages"]["ortak"]
    scope={"yerel":"yerel baş","ki_oncesi":"-ki öncesindeki baş","ust_bas":"üst baş adayı",
           "ic_ve_dis":"iç ve dış baş","ilgi_acik":"dış baş açık","belirtme_rakibi":"belirtme rakibi",
           "acik_ilgi":"açık ilgi","yalin_ad_yok":"yalın ad yok","kapsam_disi":"kapsam dışı",
           "taban_veya_hal_belirsiz":"taban veya hâl açık"}
    def mark(value):
        return "evet" if value else "hayır"
    def show(seq):
        return ", ".join(seq) or "yok"
    lines=["# P458 · Belirtisiz ad tamlaması","",
           f"Ortak koşul 15 ana konumda {joint['proposed']} K03.3 önerisi verdi. "
           f"İki kaynak anahtarı {joint['pair']} öneride birlikte bulundu. "
           f"{joint['single']} tek çift ve {joint['deferred']} erteleme var. "
           f"İki ayrı kontrolde dış baş uyumu {totals['control_outer']}/2.",
           "", "## Koşullar", "",
           "| Koşul | Öneri | Baş uyumu | Çift uyumu | Tek çift | Sol farkı | Baş farkı | Erteleme |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m,label in (("bicim","Koşullu biçim"),("sinir","Öbek sınırı"),("ortak","Ortak"),
                    ("tekrar","Ayrı tekrar varsayımı")):
        v=totals["stages"][m]
        lines.append("| "+label+" | "+" | ".join(str(v[k]) for k in
                     ("proposed","head","pair","single","left_diff","head_diff","deferred"))+" |")
    lines += ["", "Baş uyumu sağdaki sözcüğün kaynak anahtarını arar. Çift uyumunda sol adın tam kaynak yolu da gerekir. "
              "Tek çiftte her iki uçta birer yol kalır. Sol ve baş farkları aynı konumda görülebilir. "
              "Kaynak etiketleri tek başına bir tamlama ilişkisini doğrulamaz.",
              "", "## Aileler", "",
              "| Öbek | Ana | Ortak öneri | Çift uyumu | Tekrar varsayımıyla öneri | Varsayımda sol farkı |",
              "|---|---:|---:|---:|---:|---:|"]
    for group,stages in stats["by_group"].items():
        a,b=stages["ortak"],stages["tekrar"]
        lines.append(f"| {group} | {a['total']} | {a['proposed']} | {a['pair']} | {b['proposed']} | {b['left_diff']} |")
    lines += ["", f"Sol ad adaylarında kaynak uyumu {totals['left_noun']}/15, sıfat rakiplerinde {totals['left_adj']}/15. "
              f"Ad ve sıfat seçenekleri {totals['adj_rival']} konumda birlikte incelendi. "
              f"Ayrı varsayımın eklediği konumlar {show(stats['changes']['tekrar']['added'])}.",
              "", "## Ana konumlar", "",
              "| Adres | Sözcükler | Kapsam | Başka metin ve hâl kayıtları | Ortak yol | Çift uyumu | Gerekçe |",
              "|---|---|---|---:|---:|---|---|"]
    reasons={"yalin_ad_ve_tekrar":"yalın ad ve tekrar","sol_tur_rakibi":"sol tür belirsiz",
             "baska_baglam_yok":"tekrar yok",**scope}
    for r in result["rows"]:
        v=r["scores"]["ortak"]
        status=mark(v["pair"]) if v["n"] else "—"
        lines.append(f"| {r['position']} | {r['left_raw']} {r['raw']} | {scope[r['predicted_scope']]} | "
                     f"{len(r['refs'])} | {v['n']} | {status} | {reasons[r['reason']]} |")
    lines += ["", "## İki ayrı kontrol",""]
    for r in side["separate"]:
        outer=r["actual_outer"] or {}
        lines.append(f"- {r['position']} · “{r['left_raw']} {r['raw']}” için {scope[r['predicted_scope']]}. "
                     f"Dış baş önerisi {outer.get('raw','yok')}, beklenen adresteki kaynak uyumu {mark(r['outer_ok'])}. "
                     f"İç baş için ortak koşulda {r['scores']['ortak']['n']} yol kaldı.")
    g=side["genitive"]
    lines += ["", f"Kontrollerde taslak öbek kapsamı {totals['control_scope']}/2 kez eşleşti. "
              "İki konum ana ölçüme ve tekrar tanıklarına katılmadı. "
              f"P457’den devralınan “tarihin verilerini” ilgi kontrolünde K03.3 önerisi {mark(g['proposal'])}.",
              "", "## Koruma", "",
              f"- P457’nin altı konumunda öbek sınırından sonra eski üç yolun birlikte kaldığı konum sayısı {totals['previous_three']}. "
              "Bu dal ad veya sahip sayısı seçmez.",
              f"- {totals['source_kept']}/15 kaynak yolu ve {side['retained']} sözcüğün adayları korundu. "
              f"Önceki 51 ayrı adreste K03.3 önerileri {show(side['other_proposals'])}.",
              f"- {totals['extra']} ek öneri puanlanmadı. {len(result['checks'])} yapay birim sınaması geçti. "
              "Önceki koşuların kayıtları okundu.",
              "", "Tek TRAIN belgesinin geliştirme verisi. P21 ve etiketler sabit. Bağımsız değerlendirme, eğitim, kalibrasyon ve kapalı TEST yok.",
              "", "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Aşamalar](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
