"""P589 · Etiket eşleşmesini, kazanım ve kayıpları ve önceki seçimleri ayrı göster."""
from .hazirla import PROTECT, ARMS

LABELS = {"dar":"Dar","genis":"Geniş"}
GUARDS = dict(correct="P588 doğru kabul",gains="P587 kazanımı",recovered="P588 düzeltmesi",
              blocks="Yanlış engelleme",history="Tarihsel eşleşme",gaps="A1 eksiği",
              shared="Ortak kimlik dizisi",multiple="Birden çok yol",repeats="İkileme")
GROUP_NAMES = dict(noun="Ad ve ad",verb="Fiil ve fiil",noun_rival="Ad ve başka tür",other="Diğer")


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = [
        "# P589 · Dört grupta 81 aday karşılaştırması","",
        "P588 özel ad koluyla başlandı. 22.205 doğru kabul, 204 yanlış kabul ve 4.634 BPE dönüşü vardı.",
        "",
        "| Kol | 81 hedefte kazanım | Tüm kazanımlar | Kayıp | Net | Doğru kabul | Yanlış kabul | BPE | Koruma ve kapsam |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for arm in ARMS:
        s = summary[arm]
        t = s["totals"]
        lines.append(f"| {LABELS[arm]} | {s['target_gains']}/81 | {s['gains']} | {s['losses']} | "
                     f"{s['net']:+d} | {fmt(t['correct'])} | {t['wrong']} | {fmt(t['bpe'])} | "
                     f"{'Korundu' if s['preservation'] else 'İncele'} |")
    lines.extend(["","## Dört grup","",
                  "| Kök türleri | Kol | Konum | Kazanım | Farklı yanlış | Değişmedi |",
                  "|---|---|---:|---:|---:|---:|"])
    for g in groups:
        lines.append(f"| {GROUP_NAMES[g['group']]} | {LABELS[g['arm']]} | {g['total']} | "
                     f"{g['gains']} | {g['other_wrong']} | {g['held']} |")
    lines.extend(["","## Kaynak incelemesi","",
                  "Önceden işaretli 13 konum hedeflerin içinde tutuldu. Kaynak etiketleri değişmedi. "
                  "“4045 sayılı yasa ile getirilen” örneği ayrıca yasa_ile.tsv dosyasında.",""])
    for arm in ARMS:
        v = summary[arm]
        z = v["ile"]
        state = "kaynakla eşleşti" if z["state"]=="correct" else "kaynakla uyuşmadı"
        lines.append(f"- {LABELS[arm]} kolda 13 işaretli konumun {v['review_gains']} tanesi kaynakla eşleşti. "
                     f"“Yasa ile getirilen” {state} ({z['effect']}).")
    lines.extend(["","## Durumu, seçimi ve token kimlikleri aynı kalanlar","",
                  "| Koruma | Başlangıç | Dar | Geniş |","|---|---:|---:|---:|"])
    for key,label in GUARDS.items():
        lines.append(f"| {label} | {fmt(PROTECT[key])} | {fmt(summary['dar']['kept'][key])} | "
                     f"{fmt(summary['genis']['kept'][key])} |")
    lines.extend(["","Listeler kesişir. Tarihsel 489 eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir.",
                  "98 A1 eksiği yanlış kabul sayısında kalır.","","## Tam karşılaştırma","",
                  "| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizasız değişim |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for arm in ARMS:
        s = summary[arm]
        p,q = s["panels"]["DEV"],s["panels"]["P225"]
        lines.append(f"| {LABELS[arm]} | {p['gains']} / {p['losses']} | {q['gains']} / {q['losses']} | "
                     f"{s['other_wrong']} | {s['other']} | {s['outside']} | {s['unaligned']} |")
    lines.extend(["",f"28.450 konum karşılaştırıldı. {fmt(audit['accepted'])} kabul biriminin "
                  f"{fmt(audit['aligned'])} tanesi tam hizalı. Hedef dışı değişimler diğer sütunlarla kesişebilir.",
                  "", "Dar kol güçlü yerel kanıt arar. Geniş kol zayıf kanıtı ve BPE komşularının "
                  "kayıtlı adaylarını da kullanır. Fark iki etkiyi birlikte içerir. DEV ve P225 geliştirmede görüldü. "
                  "Bağımsız ölçüm, eğitim, kalibrasyon ve yayın değişikliği yapılmadı."])
    return "\n".join(lines)+"\n"
