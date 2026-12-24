"""P595 · Karşıt bağlamlar, üçüncü okumalar ve koruma sonuçları."""
from .hazirla import BASE,ARMS,SYSTEMS,PROTECT
from .olcum import CATEGORIES,path

GUARDS = dict(correct="Doğru kabul",token="Doğru token dizisi",gains="P594 kazanımı",prior6="P593 kazanımı",
              weak5="Zayıf kanıtlı P593 kazanımı",same="Aynı yazımlı doğal kontrol",
              prior9="P592 kazanımı",prior12="P591 kazanımı",
              flagged7="P591 alternatif yorum",prior2="P590 kazanımı",prior19="P589 kazanımı",
              prior41="P587 kazanımı",recovered="P588 düzeltmesi",blocks="Engelleme",
              history="Tarihsel eşleşme",suspect="Kaynak şüphesi",gaps="A1 eksiği",multiple="Çoklu yol")
ARMLABEL = dict(p594="P594 geniş",dar="Dar",genis="Geniş")


def reading(key):
    p = path(key)
    return " + ".join([p.root,*p.tags])+" → "+p.end


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases,contrasts,control):
    data = {(x["scope"],x["arm"]):x for x in results}
    def pair(k,arm):
        z = data[k,arm]
        if not z["total"]:
            return "—"
        return f"{fmt(z['morph_ok'])}/{fmt(z['morph_total'])} · {fmt(z['token_ok'])}/{fmt(z['token_total'])}"
    lines = ["# P595 · Adın ve sahibin sayısı","",
             f"P594 geniş kolundaki altı konum için 53 çözümleme, {audit['path_count']} fiziksel yol ve "
             f"konum bazında {audit['sequences']} farklı token dizisi karşılaştırıldı. "
             "Her hedefte başlangıçta hem kaynak çözümlemesi hem dizi farklıydı.","",
             "| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        v = summary.get(arm,{})
        z,t = data["focus",arm],v.get("totals",BASE)
        lines.append(f"| {ARMLABEL[arm]} | {z['morph_ok']}/6 | {z['token_ok']}/6 | {fmt(t['correct'])} | "
                     f"{t['wrong']} | {v.get('gains',0)} | {v.get('losses',0)} | "
                     f"{v.get('token_gains',0)} | {v.get('token_losses',0)} |")
    lines.append("")
    for arm,v in summary.items():
        state = "Tüm korumalar sağlandı" if v["preservation"] else "Koruma veya kapsam sapması var"
        lines.append(f"- **{ARMLABEL[arm]}** · {state}. Hedefte {v['target_gains']} kazanım, hedef dışında "
                     f"{v['outside']} değişiklik, {v['other_wrong']} farklı yanlış, {v['other']} diğer değişim "
                     f"ve {v['unaligned']} hizasız birim değişimi var.")
    weak = summary["genis"]["transfer"]
    lines.extend(["",f"Geniş kolda zayıf çoğul sahip kanıtı {weak['changes']} kararı değiştirdi. "
                  f"{weak['gains']} kazanım, {weak['losses']} kayıp ve hedef dışında {weak['outside']} değişim var. "
                  "İç öbeğin veya eş görevli başların çokluğu, sahibin sayısını tek başına kanıtlamaz."])
    lines.extend(["","## Önceki iki kazanımın yeniden seçimi","",
                  "Ana panelde P594 düzeltmeleri kilitlidir. Ayrı denetim aynı adaylarla P593 başlangıcını kullanır. "
                  "Bu iki seçimde kilit yoktur. Aynı morfolojik anahtar ve sıralı kimlik dizisi birlikte aranır.","",
                  f"Dar kol {control['dar_replay']}/2, geniş kol {control['genis_replay']}/2 kararı yeniden üretti. "
                  "Bunlar yeni kazanım sayılmadı. Ayrıntılar yeniden_secim_2.tsv dosyasındadır."])
    lines.extend(["","## Grup ve panel sonuçları","",
                  "Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.","",
                  "| Küme | P594 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for k,label in dict(**CATEGORIES,focus="Hedef",same="Hedef dışı aynı yazımlar",shared="Paylaşılan referans dizisi",suspect="41 ayrı kontrol",DEV="DEV",P225="P225",all_positions="Toplam").items():
        lines.append(f"| {label} | "+" | ".join(pair(k,a) for a in SYSTEMS)+" |")
    lines.extend(["","DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. "
                  "Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. "
                  "Her iki kolun çıktısı da özgün metne geri çözüldü."])
    lines.extend(["",f"P594’ün sekiz örneği dışında aynı yazıma sahip {audit['same_surface']} konum bulundu. "
                  "Büyük ve küçük harfler Türkçe kurallarla karşılaştırıldı. Bu konumlar panel toplamının içinde.","",
                  "## Karşıt bağlamlar","",
                  "Her sözcüğün P593 başlangıç seçimi ve adayları sabit. Komşuların biçim ve çözümlemeleri tasarlandı. "
                  "Sınanan rol, tam kaynak anahtarından daha dar bir özelliktir. Bu tablo panel puanına eklenmez.","",
                  f"{control['candidates']} aday değerlendirmesinde {control['signals']}/16 bağlamda beklenen ipucu, "
                  f"{control['pairs']}/8 çiftte iki ipucu birden bulundu. "
                  f"Seçilen adayın rol uyumu başlangıçta {control['base']}/16, dar kolda {control['dar']}/16 "
                  f"ve geniş kolda {control['genis']}/16. Taban rolüyle uyum kaybı dar kolda {control['dar_loss']}, "
                  f"geniş kolda {control['genis_loss']}.","","| Yapay bağlam | Beklenen rol | Bulunan ipucu | Rolü taşıyan aday | Dar | Geniş |",
                  "|---|---|---|---:|---|---|"])
    more = ["",f"P594 geniş kolunda rol uyumu {control['p594']}/16 idi. "
            "Aşağıdaki kazanım ve kayıplar aynı yapay örneklerin P594 geniş seçimleriyle karşılaştırıldı. "
            "Başın korunması, iyelik etiketinin dışındaki çözümlemenin aynı kalmasıdır. "
            "Yapay rol beklentisi adın sayısını bağımsız olarak doğrulamaz.","",
            "| Kol | Yeni rol uyumu | Kaybedilen rol | Eski dört rakipte uyum | İyelik rolü | Baş korundu |",
            "|---|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        more.append(f"| {ARMLABEL[arm]} | {control[arm+'_prior_gain']} | {control[arm+'_prior_loss']} | "
                    f"{control[arm+'_rivals']}/{control['rivals']} | {control[arm+'_owner']}/{control['owner_cases']} | "
                    f"{control[arm+'_head']}/{control['owner_cases']} |")
    for x in contrasts:
        def outcome(arm):
            return ("uyumlu" if x[arm+"_match"] else "uyumsuz")+" · "+x[arm+"_mode"]
        lines.append(f"| {x['context']} | {x['expected']} | {x['role'] or 'yok'} | "
                     f"{x['compatible']}/{x['candidates']} | {outcome('dar')} | {outcome('genis')} |")
    lines.extend(more)
    lines.extend(["","Ayrı çoğul eki iki kolda da sabit tutuldu. Ortak dizi tek başına seçim gerekçesi olamaz. "
                  "Geniş kol açık tamlayanla desteklenen aynı adlaşma yolunu ve iki taraftaki eş dizili çifti birlikte denetler."])
    lines.extend(["","## Üçüncü okuma incelemesi","",
                  "Öneriler bağlamı tartışmak için ayrıldı. Hiçbiri kazanım sayısına veya seçimlere eklenmedi.",""])
    for z in cases:
        if z["group"]!="I":
            continue
        lines.extend([f"### {z['raw']}","",z["context"],"",
                      f"- Taban · {reading(z['p594_choice'])}",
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
    lines.extend(["## Altı konum","","| Sözcük | Küme | Aday | Dar | Geniş | Geniş kol gerekçesi |",
                  "|---|---|---:|---|---|---|"])
    for z in cases:
        def state(k):
            return z[k+"_effect"] if z[k+"_effect"]!="aynı" else z[k+"_mode"]
        lines.append(f"| {z['raw']} | {CATEGORIES[z['group']]} | {z['candidate_count']} | "
                     f"{state('dar')} | {state('genis')} | {z['genis_reason']} |")
    lines.extend(["","## Çoğul eki ve iyelik","",
                  "İlk değer ayrı NUMBER_PL ekinin varlığını, ikinci değer iyelik etiketini gösterir. "
                  "Ayrı çoğul ekinin yokluğu tekil anlamı kesinleştirmez.","",
                  "| Hedef | P594 geniş | Dar | Geniş | Kaynak |","|---|---|---|---|---|"])
    def features(key):
        p = path(key)
        pers = next((tag for tag in p.tags if tag.startswith("POSS_")),"—")
        return ("var" if "NUMBER_PL" in p.tags else "yok")+" · "+pers
    for z in cases:
        if z["group"]=="B":
            cols = [features(z[k+"_choice"]) for k in SYSTEMS]+[features(z["reference"])]
            lines.append(f"| {z['raw']} | "+" | ".join(cols)+" |")
    lines.extend(["","## Koruma denetimi","","| Küme | Dar | Geniş |","|---|---:|---:|"])
    for k,label in GUARDS.items():
        cols = [fmt(summary[a]["kept"][k])+"/"+fmt(PROTECT[k]) for a in ARMS]
        lines.append(f"| {label} | "+" | ".join(cols)+" |")
    lines.extend(["","Kümeler örtüşür. İki P594 kazanımı önceki doğruların içinde. Beş zayıf kanıtlı seçim önceki altı P593 kazanımının içinde. 41 kaynak şüphesi ana ölçümde kalır. "
                  "Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. "
                  "Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.","",
                  "DEV ve P225 geliştirme kayıtlarıdır. Gerekçeler inceleme taslağıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok."])
    return "\n".join(lines)+"\n"
