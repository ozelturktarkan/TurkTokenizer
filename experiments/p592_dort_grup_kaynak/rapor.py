"""P592 karşılaştırması ve kaynak yorumlarının ayrı dökümü."""
from .hazirla import BASE,ARMS,SYSTEMS,PROTECT
from .olcum import CATEGORIES

GUARDS = dict(correct="Doğru kabul",token="Doğru token dizisi",gains="P591 kazanımı",
              flagged="P591 alternatif yorum",prior2="P590 kazanımı",prior19="P589 kazanımı",
              prior41="P587 kazanımı",recovered="P588 düzeltmesi",blocks="Engelleme",
              history="Tarihsel eşleşme",gaps="A1 eksiği",multiple="Çoklu yol")
ARMLABEL = dict(p591="P591 geniş",dar="Dar",genis="Geniş")
GROUP = dict(root="Kök",pos="Tür",suffix="Ek zinciri",repeats="İkileme")


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases):
    data = {(x["scope"],x["arm"]):x for x in results}
    def pair(k,arm):
        z = data[k,arm]
        return f"{fmt(z['morph_ok'])}/{fmt(z['morph_total'])} · {fmt(z['token_ok'])}/{fmt(z['token_total'])}"
    lines = ["# P592 · Dört grupta bağlam ve kaynak denetimi","",
             "P591 geniş kolundaki 64 uyuşmazlık 61 cümleye yayılıyor. "
             "393 adayın incelendiği bu grupta başlangıçta hem tam çözümleme hem token dizisi farklıydı.","",
             "| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        v = summary.get(arm,{})
        z,t = data["focus",arm],v.get("totals",BASE)
        lines.append(f"| {ARMLABEL[arm]} | {z['morph_ok']}/64 | {z['token_ok']}/64 | {fmt(t['correct'])} | "
                     f"{t['wrong']} | {v.get('gains',0)} | {v.get('losses',0)} | "
                     f"{v.get('token_gains',0)} | {v.get('token_losses',0)} |")
    lines.append("")
    for arm,v in summary.items():
        state = "Tüm korumalar sağlandı" if v["preservation"] else "Koruma veya kapsam sapması var"
        lines.append(f"- **{ARMLABEL[arm]}** · {state}. Hedefte {v['target_gains']} kazanım, hedef dışında "
                     f"{v['outside']} değişiklik, {v['other_wrong']} farklı yanlış, {v['other']} diğer değişim "
                     f"ve {v['unaligned']} hizasız birim değişimi var.")
    lines.extend(["","## Grup ve panel sonuçları","",
                  "Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.","",
                  "| Küme | P591 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for k,label in dict(**GROUP,focus="Hedef",DEV="DEV",P225="P225",all_positions="Toplam").items():
        lines.append(f"| {label} | "+" | ".join(pair(k,a) for a in SYSTEMS)+" |")
    lines.extend(["","DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. "
                  "Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. "
                  "Her iki kolun çıktıları özgün metne geri çözüldü.","",
                  "## Kaynak etiketlerini inceleme","",
                  "Codex'in ön değerlendirmesi kararlar kapatıldıktan sonra ölçüme eklendi. "
                  "Şüpheli kayıtlar ana sayımlarda kalır. Bir etiketle uyum, tek başına dilbilgisel doğrulama sağlamaz.","",
                  "| İnceleme taslağı | Konum | Dar uyum | Geniş uyum |","|---|---:|---:|---:|"])
    for k,label in CATEGORIES.items():
        lines.append(f"| {label} | {audit['source_categories'].get(k,0)} | "
                     f"{data[k,'dar']['morph_ok']} | {data[k,'genis']['morph_ok']} |")
    lines.extend(["","Olası kaynak hatası örnekleri aşağıda. 64 gerekçenin tamamı kaynak_ayrimi.tsv içinde.",""])
    seen = set()
    for z in cases:
        if z["category"]=="S" and z["group"] not in seen:
            lines.append(f"- **{z['raw']}** · {z['review_note']}")
            seen.add(z["group"])
    lines.extend(["","## Hedefte değişen seçimler",""])
    updates = [z for z in cases if any(z[k+"_choice"]!=z["p591_choice"] for k in ARMS)]
    if not updates:
        lines.append("Hedeflerde değişiklik yok.")
    for z in updates:
        lines.append(f"- **{z['raw']}** ({z['panel']}, {GROUP[z['group']]}) · Dar {z['dar_effect']}, "
                     f"geniş {z['genis_effect']}. {z['genis_reason']}. {z['category_name']}.")
    lines.extend(["","## Koruma denetimi","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for k,label in GUARDS.items():
        cols = [fmt(summary[a]["kept"][k])+"/"+fmt(PROTECT[k]) for a in ARMS]
        lines.append(f"| {label} | "+" | ".join(cols)+" |")
    lines.extend(["","Kümeler örtüşür. Önceki 12 kazanım doğru kabullerin, yedi tartışmalı yorum bu kazanımların içindedir. "
                  "Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. "
                  "Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.","",
                  "DEV ve P225 geliştirme kayıtlarıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok."])
    return "\n".join(lines)+"\n"
