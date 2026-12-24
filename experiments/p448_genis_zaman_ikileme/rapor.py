"""İki yolun birlikte uyumu ile görev kararını ayrı sun."""
from .bag import MODES,LABELS


def report(result):
    g=result["totals"]["groups"]
    ctl=result["totals"]["controls"]["joint"]
    a=g["TRAIN"]["joint"]
    b=g["CALIB"]["joint"]
    lines=["# P448 · Geniş zaman ikilemesinin iki üyesi","",
        f"Son koşulda önerilen sol ve sağ yollar aynı çiftte TRAIN **{a['matches']}/{a['temporal']}**, "
        f"CALIB **{b['matches']}/{b['temporal']}** zaman örneğinde birlikte bulundu. "
        f"Zaman dışı kullanımlarda fazladan zaman bağlantısı TRAIN {a['false_time']}/{a['other']}, "
        f"CALIB {b['false_time']}/{b['other']}.","",
        "P288’in daha önce incelenmiş panelidir. Sağ zaman yolu soldaki öneriyle aynı türetimi taşıyan olumsuz "
        "fiil varsayımıdır. Adaylar P21’den gelir. Bu çalışma bağımsız bir değerlendirme değildir."]
    for split in ("TRAIN","CALIB"):
        z=g[split]["joint"]
        lines.extend(["","## "+split,"",
              "| Koşul | K11.1 sol | K11.2 sağ | Aynı çift | Tek çift | Fazladan zaman bağı | Tarz | Sıfat | Erteleme |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for m,title in zip(MODES,LABELS):
            s=g[split][m]
            style=s["roles"]["tarz"]
            adj=s["roles"]["sıfat"]
            adj_text=f"{adj['correct']}/{adj['n']}" if adj["n"] else "—"
            n=s["temporal"]
            lines.append(f"| {title} | {s['one_side'][0]}/{n} | {s['one_side'][1]}/{n} | {s['matches']}/{n} | "
                         f"{s['unique']} | {s['false_time']}/{s['other']} | {style['correct']}/{style['n']} | {adj_text} | {s['deferred']} |")
        lines.extend(["",f"{z['aligned']}/{z['n']} çift hizalandı. {z['forms']} konumda en az bir eşleşen yol çifti vardı. "
            f"Beklenen zaman çifti {z['reachable']}/{z['temporal']} konumda erişilebilirdi. "
            f"Zaman dışı {z['other']} örneğin {z['other_intact']} tanesinde tüm adaylar kaldı.",
            f"Son koşulda karşılaştırılabilir ve erişilebilir kaynak yolları solda {z['source_kept'][0]}/{z['source_available'][0]}, "
            f"sağda {z['source_kept'][1]}/{z['source_available'][1]} korundu. "
            f"Kanonik kaynak anahtarı sayıları sırasıyla {z['source_known'][0]} ve {z['source_known'][1]}. "
            f"Önerilen zaman yollarının kaybı solda {z['lost'][0]}, sağda {z['lost'][1]}.","",
            "| Kod | İkileme | Arşiv | Son karar | Olası çift | Kalan çift | Birlikte uyum | Yargı adayı | Ad adayı |",
            "|---|---|---|---|---:|---:|---|---|---|"])
        for r in result["rows"]:
            q=r["question"]
            if q["split"]!=split:
                continue
            s=r["modes"]["joint"]
            label="ertele" if s["role"]=="defer" else s["role"]
            ok=("evet" if s["pair_match"] else "hayır") if q["usage"]=="zaman" else "—"
            cue=r["cues"]
            lines.append(f"| {r['id']} | {q['pair']} | {q['usage']} | {label} | {len(r['paths'])} | "
                         f"{len(s['accepted'])} | {ok} | {cue.get('predicate',{}).get('raw','—')} | "
                         f"{cue.get('nominal',{}).get('raw','—')} |")
    lines.extend(["","## Ayrı kontroller","",
       f"Altı gelir adı için {ctl['available']} aday erişilebilirdi. {ctl['kept']} ad yolu korundu. "
       f"{ctl['linked']} konumda zaman bağı önerildi. Puanlanan 44 çift dışındaki ek biçim sayısı {result['totals']['extra']}.",
       f"{len(result['checks'])} yapısal sınama geçti. Eğitim, kalibrasyon, etiket değişikliği ve kapalı TEST yok.","",
       "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırma](karsilastirma.json) · "
       "[Gelir kontrolleri](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
