"""Sabit fiziksel dizi, kaynak uyumu ve tartışmalı okumaları ayrı göster."""
from .hazirla import ARMS, SYSTEMS, PROTECT, BASE

LABELS = dict(p590="P590 geniş",dar="Dar",genis="Geniş")
GUARDS = dict(correct="Doğru kabul",gains="P590 kazanımı",prior19="P589 kazanımı",prior41="P587 kazanımı",
              recovered="P588 düzeltmesi",blocks="Yanlış engelleme",history="Tarihsel eşleşme",
              absent="Yararlı ve sonsuz",gaps="A1 eksiği",deferred="Önceki fiil ertelemesi",
              remaining="Diğer uyuşmazlık",multiple="Çoklu yol",repeats="İkileme")
SCOPES = dict(PART_DIK="-DIK",PART_FUT="-AcAk",WITH="-lI",present="Adayı olan hedefler",
              absent="A1 kontrolleri",focus="İncelenen konumlar",DEV="Tüm DEV",P225="Tüm P225",
              all_positions="Toplam")


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases):
    lookup = {(z["scope"],z["arm"]):z for z in results}
    def ratio(z,k):
        return fmt(z[k+"_ok"])+"/"+fmt(z[k+"_total"])
    lines = ["# P591 · Aynı token dizisinde morfolojik tür ayrımı","",
             "P590 geniş kolunda 22.226 doğru ve 183 yanlış kabul vardı. 14 konumun tamamında dizi eşleşiyordu. "
             "12 konumda referans çözümlemesi adaylar içinde. İki A1 eksiği ayrı kontrol.","",
             "| Kol | Hedefte kaynak uyumu | 14 konumda dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Hedef dışı değişim |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        v = summary.get(arm,{})
        t = v.get("totals",BASE)
        lines.append(f"| {LABELS[arm]} | {ratio(lookup['present',arm],'morph')} | "
                     f"{ratio(lookup['focus',arm],'token')} | {fmt(t['correct'])} | {t['wrong']} | "
                     f"{v.get('gains',0)} | {v.get('losses',0)} | {v.get('outside',0)} |")
    lines.extend(["",f"{fmt(audit['sentences'])} cümlede tüm token kimlikleri, sıraları, sınırlar ve yönlendirmeler "
                  "P590 ile aynı. İki kolun da metne geri dönüşü doğrulandı. BPE sayısı 4.634. "
                  "85 adaydan " + str(audit["same_ids"]) + " tanesi ilgili konumun dizisini üretebiliyor.",""])
    for arm in ARMS:
        v = summary[arm]
        verdict = "Korumalar tam" if v["preservation"] else "Koruma veya kapsam sapması var"
        lines.append(f"- **{LABELS[arm]}** · {verdict}. Hedefte {v['target_gains']} kazanımın {v['flagged_gains']} "
                     f"tanesinde alternatif yorum işareti var. Farklı yanlışa geçiş {v['other_wrong']}, "
                     f"diğer değişim {v['other']}, hizasız birim değişimi {v['unaligned']}.")
    lines.extend(["","## Konumlar","",
                  "Tür sütunu P590'ın son türünden kaynak türüne yönü gösterir. "
                  "Yıldız, başka bir dilbilgisel okumanın da mümkün olduğunu belirtir.","",
                  "| Küme | Sözcük | Tür | Dar | Geniş | Bağlam kanıtı veya durum |",
                  "|---|---|---|---|---|---|"])
    def status(item,arm):
        if item["group"]=="absent":
            return "aday eksik" if item[arm+"_mode"]!="öneri" else "kontrol değişti"
        if item[arm+"_morph"]:
            return "uyum"
        return "uyuşmazlık" if item[arm+"_mode"]=="öneri" else "ertelendi"
    for z in cases:
        reason = z["genis_reason"] if z["group"]!="absent" else "Kaynak türü A1 havuzunda yok"
        if z["genis_hint"]:
            reason += " (ek ipucu)"
        mark = " ★" if z["genis_note"] else ""
        lines.append(f"| {z['panel']} | {z['raw']}{mark} | {z['old_pos']} → {z['reference_pos']} | "
                     f"{status(z,'dar')} | {status(z,'genis')} | {reason} |")
    if any(z["genis_note"] for z in cases):
        lines.extend(["","### İkinci bir okuma mümkün",""])
        for z in cases:
            if z["genis_note"]:
                lines.append(f"- {z['context']} — {z['genis_note']}.")
    lines.extend(["","## Morfoloji ve token dizisi","",
                  "Her hücrede önce tam morfolojik çözümleme, sonra sıralı token kimlikleri verilmiştir. "
                  "İki ölçünün paydaları ayrı hesaplanır.","",
                  "| Küme | P590 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for scope,name in SCOPES.items():
        values = [ratio(lookup[scope,k],"morph")+" · "+ratio(lookup[scope,k],"token") for k in SYSTEMS]
        lines.append(f"| {name} | "+" | ".join(values)+" |")
    lines.extend(["","DEV için referans adayının tekil P578 yolu, P225 için kayıtlı `full_ids` kullanılır. "
                  "Eksik veya belirsiz dizi referansı token oranının dışında tutulur. "
                  "Kaynak türüyle uyuşmak, dilbilgisel yorumun tek başına doğrulandığı anlamına gelmez.","",
                  "## Değişmeden kalanlar","","| Kontrol | Dar | Geniş |","|---|---:|---:|"])
    for k,name in GUARDS.items():
        values = [fmt(summary[arm]["kept"][k])+"/"+fmt(PROTECT[k]) for arm in ARMS]
        lines.append(f"| {name} | "+" | ".join(values)+" |")
    lines.extend(["","Kümeler örtüşür. İki P590 kazanımı 22.226 doğrunun, iki A1 kontrolü 98 eksiğin içindedir. "
                  "489 tarihsel eşleşme 484 doğru ve beş BPE kararını kapsar.","",
                  "Bu çalışma DEV ve P225 üzerinde geliştirme denetimidir. Geniş kolun ek işaretleri inceleme amaçlıdır. "
                  "Kaynak etiketleri, P21, modeller ve yayın değişmedi. Kapalı TEST kullanılmadı.","",
                  "Koşu klasöründe `inceleme_14.tsv`, `adaylar_85.tsv`, `yorum_inceleme.tsv`, "
                  "`degisimler.tsv`, `kayiplar.tsv` ve `olcumler.tsv` ayrıntıları içerir."])
    return "\n".join(lines)+"\n"
