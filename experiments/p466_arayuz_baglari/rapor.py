"""K07 çıktıları. Aday eksiğini ve gönderge belirsizliğini ayrı tut."""
def report(s):
    t = s["totals"]
    m, d = t["main"], t["distinct"]
    labels = ("Seçilen etiket","İşlem ortamı","Araca bağlı tamlayan","Doğrudan yönerge")
    def pair(row, key, denom):
        return f"{row[key]}/{row[denom]}" if row[denom] else "—"
    lines = ["# P466 · Arayüz adları ve yönergeler","",
        f"**Beklenen ad sınırı ve bağlantı {m['match']}/{m['total']} konumda bulundu.** "
        f"Tekrarlanan metinler bir kez sayıldığında {d['match']}/{d['total']}. "
        f"{m['conflict']} uyuşmazlık ve {m['deferred']} erteleme var.","",
        "## Dallar","","| Dal | Bağ | Tekrarsız bağ | Erteleme | Yanlış bağ | Boş aday | Bağ ve uyumlu yol | Bağ ve kaynak* | Tercih* |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (b,v), label in zip(t["branches"].items(),labels):
        u = t["distinct_branches"][b]
        lines.append(f"| {b} {label} | {v['match']}/{v['total']} | {u['match']}/{u['total']} | "
                     f"{v['deferred']} | {v['conflict']} | {v['missing']} | {v['supported']}/{v['total']} | "
                     f"{pair(v,'original_pair','original_eligible')} | {pair(v,'preferred_pair','eligible')} |")
    lines += ["","\\* Bağla birlikte hedefin kaynak veya tercih edilen anahtarı aranır. "
        "Payda yalnız ilgili anahtarın bulunduğu tam aday listeleridir. Çizgi uygun aday olmadığını gösterir. "
        "Kaynak ve tercih büyük harfli “Açın” için farklıdır. Etiket değişmedi.","",
        "## Ayrı kontroller","",
        f"- Tıklama dışındaki beş belirtme örneğinde {t['false_clicks']} yanlış K07.1 önerisi ve "
        f"{t['other_control_links']} diğer dal önerisi var.",
        f"- Ek ilgi bağında {t['transfer']['match']}/1 sınır ve bağlantı uyumu.",
        f"- Hedef ve kontrollerin dışında {t['additional']} ek öneri. "
        f"Arşiv adaylarından farklı liste sayısı {len(s['comparison']['changed_candidates'])}.",
        f"- {len(s['checks'])} yapay sınama geçti. {t['traces']} sözcük izi kaydedildi.","",
        "Bu inceleme önceden görülmüş TRAIN kayıtlarındaki ajan beklentilerini ölçer. "
        "Bir adayın yokluğu seçici hatası sayılmadı. Bağlamla bulunan görev tek başına tam yol veya anlam doğrulaması sağlamaz. "
        "P21 ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[Ana konumlar](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
