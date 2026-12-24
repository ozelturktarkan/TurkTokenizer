"""Etiket karşılaştırmasını ve tek temsil tercihini ayır."""
from .bag import MODES

TITLES={"komsu":"Sağ komşu","obek":"Eşgüdümlü ara öbek de var","ortak":"İyelik ve belirtme birlikte",
        "tercih":"Ayrı çoğul tercihi"}
GROUPS={"nesne":"Belirtme","iyelik":"İyelik + belirtme","ilgi":"İlgi kontrolü","kapsam":"Kapsam açık"}


def report(s):
    t=s["totals"]
    main=t["stages"]["ortak"]
    c=s["controls"]
    cue=c["cue"]
    rows=s["rows"]
    lines=["# P455 · İyelik ve belirtme","",
           f'12 konumun 10’unda eylem bağı için bir inceleme taslağı var. Ortak koşulda '
           f'{main["verdicts"].get("uyum",0)}/10 konumda kaynak yolu ve beklenen eylem birlikte desteklendi. '
           f'{main["unique"]} tek öneri, {main["multiple"]} çoklu eşleşme var.',
           f'İki ayrı konumda {t["overreach"]} nesne önerisi çıktı. {t["source_kept"]}/12 kaynak yolu korundu.',
           "","## Aşamalar","",
           "| Koşul | Uyum | Tek | Çoklu | Yol farkı | Eylem farkı | Erteleme |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for mode in MODES:
        n=t["stages"][mode]
        v=n["verdicts"]
        lines.append(f'| {TITLES[mode]} | {v.get("uyum",0)} | {n["unique"]} | {n["multiple"]} | '
                     f'{v.get("yol_farki",0)} | {v.get("eylem_farki",0)} | {v.get("ertele",0)} |')
    lines.extend(["", "Uyum, arşivdeki sözcük anahtarının ve taslaktaki eylem konumuyla kaynak anahtarının öneriler arasında bulunmasıdır. "
                  "Son satırdaki tercih ana sayımdan ayrıdır.",
                  f'K04.1 dalında {t["branches"]["K04.1"]}/10 kaynak yolu desteklendi. '
                  f'Altı iyelikli nesnede K04.3 ile kaynak yolu '
                  f'{sum(r["branches"]["K04.3"]["hit"] for r in rows if r["group"]=="iyelik")}/6, '
                  f'sol komşunun tam anahtarı {t["left_supported"]}/6 kez desteklendi.',
                  "","## Konumlar","",
                  "| Adres | Biçim | Taslak | Sol bağ | Eylem veya baş | Ortak koşul | Yol | Tercih |",
                  "|---|---|---|---|---|---|---:|---:|"])
    for r in rows:
        other=r["action"] or r["head"]
        label=(other["raw"]+" · "+other["position"]) if other else "—"
        left=(r["left"] or {}).get("raw","—")
        verdict=r["scores"]["ortak"]["verdict"]
        lines.append(f'| {r["position"]} | {r["raw"]} | {GROUPS[r["group"]]} | {left} | {label} | '
                     f'{verdict} | {len(r["common"])} | {len(r["preference"])} |')
    if cue["unique"]:
        finding="Ortak koşulda kaynak anahtarı tek öneri oldu."
    elif cue["preference_only"]:
        finding="Ortak koşulda alternatifler kaldı. Ayrı çoğul tercihi kaynak anahtarını tek öneriye indirdi."
    elif cue["joint_hit"]:
        finding="Kaynak anahtarı desteklendi. Alternatifler açık kaldı."
    else:
        finding="Ortak koşul kaynak anahtarını desteklemedi."
    lines.extend(["","## P454 · performans verilerini","",finding,
                  f'Önceki yardımcı yol ortak önerilerde {"kaldı" if cue["old_in_joint"] else "yer almadı"}. '
                  "P454’ün araç adı kararı ve kaynak veriler değiştirilmedi.",
                  "","## Ayrı inceleme",""])
    for r in rows:
        if r["expected"]:
            continue
        outcome="nesne önerildi" if r["common"] else "nesne önerilmedi"
        head="baş ve kaynak anahtarı eşleşti" if r["head_ok"] else "baş doğrulanamadı"
        lines.append(f'- {r["position"]} · {r["raw"]} için {outcome}, {head}.')
    lines.extend(["","“Günlük verileri kaynağına” için belirtme etiketi tek başına nesne bağlantısını kanıtlamaz. "
                  "“Verilerinin görsel bir temsilini” öbeğinde ilgi eki taşıyan ilk ad ile belirtme eki taşıyan baş ayrı incelenir.",
                  "",f'P454’ün {t["previous_matches"]} kayıtlı eşleşmesi, {len(c["single"])} tek önerisi, '
                  f'{len(c["deferred"])} ertelemesi ve {t["controls"]} kontrolü ayrı denetlendi. '
                  f'Hedef dışı {t["extra"]} K04 önerisi puanlanmadı. Önceki deney tekrar çalıştırılmadı.',
                  f'{len(s["checks"])} yapay sınama geçti. Sonuçlar tek TRAIN belgesinin geliştirme kayıtlarıdır. '
                  "P21 sabit. Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Aşamalar](karsilastirma.json) · "
                  "[Önceki kontroller](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
