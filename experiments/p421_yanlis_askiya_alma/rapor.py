"""P421 koşusunun özetini kayıtlı kararlarla yaz."""
from .karsilastir import MODES

LABELS = {"alignment": "Sınır uyuşmadı", "incomplete": "Arama eksik",
          "missing_role": "Beklenen rol yok", "no_pair": "Çift yok",
          "scope": "Kapsam engeli", "pair_filtered": "Yol elendi",
          "supported": "Destekli", "hypothesis": "Varsayım", "defer": "Askıda"}
WHY = {"bare_compound": "Yalın ad ve belirtisiz tamlama alternatifi",
       "infinitive_postposition": "Mastar ve ilgeç",
       "personal_subject": "Kişi zamiri ve fiilimsi uyumu",
       "competing_verbal_head": "İki başla uyum"}


def report(summary, rows):
    tk = summary["modes"]["TK"]
    if tk["eligible"]:
        line = (f"P420’nin denetleyebildiği {tk['eligible']} beklenen ilişkiden "
                f"{len(tk['lost'])} tanesi TK ile yanlışlıkla askıya alındı.")
    else:
        line = "Beklenen ilişkiler P420 denetimine ulaşmadı. Yanlış askıya alma ölçülemedi."
    out = ["# P421 · Doğru bağlar askıya alındı mı?", "", line,
           f"Dört beklenen bağdan {len(tk['kept'])} tanesi zincirde açık kaldı.", ""]
    if summary["not_tested"]:
        out += ["P420 karşılaştırmasına girmeyen örnekler " + ", ".join(summary["not_tested"]) + ".", ""]
    out += ["## Ayrıntılar", "",
            "| Kod | Beklenti | İlişki | P419 | T | K | TK |",
            "|---|---|---|---|---|---|---|"]
    for row in rows:
        relation = "Korunsun" if row["positive"] else "Yanıltıcı"
        outcomes = [LABELS[row["outcomes"][m]] for m in MODES]
        out.append(f"| {row['case']} | {relation} | {row['phrase']} | " + " | ".join(outcomes) + " |")
    out += ["", "T sözcük türünü, K aynı ilgi yoluyla kişi uyumunu, TK ikisini ve zamir alternatifini inceler.",
            "", "## Kararı açıklayan kayıtlar", ""]
    for row in rows:
        reasons = row["modes"].get("TK", {}).get("reasons", [])
        notes = [WHY.get(r, r) for r in reasons] if row["outcomes"]["TK"] == "defer" else []
        if row["outcomes"]["TK"] == "scope":
            notes.append("P419 sonrasında kalan kapsam engelleri " + ", ".join(row["remaining"]))
        if row["traces"]:
            notes.append(f"Uzak baş olarak {len(row['traces'])} kişi uyumu kaydı var. Bu iz tek başına bağ kurmaz")
        if row["projected"] is False:
            notes.append("P416 koşullu aday karşılaştırmasında beklenen yol çifti kalmadı")
        if row["false_deferral"]:
            notes.append("Beklenen bağ askıya alındı")
        if not notes:
            notes = [LABELS[row["outcomes"]["TK"]]]
        out.append(f"- {row['case']} · {row['phrase']} — " + ". ".join(notes) + ".")
    neg = tk["negative"]
    if neg == "defer":
        note = "D’de yakın yanıltıcı bağ askıya alındı."
    elif neg in ("hypothesis", "supported"):
        note = "D’de yakın yanıltıcı bağ açık kaldı."
    else:
        note = "D’de yakın yanıltıcı bağ P420’ye gelmedi. Bu durum P420 başarısı sayılamaz."
    out += ["", note + " Uzak doğru ilişki yukarıda ayrı değerlendirildi.", "",
            "P416’nın aday karşılaştırması ayrı bir denetimdir. P420’de açık kalan varsayım "
            "tek bir morfolojik yol seçildiğini göstermez. Dört tasarlanmış örnekten genel başarı oranı çıkarılamaz.",
            "", "[Dört ham kayıt ve adaylar](baglar.jsonl) · [Beş ilişki](hedefler.json) · "
            "[Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(out)
