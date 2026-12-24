"""Canlı motorun kayıtla eşitliğini ve kaynak puanlarını ayrı raporla."""
from experiments.p600_genel_kapanis.rapor import num,rate


def report(result):
    s = result["sizes"]
    totals = result["counts"]
    same = result["same"]
    m = {x["scope"]:x for x in result["metrics"]}
    a = m["all_positions"]
    verdict = "Canlı karşılaştırma geçti." if result["passed"] else "Canlı karşılaştırmada fark var."
    lines = ["# P601 · Ham metinden P597 geniş karşılaştırması","",f"**{verdict}**",
             f"P600 ile aynı karar {num(result['matched'])}/{num(result['positions'])}. "
             f"Farklı karar {s['mismatch']}. P571’e göre {s['gains']} doğru kazanımı ve {s['lost']} doğru kaybı var.",
             ""]
    if result["errors"]:
        lines += ["## İncelenecek farklar","",*["- "+x for x in result["errors"]],""]
    lines += ["## Kaynak ölçümü","",
              "| Veri | Doğru kabul | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru dizi |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for k,title in (("DEV","DEV"),("P225","P225"),("all_positions","Toplam")):
        v = m[k]
        lines.append(f"| {title} | {rate(v['correct'],v['evaluated'])} | {v['wrong']} | "
                     f"{num(v['unknown'])} | {num(v['bpe'])} | {v['split']} | {rate(v['token_ok'],v['token_total'])} |")
    lines += ["", f"Kabul kapsamı {rate(a['accepted'],a['total'])}. Etiketi belirli konumlarda doğru kabul "
              f"{rate(a['correct'],a['known'])}. BPE’ye dönüş {rate(a['bpe'],a['total'])}. "
              f"Reddedilen önerisi kaynağa uyan {num(a['rejected'])} konum var.",
              "", "DEV’de kabul ölçütü kaynak anahtarıdır. P225’te ayrıca tam ID dizisi eşleşmelidir. "
              "Tekil DEV dizisi, kaynak anahtarının tek kodlanabilir yoluna dayanır. "
              f"Çoklu yol uyumu {rate(a['in_set_ok'],a['in_set_total'])}.",
              "", "## Önceki doğru ve kazanımlar","",
              "| Adres grubu | Hedef | Canlı | Ortak | Eksik | Fazla |","|---|---:|---:|---:|---:|---:|"]
    names = dict(original="P571 doğru seçimleri",original_token="P571 doğru dizileri",gains="Kazanım",
                 correct="Doğru kabul",token="Doğru dizi",token_gains="Dizi kazanımı",remaining="Kalan yanlış",
                 same_ids="Dizi sabitken düzelen",prior4="Çoklu yol kazanımı",blocks="Engelleme",
                 history="Tarihsel karar",gaps="A1 eksiği",suspect="Kaynak şüphesi",pending="Açık",multiple="Çoklu yol")
    for t in result["controls"]:
        fields = [num(t[k]) for k in ("expected","actual","common","missing","extra")]
        lines.append("| "+names[t["group"]]+" | "+" | ".join(fields)+" |")
    lines += ["",f"P571’e göre {s['token_gains']} yeni doğru dizi ve {s['lost_token']} dizi kaybı var. "
              f"P600’ün beklenen kazanımlarından {s['missed_gains']} tanesi eksik. "
              f"P600’e göre {s['new_wrong']} yeni yanlış kabul var. Gruplar örtüşebilir.",
              "", "## Cümle ve kimlik denetimi","",
              f"- P571 tabanının dizileri {same['p571_ids']}/2497, seçimleri {same['p571_choice']}/2497 cümlede aynı.",
              f"- P597 genişin dizileri {same['genis_ids']}/2497, seçimleri {same['genis_choice']}/2497 cümlede aynı.",
              f"- Adaylar ve fiziksel yollar {same['same_paths']}/2497 cümlede aynı. "
              f"Hizasız kabul eşleşmesi {result['same_unaligned']}/{result['unaligned']}.",
              f"- {num(totals['candidates'])} aday, {num(totals['paths'])} fiziksel yol ve {num(totals['tokens'])} çıktı kimliği.",
              f"- {totals['applied']} uygulanan değişiklik, {totals['veto']} veto. "
              f"Metinlerin geri çözümü kontrol edildi. Cümle işleme süresi {totals['seconds']:.1f} saniye.",
              "", "Kural seçicisi mevcut P21 yollarından seçim yapar. Değişen öneriye önceki adayın güveni aktarılmaz. "
              "P571’in üç A3 ve A2 çifti sabittir. DEV ve P225 geliştirme verileridir. "
              "Bu koşu bağımsız genelleme veya paket kurulum sınaması sağlamaz. "
              "Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur.",
              "", "## Dosyalar",""]
    for f in ("kararlar.tsv.gz","cumleler.tsv","kazanim_238.tsv","eksik_kazanimlar.tsv","eski_dogru_kayiplari.tsv",
              "kalan_150.tsv","farklar.tsv","adres_farklari.tsv","dizi_kayiplari.tsv","olcumler.tsv",
              "korumalar.tsv","iz_makbuzu.json","sonuclar.json","receipt.json","run.log"):
        lines.append(f"- [{f}]({f})")
    return "\n".join(lines)+"\n"
