def render(result):
    metrics = result["metrics"]
    f = metrics["full"]
    lines = ["# P225 · Kör morfoloji karşılaştırması", "",
             f"Turkish Web Treebank web bölümünden {result['documents']} farklı belgede birer cümle. "
             f"{f['all']} sözcüğün {f['judged']} tanesinde tam yol fiziksel ID’lere tekil eşlendi.", "",
             "| Ölçü | Puanlanabilir sözcük | P21 doğru | P185 doğru | Kazanılan | Kaybedilen | Net doğru | "
             "P21 yanlış kabul | P185 yanlış kabul | Yeni yanlış | Düzeltilen/geri çekilen yanlış | Net yanlış |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key,label in (("root","Kök türü ve fiziksel kök ID’si"),("full","Kanonik kök ve sıralı tam ek ID yolu")):
        c = metrics[key]
        vals = [c.get(k,0) for k in ("judged","P21_correct","P185_correct","correct_gained","correct_lost",
                                      "net_correct","P21_wrong","P185_wrong","wrong_gained","wrong_lost","net_wrong")]
        lines.append("| "+label+" | "+" | ".join(map(str,vals))+" |")
    lines += ["", "Net fark P185 eksi P21 olarak sayıldı. Aynı sözcüğün iki sonucu eşlendi. "
              "Sözcüğün yalnız bir bölümünde morfoloji kabulü, karşılaştırılabilir referansta tam sözcük hatasıdır.", ""]
    for key,label in (("root","Kök"),("full","Tam yol")):
        c = metrics[key]
        lines += [f"- {label} için 2.000 eşlenmiş belge örneklemesinde %95 aralık, net doğru sayısında "
                  f"{c['interval_correct']}, net yanlış kabul sayısında {c['interval_wrong']}. "
                  f"Referansı çözülemeyen {c['all']-c['judged']} sözcükte morfolojiye geçen konumlar "
                  f"P21 için {c.get('P21_unresolved',0)}, P185 için {c.get('P185_unresolved',0)}. "
                  f"Bu konumların olası etkisi dahil bütün panelde net yanlış farkının sınırları {c['wrong_bounds_all']}. "
                  f"Salt BPE konumları P21 için {c.get('P21_bpe',0)}, P185 için {c.get('P185_bpe',0)}."]
    lines += ["", "Puanlanabilir tam yollarda gözlenen sonuç aşağıdadır.", ""]
    if f["net_correct"] > 0 and f["net_wrong"] <= 0:
        lines.append("P185 ek doğru tam yollar üretti ve gözlenen yanlış kabul sayısı artmadı.")
    else:
        lines.append("Ek doğru tam yol ve yanlış kabulü artırmama koşulları birlikte karşılanmadı.")
    lines += ["", "Gözlem birimi kaynak sözcüğüdür. Yanlış kabul sayıları dış referans ve sabit ID eşlemesiyle "
              "uyuşmazlıkları gösterir. Bir belgeden bir cümle kullanıldı. Güven aralıkları bu web örneklemindeki "
              "belge değişkenliğini yansıtır. Tekil kaynak eşlemesi olmayan sözcükler ve kapsamları tablodan ayrı "
              "raporlandı. Başka alanlara ve görülmemiş bütün metinlere sıfır ek hata garantisi çıkarılamaz.",
              "", "Her geçişin kaynak aralığı, iki kararı ve karşılaştırma durumu pairs.jsonl dosyasındadır.", ""]
    return "\n".join(lines)
