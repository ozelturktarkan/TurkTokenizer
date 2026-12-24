"""Dal sonuçlarını ve önceki koşudaki bağlantıları ayrı göster."""
def report(s):
    t = s["totals"]
    m,p = t["main"],t["previous"]
    lines = ["# P467 · İstek, ad yüklemi ve kişi iyeliği","",
             f"**{m['match']}/30 görev ve varsa beklenen bağ uyumu.** "
             f"Tercih yolu bulunan konumlarda aynı öneride yol desteği {m['preferred_pair']}/{m['eligible']}. "
             f"{m['conflict']} uyuşmazlık ve {m['deferred']} erteleme.","",
             "## Dört dal","","| Dal | Görev | Tercih edilen yol | Tek öneri ve görev | Yanlış bağ veya görev | Erteleme |",
             "|---|---:|---:|---:|---:|---:|"]
    for (b,v),label in zip(t["branches"].items(),("İkinci kişi iyeliği","Birinci tekil istek","Ad yüklemi","Birinci kişi iyeliği")):
        pair = f"{v['preferred_pair']}/{v['eligible']}" if v["eligible"] else "—"
        lines.append(f"| {b} · {label} | {v['match']}/{v['total']} | {pair} | {v['unique']} | {v['conflict']} | {v['deferred']} |")
    state = {True:"desteklendi",False:"desteklenmedi",None:"adaylar arasında yok"}[t["implicit"]]
    lines += ["",f"Beş karşı örneğin {t['false_positive']} tanesinde dal önerildi. Örtük iyelik kontrolünde tercih {state}. "
              f"Hedeflerin dışında {t['extra']} öneri var. {len(s['checks'])} yapay sınama geçti.","",
              "P444 bağlantıları ve P296 ile P403 önerileri önceden görülmüştür. "
              "Bu tablo gelişim amaçlı görev uyumunu gösterir. Kaynak etiketi ile inceleme tercihi ayrı tutuldu.","",
              "## Ayrı P466 denetimi","",
              f"İki eski sorundan {p['fixed']}/2 tanesinde beklenen bağ bulundu. Önceki 12 bağlantının {p['kept']}/12 kadarı aynen korundu. "
              f"Toplam bağlantı {p['matched']}/14, uyumlu adayla birlikte {p['supported']}/14. "
              f"Altı kontrolün {p['controls_same']}/6 kadarı aynı kaldı. Hedef ve kontroller dışında {len(p['extra_changed'])} değişiklik var.",
              "", "P21 ve kaynak etiketleri değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
              "[Ana tablo](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · [P466](p466.tsv) · "
              "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
              "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
