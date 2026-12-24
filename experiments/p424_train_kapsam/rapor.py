"""Ana TRAIN için sayım raporu. Bağ sayısı ile sözcük sayısını ayırır."""
from .sayim import GENERAL, FUNNEL

TITLE = {"p418": "P418 · bütün çiftler", "rf_open": "P419 · kapsamı geçen",
         "tk_open": "P420 · açık", "zed_open": "P422 · açık", "ek_open": "P423 · açık",
         "dual": "Yalın ad ve ilgi yarışan sol konum", "adjacent": "Bitişik üçüncü kişi iyelikli baş",
         "linked": "P418’de bağı bulunan", "reviewable": "P419’da varsayım",
         "eligible": "P420’de yalnız yalın ad uyarısı", "open": "P422 ZED’de açık",
         "parallel": "Paralel belirtme tanığı var", "person": "Kişi karşılaştırılabiliyor",
         "changed": "P423 ile askıya geçen", "signal": "Tüm yerel çiftlerde zayıflayan özne yorumu",
         "signal_blocked": "İşaret var, bağ kurulamamış veya engelli",
         "signal_held": "İşaret var, başka nedenle değişmiyor",
         "without_prior": "Önceki pilot içerikleri dışında yerel çift",
         "without_cards": "Ayrıca iki ucu da P416 kartları dışında",
         "new_changed": "Pilot içerikleri dışında değişen",
         "new_change_no_card": "Değişen ve kart uçları da dışarıda"}
REASON = {"no_link": "P418 çifti yok", "blocked": "Kapsam engeli", "supported": "Doğrudan destekli",
          "other_tk": "Tek yalın ad gerekçesi yok", "held": "ZED zaten askıda",
          "no_parallel": "Paralel belirtme yok", "unavailable": "Yerel kişi yolu incelenemedi",
          "no_person": "Kişi karşılaştırılamadı", "compatible": "Özne olabilir", "changed": "Karar değişti"}


def fmt(n):
    return f"{n:,}".replace(",", ".")


def table(counts, names):
    lines = ["| Aşama | Sayı | Tekil | Cümle | İçerik | Belge | İlgi kökü | Yalın kök | Baş kökü |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name in names:
        fields = [fmt(counts[name][k]) for k in
                  ("n", "unique", "sentences", "contents", "documents", "gen", "bare", "heads")]
        if name in GENERAL:
            fields[-2] = "—"
        lines.append("| " + " | ".join([TITLE[name], *fields]) + " |")
    return lines


def ranked(counts):
    return ", ".join(f"{k} ({fmt(n)})" for k, n in sorted(counts.items(), key=lambda v: (-v[1], v[0]))) or "yok"


def report(s):
    t, c, reg = s["totals"], s["counts"], s["regression"]
    n = lambda key: fmt(c[key]["n"])
    lines = ["# P424 · Ana TRAIN kapsamı", "",
             f"**{fmt(t['sentences'])} cümle kaydı** · {fmt(t['unique_contents'])} farklı içerik · "
             f"{fmt(t['documents'])} belge · {fmt(t['tokens'])} kaynak konumu.",
             "", f"**{n('adjacent')} bitişik çiftin {n('open')} tanesi** P422 sonrasında açıktı. "
             f"P423 ek işaretiyle {n('changed')} bağ askıya geçti. "
             f"Bunların {n('new_changed')} tanesi önceki pilot içeriklerinin dışında.",
             "", f"Ayrı özne yorumu {n('signal')} yerel çiftte zayıfladı. "
             f"Bunların {n('signal_blocked')} tanesi önceki kapsamdan geçemedi. "
             "Bu sayılar doğruluk ölçmez. Hiçbir karar üretime uygulanmadı.", ""]
    if not reg["exact"]:
        lines += ["**Kayıtlı P420 bağlarıyla fark var.** Önce result.json içindeki regression bölümünü inceleyin.", ""]
    lines += ["## Ortak tamlama algoritması", "",
              "Açık bağlar varsayımları ve doğrudan desteklenen çiftleri içerir. "
              "Tekil sütunu aynı içerikte aynı uçların tekrarını bir kez sayar.", "",
              *table(c, GENERAL), "", "## Yalın ad ile ilgi eki yarışması", "",
              "İlk satır sol sözcük konumlarını, devamı bitişik bağları sayar. "
              "Kökler olası P21 okumalarıdır. Bir konumda birden fazla kök bulunabilir.", "",
              *table(c, ("dual",)+FUNNEL), "", "## İşaret, tekrar ve geçmiş kapsamı", "",
              *table(c, ("signal", "signal_blocked", "signal_held", "without_prior",
                         "without_cards", "new_changed", "new_change_no_card")), "",
              f"{fmt(t['duplicate_rows'])} tekrar kaydı var. Önceki {s['prior_sentences']} pilot TRAIN adresi "
              f"{s['prior_contents']} farklı içeriğe karşılık geliyor. Kart kapsamı yalnız uç adresleriyle karşılaştırıldı.",
              "", "## İlk durma nedeni", "", "| Neden | Çift | Örnek adres ve yüzey |", "|---|---:|---|"]
    for name, title in REASON.items():
        values = s["examples"].get(name, [])
        example = " · ".join(x["address"][0]+" "+x["phrase"].replace("|", "/") for x in values)
        lines.append(f"| {title} | {fmt(s['stops'].get(name, 0))} | {example or '—'} |")
    lines += ["", "Bir bağda birden çok kapsam engeli olabilir. Aşağıdaki nedenler toplanamaz.", "",
              "- Kalan P419 engelleri · "+ranked(s["reasons"]),
              "- Özne yorumu zayıfladığı hâlde engellenenler · "+ranked(s["signal_barriers"]),
              "- Kişi karşılaştırılamayan açık paralel çiftler · "+ranked(s["no_person"]),
              "", "## P423’teki doğal örneklerin tam cümleleri", ""]
    for tag, comparison in s["anchors"].items():
        desc = "yerel çift bulunmadı"
        if comparison["found"]:
            same = "işaretler aynı" if comparison["matches"] else "işaretler değişti"
            desc = same + " · " + REASON[comparison["stop"]]
        lines.append(f"- {tag} · {comparison['sid']}/{comparison['i']} · {desc}")
    lines += ["", "## Kayıt denetimi", "",
              f"- Eski TRAIN karşılaştırmasında {reg['reference']} referans bağ, {reg['observed']} gözlenen bağ, "
              f"{len(reg['missing'])} eksik ve {len(reg['differences'])} farklı veya ek bağ.",
              "- Kaynak konumları · "+ranked(s["inventory"]["positions"]),
              f"- {len(s['checks'])} yapısal sınama geçti. Üç yazım ve 52 aday eksikliği ayrı tutuldu.",
              "- Ajan taslağı ve geliştirme gözlemidir. Kapalı TEST, eğitim ve üretim değişikliği yok.",
              "", "[Kökler](kokler.json) · [Yerel çiftler](adaylar.jsonl) · [Tarama](tarama.jsonl) · "
              "[Sayımlar](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
