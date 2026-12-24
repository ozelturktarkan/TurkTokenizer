"""P460 · Anlam önerilerini kaynak tür ve yol uyumundan ayrı raporla."""
from .anlam import MODES,LOG,FREQ,MEASURE,WAIT,OUT

NAMES={LOG:"teknik kayıt",FREQ:"sıklık",MEASURE:"ölçü",WAIT:"erteleme",OUT:"kapsam dışı",
       "kosut_ad":"koşut ad","sayilan_ad":"sayılan ad"}
STAGES=("Yalnız yerel","Ortak","Sıklık cümleleri hariç","Koşut ad cümleleri birlikte hariç",
        "Sayılan ad cümleleri hariç","İki tür ad tanığı da hariç","Eşgüdüm cümleleri hariç")
REASONS={"zaman_turetimi_yok":"zaman türetimi yok","sure_ve_kayit":"süre veya kayıt",
         "belirleyici_ve_sayi":"belirleyici veya sayı","sure_siniri":"süre sınırı",
         "alan_kaniti_yok":"alan belirsiz","sayinin_kapsami":"sayı kapsamı açık",
         "bagimsiz_ad_yok":"dış ad tanığı yok","ortak_eylem":"eşgüdüm ve eylem",
         "teknik_eylem":"teknik eylem","karsit_sayi_ve_hal":"karşıt sayı ve farklı hâl",
         "farkli_hal":"farklı hâl","yetersiz_baglam":"bağlam yetersiz"}


def report(result):
    stats=result["comparison"]
    t=result["totals"]
    group=stats["groups"]
    main=group["ana"]["ortak"]
    def show(seq):
        return ", ".join(seq) or "yok"
    def counts(v):
        return " | ".join(str(v[k]) for k in (LOG,MEASURE,FREQ,WAIT,OUT))
    lines=["# P460 · Sıklık, teknik kayıt ve ölçü","",
           f"11 ana konumda {main[LOG]} teknik kayıt, {main[MEASURE]} ölçü, {main[FREQ]} sıklık önerisi, "
           f"{main[WAIT]} erteleme ve {main[OUT]} kapsam dışı konum var. "
           f"Tek dış cümle çıkarılınca anlamı değişen konum sayısı {t['sensitive']}.",
           "", "Sayılar anlam önerilerini gösteriyor. Bağımsız anlam etiketi yok. Sekiz karşılaştırma konumu ve "
           "dış dayanaklar 11 ana konuma eklenmedi. Sıklık işareti kendi konumunda ölçüldü.",
           "", "## 11 ana konum ve dış dayanaklar","",
           "| Koşul | Kayıt | Ölçü | Sıklık | Erteleme | Kapsam dışı | Ortaktan farklı |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for mode,title in zip(MODES,STAGES):
        n=len(stats["affected"].get(mode,[]))
        lines.append(f"| {title} | {counts(group['ana'][mode])} | {n} |")
    lines+=["", "## Doğal bağlam kontrolleri","",
            "| Aranan kanıt | Konum | Bulunan |","|---|---|---|"]
    for wanted,values in stats["probes"].items():
        for k,observed in values.items():
            lines.append(f"| {NAMES[wanted]} | {k} | {NAMES.get(observed,'yok')} |")
    lines+=["",f"- Sıklık cümlesine duyarlı sol tür kararları P459 ortak koşulda {len(stats['prior_frequency']['ortak'])}, "
            f"geniş koşulda {len(stats['prior_frequency']['genis'])}. P460 anlam değişikliği {len(stats['affected']['siklik_haric'])}. "
            "P459 türü, P460 anlamı ölçüyor.",
            f"- İki koşut ad cümlesi birlikte dışarıda tutulduğunda değişenler {show(stats['affected']['kosut_haric'])}."]
    for sid,changed in stats["paired_sids"].items():
        lines.append(f"- Yalnız {sid} çıkarıldığında değişenler {show(changed)}.")
    for tag,title in (("ana","11 ana konum"),("karsilastirma","Sekiz karşılaştırma konumu")):
        lines+=["","## "+title,"","| Baş | Sözcükler | P459 ortak | P460 anlam | Gerekçe | Duyarlı olduğu cümle |",
                "|---|---|---|---|---|---|"]
        for row in result["rows"]:
            if row["group"]!=tag:
                continue
            v=row["stages"]["ortak"]
            lines.append(f"| {row['position']} | {row['left_raw']} {row['raw']} | {row['prior_common'] or '—'} | "
                         f"{NAMES[v['sense']]} | {REASONS[v['reason']]} | {show(row['changed'])} |")
    lines+=["","## Önceki kararlar","",
            "Bu üç satır aynı 19 konumu P459 kararlarına göre yeniden gruplar. P460 geçmiş tür seçimini değiştirmedi.",
            "", "| P459 | Kayıt | Ölçü | Sıklık | Erteleme | Kapsam dışı |", "|---|---:|---:|---:|---:|---:|"]
    for key,title in (("onceki_ortak","Altı ortak"),("onceki_ek","Dokuz geniş ek"),("onceki_acik","Dört açık")):
        lines.append(f"| {title} | {counts(group[key]['ortak'])} |")
    lines+=["",f"Önceki üç ana ve {t['protected_extras']} ek öneri, {t['outer']}/2 dış baş ve altı sayı üçlüsü korundu. "
            f"{len(result['checks'])} yapay sınama geçti. {t['traces']} sözcükte adaylar sabit.",
            "", "Tek TRAIN belgesi üzerinde geliştirme incelemesi. Seçiciye, üretime veya kaynak etiketlerine uygulama yok. "
            "Eğitim, kalibrasyon ve kapalı TEST yok.","",
            "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · "
            "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
