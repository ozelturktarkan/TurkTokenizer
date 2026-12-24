"""İyelik kişisi, tam ad anahtarı ve zarf anahtarı ayrı sonuçlardır."""
from .hazirla import table,require


def report(summary,out):
    t=summary["totals"]
    g=summary["groups"]
    m=g["main"]["joint"]
    focus=table(out/"odak_13.tsv")
    require(len(focus)==13 and t["protected_kept"]+t["protected_lost"]==1834 and
            m["adverbs_kept"]+m["adverbs_lost"]==41,"Rapor paydaları")
    eq=next(r for r in focus if r["group"]=="eşitlik")
    if t["exception_exact"]:
        note="“Gönlünce” için tam ad yolu kaynakla eşleşti. Bu tek örnek özne ile iyelik sahibinin her zaman aynı olduğunu göstermez."
    elif t["exception_held"]:
        note="“Gönlünce” için önceki zarf önerisi geri çekildi. Doğru ad yolu seçilmiş sayılmadı."
    else:
        note="“Gönlünce” için öneri kaynakla uyuşmadı."
    lines=["# P519 · Öbek sınırı ve yüklem bağlantısı","",
        f"12 eski çelişkinin {m['fixed']} tanesinde kaynaktaki eksiz zarf önerildi. "
        f"{12-m['fixed']} çelişki açık kaldı. {note}","",
        f"41 zarf uyumunun {m['adverbs_kept']} tanesi, 112 kişi uyumunun {m['wins_kept']} tanesi korundu. "
        f"Önceki 1.834 kişi uyumundan {t['protected_kept']} tanesi kaldı. "
        "112 konum bu toplamın içindedir. Kalan 1.722 kişi uyumu tasarım gereği sabittir.","",
        f"2.173 karşılaştırma konumunda {m['new_right']} yeni tam uyum ve {m['new_wrong']} yanlış öneri var. "
        f"257 eski doğru seçime ters düşen öneri sayısı {m['prior_risk']}. Hiçbir fiziksel seçim değişmedi.","",
        "## Aynı konumlarda üç yöntem","",
        "| Kapsam | Yöntem | Tam öneri | Tam uyum | Yanlış | Çözülen çelişki | Zarf kaybı | Kişi kaybı | Eski seçime ters |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,title in (("focus","13 odak"),("main","2.339 ana"),("clean","2.216 süzülmüş")):
        for f,label in (("local","P518 yerel"),("edge","Sınır"),("joint","Sınır ve yüklem")):
            v=g[k][f]
            require(v["proposed"]==v["right"]+v["wrong"],k+" öneri")
            lines.append(f"| {title} | {label} | {v['proposed']} | {v['right']} | {v['wrong']} | {v['fixed']} | "
                         f"{v['adverbs_lost']} | {v['wins_lost']} | {v['prior_risk']} |")
    lines.extend(["","Tam öneri özgün zarf veya ad anahtarıdır. Öneri gelmezse P517 kişi işareti korunur. "
        "Önceki kişi ipuçları tam çözüm sayılmaz. Süzülmüş grup ana grubun alt kümesidir.","",
        "## 13 konumun bağları","",
        "| Adres | Hedef | Öbek ipucu | P518 ilk aday | P519 yüklem adayı | Bağ türü | Sonuç |",
        "|---|---|---|---|---|---|---|"])
    for r in focus:
        note=r["boundary"] or ("özne olasılığı" if r["nominal"]=="True" else "—")
        fields=[r["address"],r["raw"],note,r["old_verb"],r["verb"],r["head"],r["effect"]]
        lines.append("| "+" | ".join((v or "—").replace("|","&#124;") for v in fields)+" |")
    lines.extend(["",f"“Gönlünce” için özne adayı {eq['subject'] or 'bulunamadı'}. "
        f"Karar gerekçesi “{eq['reason']}”. Yüklem ve özne bağlantıları adaylardan çıkarılmış varsayımlardır.","",
        "## Kayıtlar","",
        "- [Odak](odak_13.tsv), [41 zarf](zarf_41.tsv), [112 kişi](uyum_112.tsv), [1.834 koruma](koruma_1834.tsv)",
        "- [Diğer 2.173](kalan_2173.tsv), [tüm panel](ana_2339.tsv), [yerelden değişenler](degisimler.tsv)",
        "- [Denetimler](kontroller.json), [sayılar](result.json), [makbuz](receipt.json)","",
        f"{len(summary['checks'])} yapay sınama geçti. İç TRAIN incelemesi ve ajan taslağı. "
        "P21 ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.",""])
    return "\n".join(lines)
