"""Aday çifti ve yargı adresini ayrı raporla."""
from .bag import MODES,LABELS


def names(ids):
    return ", ".join(ids) or "—"


def mark(value):
    return "evet" if value else ("hayır" if value is False else "—")


def word(b):
    return b["witness"]["raw"] if b["witness"] else "—"


def report(summary):
    totals=summary["totals"]
    groups=totals["groups"]
    train=groups["TRAIN"]["joint"]
    calib=groups["CALIB"]["joint"]
    last=totals["predicate"]["joint"]
    rows={r["id"]:r for r in summary["rows"]}
    recovered=set(last["target_matches"]) & set(summary["deferred"])
    fixed=set(last["target_matches"]) & set(summary["review"])
    lines=["# P449 · İkilemenin sağındaki yargı","",
        f"İki ertelemenin {len(last['recovered'])} tanesinde ikili bağ kuruldu. Hedef adres ve kaynak yolu da "
        f"arandığında {len(recovered)}/2 erteleme ve {len(fixed)}/5 yargı uyuşmazlığı öneriyle eşleşti. "
        f"Önceki zaman bağlantılarından TRAIN {len(train['held'])}/31, CALIB {len(calib['held'])}/3 korundu.","",
        "Daha önce incelenmiş P288 paneli ve P448 adayları kullanıldı. Hedef adresler ajan önerisidir. "
        "Kaynak anahtarının yargıyı desteklemesi gerçek sözdizimsel bağı tek başına doğrulamaz.","",
        "## İki erteleme ve beş uyuşmazlık","",
        "| Kod | Öbek | P448 | Önerilen | P449 | Kanıt | Kaynak yolu | Çift ve hedef |",
        "|---|---|---|---|---|---|---|---|"]
    for c in summary["deferred"]+summary["review"]:
        r=rows[c]
        old=r["modes"]["base"]
        new=r["modes"]["joint"]
        why=(new["witness"] or {}).get("kind","—")
        proof=(new["source_predicate"] or {}).get("match")
        lines.append(f"| {c} | {r['question']['pair']} | {word(old)} | {r['anchor']['raw']} | "
                     f"{word(new)} | {why} | {mark(proof)} | {mark(new['target_match'])} |")
    lines+=["","S03’te ortak zaman önerisi ilk fiilin çekimli okumasını da olası görür. "
            "S16’da hedef, açıklamayı izleyen ana yüklemdir. S21’de bulunma hâlli ad yüklemi önerilir.","",
            "## Yargı denetimi · ana TRAIN","",
            "| Koşul | Ertelenen çift bağlandı | Adres ve yol | Beş hedef | Kaynakla uyum | Aynı adreste kalan |",
            "|---|---:|---:|---:|---:|---:|"]
    for m,title in zip(MODES,LABELS):
        v=totals["predicate"][m]
        hit=set(v["target_matches"])
        lines.append(f"| {title} | {len(v['recovered'])}/2 | {len(hit & set(summary['deferred']))}/2 | "
                     f"{len(hit & set(summary['review']))}/5 | {len(v['compatible'])}/27 | {len(v['stable'])}/22 |")
    lines+=["",f"Önceden uyumlu 22 yargıda değişenler veya kaynak desteğini kaybedenler · {names(last['changed'])}."]
    for split in ("TRAIN","CALIB"):
        lines+=["","## "+split,"",
                "| Koşul | Birlikte | Tek çift | Eski bağ korundu | Zaman dışı korundu | Fazla zaman bağı | Erteleme |",
                "|---|---:|---:|---:|---:|---:|---:|"]
        for m,title in zip(MODES,LABELS):
            g=groups[split][m]
            lines.append(f"| {title} | {g['matches']}/{g['temporal']} | {g['unique']} | {len(g['held'])}/{g['prior']} | "
                         f"{len(g['protected_other'])}/{g['other']} | {g['false_time']} | {g['deferred']} |")
        g=groups[split]["joint"]
        lines+=["",f"Bozulan eski bağlar · {names(g['broken'])}. Yargısı değişen eski bağlar · {names(g['changed_predicate'])}.",
                "",f"Önerilen zaman yolu kaybı solda {g['lost'][0]}, sağda {g['lost'][1]}. "
                f"Varsayımsal süzmede elenen kaynak yolları solda {names(g['source_excluded'][0])}, "
                f"sağda {names(g['source_excluded'][1])}."]
    ctl=totals["controls"]["joint"]
    lines+=["","## Ayrı kontroller","",
            f"Gelir adı {ctl['kept']}/6 korundu. Zaman bağı sayısı {ctl['linked']}. "
            f"Tasarımlarda {ctl['matched']}/{ctl['design']} karar beklentiyle uyuştu. Boş hedef erteleme beklentisidir.","",
            "| Kod | Tasarım | Hedef | P448 kuralı | P449 | Uyum |","|---|---|---|---|---|---|"]
    for d in summary["design"]:
        q=d["question"]
        b=d["modes"]["joint"]
        lines.append(f"| {d['code']} | {q['label']} | {q['target'] or '—'} | "
                     f"{word(d['modes']['base'])} | {word(b)} | {mark(b['match'])} |")
    lines+=["","S31 ve S32 aynı metni yineler. 44 çift 43 ayrı metinden gelir. "
            "Zamanın sağ yolu soldan türetilen karşılaştırma varsayımıdır. "
            "P21 ve kaynak etiketleri değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
            "[176 karşılaştırma](inceleme.tsv) · [İzler](izler.jsonl) · [Çiftler](karsilastirma.json) · "
            "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
