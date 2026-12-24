"""P588 koşusunun hem başarı hem de kayıp durumunu göster."""
from .hazirla import PROTECT, ARMS

LABELS = {"ad":"Özel ad", "denge":"Özel ad ve öbek uyumu"}
GUARDS = dict(correct="P587 doğru kabulleri",gains="P587 kazanımları",blocks="Yanlış engelleme",
              history="Tarihsel eşleşme",ile_gains="İki yeni ile kazanımı",ile_correct="Doğru ile",
              ile_bpe="İle BPE dönüşü",ne_alaka="Ne alaka",gaps="A1 adayı eksik")


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = [
        "# P588 · 109 “ile” konumunda ilgeç ve bağlaç",
        "",
        "P587 ek ipucu kolunda 22.204 doğru kabul, 205 yanlış kabul ve 4.634 BPE dönüşü vardı. "
        "109 konumda 104 doğru, iki yanlış ve üç BPE dönüşüyle başlandı.",
        "",
        "| Kol | Eski kayıp geri alındı mı? | Kazanım | Kayıp | Doğru kabul | Yanlış kabul | BPE | Hedef ve korumalar |",
        "|---|---|---:|---:|---:|---:|---:|---|"]
    for arm in ARMS:
        s = summary[arm]
        t = s["totals"]
        lines.append(f"| {LABELS[arm]} | {'Evet' if s['recovered'] else 'Hayır'} | {s['gains']} | "
                     f"{s['losses']} | {fmt(t['correct'])} | {t['wrong']} | {fmt(t['bpe'])} | "
                     f"{'Sağlandı' if s['goal_met'] else 'İncele'} |")
    lines.extend(["","## İki uyuşmazlık ve karşıt örnek",""])
    for arm in ARMS:
        v = summary[arm]
        f = v["focus"]
        lines.extend([f"### {LABELS[arm]}","",
                      f"109 konumda {f.get('correct',0)} doğru, {f.get('wrong',0)} yanlış ve {f.get('bpe',0)} BPE dönüşü var.",""])
        cases = v["cases"]
        old = cases["lost"][0]
        contrast = next(z for z in cases["interval"] if z["address"]!=old["address"])
        for name,z in [("Eski kayıp",old),("Karşıt aralık",contrast),("Diğer uyuşmazlık",cases["other"][0])]:
            status = {"correct":"kaynakla eşleşti","wrong":"kaynakla uyuşmadı"}
            lines.append(f"- **{name}** · “{z['context']}” · {status.get(z[arm+'_state'],z[arm+'_state'])} "
                         f"({z[arm+'_effect']}). Gerekçe olarak “{z[arm+'_reason']}” kaydedildi.")
        lines.append("")
    lines.extend(["## Değişmeyen durum, seçim ve token kimlikleri","",
                  "| Koruma | Başlangıç | Özel ad | Özel ad ve öbek uyumu |","|---|---:|---:|---:|"])
    for key,label in GUARDS.items():
        lines.append(f"| {label} | {fmt(PROTECT[key])} | {fmt(summary['ad']['kept'][key])} | "
                     f"{fmt(summary['denge']['kept'][key])} |")
    lines.extend(["","Listeler kesişir. Tarihsel 489 eşleşme 484 doğru ve beş BPE dönüşünü içerir.",
                  "","## Bağlamlar","",
                  "| Bağlam | Kol | Sayı | Kazanım | Kayıp | Değişmedi |","|---|---|---:|---:|---:|---:|"])
    for g in groups:
        lines.append(f"| {g['family']} | {LABELS[g['arm']]} | {g['total']} | {g['gains']} | {g['losses']} | {g['held']} |")
    lines.extend(["","## Tam karşılaştırma","",
                  "| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizasız değişim |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for arm in ARMS:
        s = summary[arm]
        p,q = s["panels"]["DEV"],s["panels"]["P225"]
        lines.append(f"| {LABELS[arm]} | {p['gains']} / {p['losses']} | {q['gains']} / {q['losses']} | "
                     f"{s['other_wrong']} | {s['other']} | {s['outside']} | {s['unaligned']} |")
    lines.extend(["",f"28.450 konum karşılaştırıldı. {fmt(audit['accepted'])} kabul biriminin "
                  f"{fmt(audit['aligned'])} tanesi tam hizalı. İki ayrı birim hizasiz_2.tsv dosyasında.",
                  "", "Kaynakla uyuşmazlıklar korunarak sayıldı. 98 A1 eksiği ayrı izlenir. "
                  "DEV ve P225 geliştirmede kullanıldı. Bağımsız ölçüm, eğitim, kalibrasyon ve yayın değişikliği yapılmadı."])
    return "\n".join(lines)+"\n"
