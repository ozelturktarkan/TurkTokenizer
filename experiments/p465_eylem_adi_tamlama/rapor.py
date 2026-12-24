"""Kayıtlı sonuçlardan Markdown üret."""
from .bag import MODES


def report(summary):
    t = summary["totals"]
    a, b = t["stages"]["ortak"], t["controls"]["ortak"]
    comp = summary["comparison"]
    rivals, deferred = comp["rivals"]["ortak"], comp["deferred"]["ortak"]
    counts = t["retained"]
    names = ("P464", "Yalın ad da açık", "Ek fiil de tanındı", "Karma eşgüdüm dahil")
    def yes(value):
        return "—" if value is None else ("evet" if value else "hayır")
    lines = [
        "# P465 · Eylem adı ve belirtisiz ad tamlaması", "",
        f"**Beş hedefte {a['match']}/5 beklenen bağ**, {a['joint']}/5 aynı bağlantıda iki kaynak yolu. "
        f"{a['deferred']} erteleme, {a['conflict']} uyuşmazlık. "
        f"Karşılaştırmada önceki önerilerin {b['preserved']}/36’sı korundu.", "",
        "## Beş hedef", "",
        "| Koşul | Bağ | Kaynak çifti | Erteleme | Uyuşmazlık | Tek hedef yolu | Tek çift |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for name, mode in zip(names, MODES):
        v = t["stages"][mode]
        lines.append(f"| {name} | {v['match']}/5 | {v['joint']}/5 | {v['deferred']} | "
                     f"{v['conflict']} | {v['unique']} | {v['unique_pair']} |")
    lines += ["", "| Öbek | Dayanak | Bağ | Kaynak çifti | Hedef yolu | Baş yolu | Rakip |",
              "|---|---|---|---|---:|---:|---|"]
    for item in summary["rows"]:
        s = item["scores"]["ortak"]
        risks = " / ".join(item["analyses"]["ortak"]["risks"]) or "—"
        lines.append(f"| {item['raw']} … {item['anchor_raw']} | {s['reason']} | {yes(s['match'])} | "
                     f"{yes(s['joint'])} | {s['count']} | {s['head_count']} | {risks} |")
    lines += ["",
        f"Yalın ad ve eylem adı birlikte {rivals['both']}/3 konumda desteklendi. "
        f"Kaynak çifti yalın adla {rivals['lexical_pair']}/3, eylem adıyla {rivals['derived_pair']}/3 konumda desteklendi. "
        "Birden çok yolun açık kalması tek kök seçimi sayılmaz.", "",
        f"P464’teki iki ertelemede {deferred['match']}/2 beklenen bağ bulundu. "
        f"Karma eşgüdümde eş ve dış adın kaynak desteği {deferred['peer_support']}/1. "
        f"Açık kalan eşgüdüm kapsamı sayısı {deferred['scope_open']}. "
        "Ortak baş önerisi, ilk ögenin bağımsız kalma olasılığını dışlamaz.", "",
        "## Karşılaştırma ve koruma", "",
        f"- 36 konumda aynı karar {b['exact']}/36, önceki bağ ve yolların korunması {b['preserved']}/36. "
        f"Kaynak çifti {b['joint']}/{b['eligible']}. İki “kapatma”da eksiz ad P21 adaylarında yok.",
        f"- Kaybedilen bağlantılar {', '.join(comp['lost']) or 'yok'}. "
        f"Bu iki grubun dışındaki değişiklik sayısı {t['extra']}.",
        f"- Beş yerel bağda {counts['local']}/5, olumsuz çekimlerde {counts['negative']}/6, ortak başlarda "
        f"{counts['shared']}/7. “Yeniden başlatma ve kapatma” bağının korunması {yes(t['special'])}.",
        f"- “Hakkında” için {counts['about']}/4 baş adresi korundu. Bu dört bağ 36’nın içinde.",
        f"- P451’de {t['natural']}/33 doğal örnek ve {t['designs']}/16 tasarım. Doğal grupta {t['commands']}/26 emir. "
        f"Kararı aynı kalan {t['unchanged']}/49.",
        f"- {t['traces']} fiziksel aday listesi denetlendi. {len(summary['checks'])} yapay sınama geçti.", "",
        "Kaynak uyumu aynı bağlantıdaki iki yolun desteklenmesidir. Tek çift sayımı desteklenen yollar arasındadır. "
        "İlişki beklentileri ajan taslağıdır. Önceden görülmüş TRAIN örnekleri bağımsız başarı ölçümü vermez. "
        "Kaynak etiketleri ve P21 değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.", "",
        "[Hedefler](inceleme.tsv) · [Karşılaştırma](karsilastirma.tsv) · [Koruma](koruma.tsv) · "
        "[Aşamalar](karsilastirma.json) · [Kontroller](kontroller.json) · [Sonuç](result.json) · "
        "[İzler](izler.jsonl) · [P451](p451_izler.jsonl) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
