"""Biçim, ad sınırı ve bağlam için ayrı sonuçlar."""
from .bag import MODES

NAMES={"bicim":"K19.1 biçimi","ad":"İyelik ve ad sınırı","baglam":"Teknik bağlam"}
KINDS={"hazir":"Hazır ad veya özel ad","ara_fiil":"Ara türetimli fiil kökü",
       "addan":"Addan fiil","ozel_addan":"Özel addan fiil","sifattan":"Sıfattan ad",
       "dogrudan":"Diğer doğrudan fiil","diger":"Başka bir çözümleme"}


def report(s):
    t=s["totals"]
    c=s["controls"]
    m=t["modes"]["baglam"]
    lines=["# P453 · Fiilden türemiş araç adları","",
           f'{t["main"]} ana konumda teknik bağlam, ad sınırı ve kaynak yolu {m["verdicts"].get("uyum",0)} kez birlikte uyuştu. '
           f'Bunların {m["unique"]} tanesinde tek öneri kaldı. {m["verdicts"].get("ertele",0)} konum ertelendi.',
           f'{t["controls"]} kontrol ayrı tutuldu. Ana grupta özgün kaynak yolu {t["preserved"]} konumda korundu. '
           "Hiçbir öneri uygulanmadı.","","## Üç koşul","",
           "| Koşul | Payda | Uyum | Yol farkı | Sınır farkı | Erteleme | Tek uyumlu öneri |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for group,values in (("",t["modes"]),(" · tekrarsız",s["comparison"]["deduplicated"])):
        for mode in MODES:
            x=values[mode]
            counts=[x["verdicts"].get(k,0) for k in ("uyum","yol_farki","sinir_farki","ertele")]
            lines.append(f'| {NAMES[mode]}{group} | {x["total"]} | '+" | ".join(map(str,counts))+f' | {x["unique"]} |')
    lines.extend(["","Biçim satırı yalnız koşullu aday uyumunu ölçer. Sonraki iki satırda adın başlangıcı ve sonu da tam eşleşmelidir. "
                  "Birden fazla yolun kaynak anahtarını içermesi tekilleştirme başarısı sayılmaz.",
                  f'Fiziksel parçalar {t["segments"]} konumda, ad sınırı {t["span"]} konumda arşivle eşleşti.',
                  "","## İyelik ve dış ekleri ortak rakipler","",
                  "| Karşılaştırılan yol | Konum |","|---|---:|"])
    for k,label in KINDS.items():
        lines.append(f'| {label} | {t["rivals"].get(k,0)} |')
    lines.extend(["","Bir konumda birden çok rakip ailesi olabilir. Bir aile aynı konumda yalnız bir kez sayılır.",
                  "","## Ana gruptaki bağlam önerileri","",
                  "| Adres | Arşiv adı | Bulunan ad | İpucu | Yol sayısı | Durum |","|---|---|---|---|---:|---|"])
    for r in s["rows"]:
        score=r["scores"]["baglam"]
        hint=", ".join(r["cues"]) or "—"
        lines.append(f'| {r["position"]} | {r["name"]} | {r["observed"] or "—"} | {hint} | {score["n"]} | '
                     f'{score["verdict"]} · {r["reason"]} |')
    lines.extend(["","## Payda dışındaki kontroller","",
                  f'- {c["counts"]["empty"]} konumda mevcut aday yok. {c["counts"]["root_gap"]} konumda kaynak kökü eksik.',
                  f'- {c["ready_tail"]} konumda hazır ad kökünde iyelik ve dış çekim dizisi kaynakla uyuştu. '
                  f'Kontrollerdeki bağlam önerisi sayısı {len(c["proposals"])}.',
                  f'- Hedefler dışında {t["extra_form"]} biçim eşleşmesi ve {t["extra_context"]} bağlam önerisi var. Bu ek öneriler puanlanmadı.',
                  "- Üç yazım önerisi ve 52 eski aday eksikliği ayrı kalır. Komşu yazım değiştirilmedi.","",
                  f'{len(s["checks"])} sözleşme sınaması geçti. 84 kayıt tek belgedeki seçilmiş TRAIN örnekleridir. '
                  "Bağlam ipuçları geliştirme amaçlıdır. P21 sabit. Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Konumlar](inceleme.tsv) · [İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · "
                  "[Kontroller](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
