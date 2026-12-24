from experiments.p242_dative_aorist.report import number


def render(result, rows):
    lines = ["# P243 · Dış TRAIN tanıklarıyla A2", "",
             f"Dört hedefte P242 A3 aynı tam fiil yolunu **{result['selected']}/4** kez önerdi. "
             f"P243 A2 **{result['accepted']}/4** kez bu yolu yayımladı. "
             f"P242'ye göre **{result['opened']}** yeni doğru kabul var.", "",
             "| Hedef | A3 öneri ID’leri | P242 A2 | P243 A2 | P242 → P243 rota ve ID |",
             "|---|---|---:|---:|---|"]
    for r in rows:
        if r["group"] == "target":
            a, b = r["p242"], r["p243"]
            lines.append(f"| {r['sid'][5:15]} · {r['cue']} | {b['ids']} | {number(a['score'])} | "
                         f"{number(b['score'])} | {a['route']} {a['emitted']} → {b['route']} {b['emitted']} |")
    lines += ["", f"Üç TRAIN belgesinden öğrenilen katsayı {number(result['weight'])}. "
              f"P242 eşiği {number(result['threshold'])}. Hedef dışındaki tüm konumlar "
              f"dört cümlenin {result['neighbors_kept']} tanesinde aynı ID ve rotada kaldı.", "",
              "## Kontroller", "", "| Grup | P242 ile aynı cümle ID’leri ve rotaları | Bağ tetiklenen |",
              "|---|---:|---:|"]
    for group, title in (("income", "Gerçek gelir/NOUN"), ("manner", "İster istemez"),
                         ("unlinked", "Yönelme bağı bulunmayan gelir gelmez")):
        c = result["controls"][group]
        lines.append(f"| {title} | {c['kept']}/{c['total']} | {c['linked']} |")
    lines += ["", "Üç farklı Vikipedi makalesi öğrenmeye birer olumlu örnek verdi. Dört hedef için "
              "doğruluk, bağlamdan incelenmiş gel/VERB + TAM_AOR + AGR_3_SING yoluna ve "
              "[216957, 224237, 223729] ID’lerine göre sayıldı. ParlaMint bu konumları gelir/NOUN etiketliyor.",
              "", "P242’nin ayrı 17 eşik belgesinde bu bağ için örnek yoktu. Panel, önceden incelenen "
              "TRAIN cümlelerindeki değişimi ölçüyor. Yeni belgelerdeki yanlış kabul oranı açık kalıyor.", ""]
    return "\n".join(lines)
