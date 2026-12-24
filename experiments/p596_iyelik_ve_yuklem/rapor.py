"""P596 · Kayıplar, yeniden seçim ve koruma sonuçları."""
from .hazirla import BASE,ARMS,SYSTEMS,PROTECT
from .olcum import CATEGORIES

GUARDS = dict(correct="Doğru kabul",token="Doğru token dizisi",gains="P594 kazanımı",pending="Altı açık konum",prior6="P593 kazanımı",
              weak5="Zayıf kanıtlı P593 kazanımı",same="Aynı yazımlı doğal kontrol",
              prior9="P592 kazanımı",prior12="P591 kazanımı",
              flagged7="P591 alternatif yorum",prior2="P590 kazanımı",prior19="P589 kazanımı",
              prior41="P587 kazanımı",recovered="P588 düzeltmesi",blocks="Engelleme",
              history="Tarihsel eşleşme",suspect="Kaynak şüphesi",gaps="A1 eksiği",multiple="Çoklu yol")
ARMLABEL = dict(p594="P594 geniş",dar="Dar",genis="Geniş")


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,results,audit,cases,contrasts,control):
    data = {(x["scope"],x["arm"]):x for x in results}
    lines = ["# P596 · İyelik ipucu ve sağdaki yüklem","",
             f"P595’teki sekiz kaybın {audit['path_count']} aday yolu ve konum bazında "
             f"{audit['sequences']} ayrı dizisi incelendi. P594 geniş bu sekiz kararda kaynakla eşleşiyordu. "
             "P595 kayıplarının önlenmesi P594’e göre yeni kazanım sayılmaz.","",
             "| Kol | Eski sekiz doğru korundu | P595 kaybı önlendi | Doğru kabul | Yanlış kabul | Doğru dizi | Yeni doğru | Kayıp | Dizi kaybı |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in SYSTEMS:
        v = summary.get(arm,{})
        t = v.get("totals",BASE)
        total = data["all_positions",arm]
        kept = v.get("kept8",8)
        avoided = str(v["avoided"])+"/"+str(v["proposals"]) if v else "—"
        lines.append(f"| {ARMLABEL[arm]} | {kept}/8 | {avoided} | {fmt(t['correct'])} | {t['wrong']} | "
                     f"{fmt(total['token_ok'])} | {v.get('gains',0)} | {v.get('losses',0)} | {v.get('token_losses',0)} |")
    lines.extend(["","P595 dar kol altı, geniş kol sekiz kayıp vermişti. Eski kayıp sayısında her kol kendi "
                  "P595 kararlarıyla karşılaştırıldı. Doğru kabul ve token dizisi sayıları P594 geniş tabanına göre ölçüldü.",""])
    for arm,s in summary.items():
        verdict = "Panel korumaları sağlandı" if s["preservation"] else "Panel koruması veya kapsam sapması var"
        lines.append(f"- **{ARMLABEL[arm]}** · {verdict}. Hedef dışı {s['outside']} değişim, "
                     f"{s['other_wrong']} farklı yanlış ve {s['unaligned']} hizasız değişim.")
    lines.extend(["","## Sekiz doğal karar","",
                  "İlk öneri P595 ile doğrulandı. Son kararda kaynak anahtarı ve token kimlikleri birlikte aranır. "
                  "Gerekçe, önerinin son seçime aktarılıp aktarılmadığını açıklar.","",
                  "| Sözcük | P595 kaybı | Dar | Geniş | Geniş kol gerekçesi |",
                  "|---|---|---|---|---|"])
    for z in cases:
        def kept_text(k):
            return "korundu" if z[k+"_morph"] and z[k+"_token"] else "değişti"
        lines.append(f"| {z['raw']} | {CATEGORIES[z['group']]} | {kept_text('dar')} | {kept_text('genis')} | "
                     f"{z['genis_reason']} |")
    lines.extend(["","## Kilitsiz yeniden seçim ve yapay kontroller","",
                  "Ana panelde iki P594 kazanımı kilitli. Ayrı karşılaştırmada “ihlalleriyle” ve “oranları” için "
                  "P593 başlangıcı, adayları ve komşuları kullanıldı. Kaydedilmiş P594 kararı seçime verilmedi. "
                  "Yeniden seçim aynı anahtar ve aynı token dizisini gerektiriyor.","",
                  f"16 yapay bağlamda {control['candidates']} aday değerlendirmesi yapıldı. "
                  f"Beklenen ipucu {control['signals']}/16 bağlamda görüldü. Seçilen rol uyumu P594 genişte "
                  f"{control['p594']}/16, P595 genişte {control['p595']}/16 idi.","",
                  "| Kol | Kilitsiz yeniden seçim | Dört örnekte rol | Dördünde P595 ile aynı aday ve dizi | Toplam rol uyumu | P595 genişe göre rol kaybı |",
                  "|---|---:|---:|---:|---:|---:|"])
    for k in ARMS:
        lines.append(f"| {ARMLABEL[k]} | {summary[k]['replay']}/2 | {control[k+'_rivals']}/4 | "
                     f"{control[k+'_exact4']}/4 | {control[k]}/16 | {control[k+'_lost595']} |")
    lines.extend(["","| P595 genişte düzelmiş yapay bağlam | Dar | Geniş |","|---|---|---|"])
    for x in contrasts:
        if x["rival"]:
            cols = ["aynı seçim" if x[k+"_same_path"] else "rol uyumlu" if x[k+"_match"] else "rol uyuşmadı" for k in ARMS]
            lines.append(f"| {x['context']} | "+" | ".join(cols)+" |")
    lines.extend(["","Yapay bağlamlar ve kilitsiz yeniden seçimler panel sonuçlarına eklenmedi. "
                  "Bir fiilin bitişik olması iyelik ilişkisini tek başına doğrulamaz.","",
                  "## Grup ve panel sonuçları","",
                  "İlk oran tam çözümlemeye, ikinci oran token dizisine aittir.","",
                  "| Küme | P594 geniş | Dar | Geniş |","|---|---:|---:|---:|"])
    for group,label in dict(**CATEGORIES,focus="Sekiz karar",gains="P594 kazanımları",pending="Açık altı konum",
                            same="Aynı yazımlar",suspect="Kaynak şüphesi",DEV="DEV",P225="P225",all_positions="Toplam").items():
        cols = []
        for k in SYSTEMS:
            z = data[group,k]
            cols.append(f"{fmt(z['morph_ok'])}/{fmt(z['morph_total'])} · {fmt(z['token_ok'])}/{fmt(z['token_total'])}")
        lines.append(f"| {label} | "+" | ".join(cols)+" |")
    lines.extend(["","## Değişmeden korunan kararlar","",
                  "| Küme | Dar | Geniş |","|---|---:|---:|"])
    for k,label in GUARDS.items():
        cols = [fmt(summary[a]["kept"][k])+"/"+fmt(PROTECT[k]) for a in ARMS]
        lines.append(f"| {label} | "+" | ".join(cols)+" |")
    lines.extend(["","Listeler örtüşür. Altı açık konum ve kaynak şüphesi satırlarında önceki seçimlerin "
                  "değişmeden kalması ölçülür. Bu satırlar doğru kabul toplamına eklenmez. "
                  "DEV için P578 tekil referans yolu, P225 için kayıtlı tam dizi kullanıldı.","",
                  "DEV ve P225 geliştirme verileridir. P21, A1, modeller, BPE, etiketler ve yayın değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok."])
    return "\n".join(lines)+"\n"
