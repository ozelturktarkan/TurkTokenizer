"""Ayrı paydalarla P446 koşu özeti."""
from .bag import MODES,LABELS
from .olcum import EXPECTED

TITLES={"local":"Yerel tarz","previous":"Önceki eylem","noun":"Ad niteliği",
        "predicative":"Nesne niteliği","equative":"Eşitlik"}


def report(result):
    totals=result["totals"]
    groups=totals["groups"]
    final=totals["modes"]["context"]
    c=totals["controls"]
    rows=result["rows"]
    prior=groups["previous"]["context"]
    adv=groups["local"]["context"]
    adj=groups["noun"]["context"]
    lines=["# P446 · Eylemin tarzı ve adın niteliği","",
        f"Son koşulda arşivde önerilen baş ile çözümleme yolu, cümle içi zarflarda **{adv['correct']}/29**, "
        f"önceki eylemlerde **{prior['correct']}/2**, ad nitelemelerinde **{adj['correct']}/3** birlikte bulundu. "
        f"İki özel kontrolün {sum(groups[g]['context']['retained'] for g in ('predicative','equative'))}/2 tanesinde önerilen yol korundu.","",
        "36 TRAIN konumu, 33 cümle ve 32 farklı metin. Aynı metnin iki kaydı ayrı adreslerdir. "
        "Öneriler önceki ajan incelemelerinden gelir. Bu karşılaştırma bağımsız bir değerlendirme değildir.","",
        "| Koşul | Yerel zarf | Önceki eylem | Ad | Yanlış bağ veya yol | Bağ yok | Öneri kaybı | Kaynak kaldı |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m,label in zip(MODES,LABELS):
        s=totals["modes"][m]
        lines.append(f"| {label} | {groups['local'][m]['correct']}/29 | {groups['previous'][m]['correct']}/2 | "
                     f"{groups['noun'][m]['correct']}/3 | {s['wrong']} | {s['no_link']} | {s['lost']} | {s['source_kept']}/36 |")
    lines.extend(["","Yanlış bağ veya yol ile bağ yok sütunları yalnız 34 ilişkiyi kapsar. "
        "Öneri kaybı ve kaynak korumasında iki özel kontrol de vardır. Eksik aday kayıp sayılmaz.",
        f"Son koşulda {final['missing']} eksik öneri, {final['detected']} biçim işareti ve "
        f"yalnız beklenen yolun kaldığı {final['unique']} konum var. K15.2 dalı {final['branches']['K15.2']}, "
        f"K15.3 dalı {final['branches']['K15.3']} kez etkinleşti. Dalın çalışması tek başına başarı sayılmaz.","",
        "## İki özel kontrol","","Nesneye yüklenen sıfat ve eşitlik hâli doğrudan K15.3 başarısı sayılmaz. "
        "Bu örneklerde önerilen anahtarın korunmasına ve ek bağlara bakılır.",""])
    for row in rows:
        q=row["question"]
        if q["task"] in EXPECTED:
            continue
        s=row["modes"]["context"]
        kept="korundu" if s["retained"] else "kalmadı"
        branch=", ".join(s["branches"]) or "yok"
        head=s["linked"] or "yok"
        lines.append(f"- {row['id']} · {q['word']} {q['anchor_word']} · Önerilen yol {kept}. Dal {branch}. Bağ {head}.")
    lines.extend(["","## Son koşul","","| Kod | Sözcük | Grup | Arşiv başı | Bağ adresi | Baş ve yol | Öneri kaldı | Kaynak kaldı | Yol sayısı |",
                  "|---|---|---|---|---|---|---|---|---:|"])
    def yn(ok):
        return "evet" if ok else "hayır"
    for row in rows:
        q=row["question"]
        s=row["modes"]["context"]
        check=yn(s["correct"]) if q["task"] in EXPECTED else "kontrol"
        lines.append(f"| {row['id']} | {q['word']} | {TITLES[q['task']]} | {q['anchor_word']} ({q['anchor']}) | "
                     f"{s['linked'] or '—'} | {check} | {yn(s['retained'])} | {yn(s['source_kept'])} | {len(s['kept'])} |")
    agreement=sum(v["same_head"] and v["same_keys"] for v in result["replay"])
    lines.extend(["","## Kapsam","",
        f"Ad koşulunda P445 ile ortak dört konumun {agreement}/4 tanesinde baş ve kalan yollar aynı. "
        f"Ana ölçüm dışındaki {totals['extras']} ek biçim izlerde bulunabilir. "
        f"Altı eski çiftin {c['kept']}/6 tanesinde iki uç korundu. Çiftler açık kontrol olarak tutulur.","",
        f"{len(result['checks'])} yapısal sınama geçti. Eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yok.","",
        "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırmalar](karsilastirma.json) · "
        "[Ayrı kontrol](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
