"""P593 · Ölçüm, üçüncü okumalar ve koruma sonuçları."""
from .hazirla import BASE,ARMS,SYSTEMS,PROTECT
from .olcum import CATEGORIES,path

GUARDS = dict(correct="Doğru kabul",token="Doğru token dizisi",gains="P592 kazanımı",prior12="P591 kazanımı",
              flagged7="P591 alternatif yorum",prior2="P590 kazanımı",prior19="P589 kazanımı",
              prior41="P587 kazanımı",recovered="P588 düzeltmesi",blocks="Engelleme",
              history="Tarihsel eşleşme",suspect="Kaynak şüphesi",gaps="A1 eksiği",multiple="Çoklu yol")
ARMLABEL = dict(p592="P592 geniş",dar="Dar",genis="Geniş")


def reading(key):
    p = path(key)
    return " + ".join([p.root,*p.tags])+" → "+p.end


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases):
    data = {(x["scope"],x["arm"]):x for x in results}
    def pair(k,arm):
        z = data[k,arm]
        return f"{fmt(z['morph_ok'])}/{fmt(z['morph_total'])} · {fmt(z['token_ok'])}/{fmt(z['token_total'])}"
    lines = ["# P593 · Bağlam ve üçüncü okuma denetimi","",
             f"P592 geniş kolundaki 14 konum için 129 çözümleme, {audit['path_count']} fiziksel yol ve "
             f"konum bazında {audit['sequences']} farklı token dizisi karşılaştırıldı. "
             "Her hedefte başlangıçta hem kaynak çözümlemesi hem dizi farklıydı.","",
             "| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        v = summary.get(arm,{})
        z,t = data["focus",arm],v.get("totals",BASE)
        lines.append(f"| {ARMLABEL[arm]} | {z['morph_ok']}/14 | {z['token_ok']}/14 | {fmt(t['correct'])} | "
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
                  "| Küme | P592 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for k,label in dict(**CATEGORIES,focus="Hedef",shared="Paylaşılan referans dizisi",suspect="41 ayrı kontrol",DEV="DEV",P225="P225",all_positions="Toplam").items():
        lines.append(f"| {label} | "+" | ".join(pair(k,a) for a in SYSTEMS)+" |")
    lines.extend(["","DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. "
                  "Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. "
                  "Her iki kolun çıktısı da özgün metne geri çözüldü."])
    lines.extend(["","## Üçüncü okuma incelemesi","",
                  "Öneriler bağlamı tartışmak için ayrıldı. Hiçbiri kazanım sayısına veya seçimlere eklenmedi.",""])
    for z in cases:
        if z["group"]!="I":
            continue
        lines.extend([f"### {z['raw']}","",z["context"],"",
                      f"- Taban · {reading(z['p592_choice'])}",
                      f"- Kaynak · {reading(z['reference'])}",
                      f"- İkisi dışındaki aday sayısı {z['other_keys']}."])
        for item in z["diagnostics"]:
            hint = " (komşu ipucuyla)" if item["hint"] else ""
            lines.append(f"- İnceleme · {reading(item['key'])}. {item['reason']}{hint}. Token yolları {item['paths']}.")
        if not z["diagnostics"]:
            lines.append(f"- {z['third_status'].capitalize()}. {z['genis_reason']}.")
        lines.append("")
    lines.extend(["## Aynı diziye giden adaylar",""])
    for z in cases:
        if len(z["ref_peers"])<2:
            continue
        lines.append(f"**{z['raw']}** için {len(z['ref_peers'])} aday aynı kaynak dizisini üretiyor. "
                     "Dizi eşleşmesi tek başına birini seçmeye yetmez.")
        lines.extend("- "+reading(k) for k in z["ref_peers"])
        if z["comma_right"]:
            lines.append("Virgül sonrası · "+" ".join(z["comma_right"]))
        lines.append("")
    lines.extend(["## On dört konum","","| Sözcük | Küme | Aday | Dar | Geniş | Geniş kol gerekçesi |",
                  "|---|---|---:|---|---|---|"])
    for z in cases:
        def state(k):
            return z[k+"_effect"] if z[k+"_effect"]!="aynı" else z[k+"_mode"]
        lines.append(f"| {z['raw']} | {CATEGORIES[z['group']]} | {z['candidate_count']} | "
                     f"{state('dar')} | {state('genis')} | {z['genis_reason']} |")
    lines.extend(["","## Koruma denetimi","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for k,label in GUARDS.items():
        cols = [fmt(summary[a]["kept"][k])+"/"+fmt(PROTECT[k]) for a in ARMS]
        lines.append(f"| {label} | "+" | ".join(cols)+" |")
    lines.extend(["","Kümeler örtüşür. Dokuz P592 kazanımı önceki doğruların içindedir. 41 kaynak şüphesi ana ölçümde kalır. "
                  "Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. "
                  "Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.","",
                  "DEV ve P225 geliştirme kayıtlarıdır. Gerekçeler inceleme taslağıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok."])
    return "\n".join(lines)+"\n"
