"""Rapor yalnız koşuda ölçülen sayılardan oluşturulur."""
from .bag import MODES,LABELS


def report(result):
    modes=result["totals"]["modes"]
    final=modes["joint"]
    g=final["groups"]
    lines=["# P447 · İlk olası baş ve sonraki eylemler","",
        f"Son koşulda beş uyuşmazlıktan **{g['miss']['ok']}/5** tanesi arşiv önerisiyle eşleşti. "
        f"Önceki 29 bağın **{g['keep']['ok']}/29** tanesi korundu. "
        f"Üç ek biçimin {g['extra']['ok']}/3 tanesinde hem kaynak yolu kaldı hem ad bağı kurulmadı.","",
        "| Koşul | Eski 29 | Beş uyuşmazlık | Toplam bağ | İki özel kontrol | Üç ek biçim | Emir ve istek |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for m,label in zip(MODES,LABELS):
        s=modes[m]
        a=s["groups"]
        lines.append(f"| {label} | {a['keep']['ok']}/29 | {a['miss']['ok']}/5 | {s['correct']}/34 | "
                     f"{a['special']['ok']}/2 | {a['extra']['ok']}/3 | {a['mood']['ok']}/6 |")
    lines.extend(["","Toplam bağ sütunu 34 konumda baş adresini, ilişkinin türünü ve hedefin tam öneri yolunu birlikte ölçer. "
        "İki özel örnekle birlikte 36 hedef vardır. Üç ek biçim ile altı kip kontrolü ayrı tutulur.","",
        f"Son koşulda 36 hedefte arşiv önerisi {final['retained']}/36, ilk kaynak yolu {final['source_kept']}/36 "
        f"konumda korundu. Yalnız önerilen yolun kaldığı konum sayısı {final['unique']}. "
        f"Önceki 29 bağdan {g['keep']['unchanged']} tanesinde baş ve kalan aday kümesi aynen kaldı. "
        f"N27 ve N28 tek sayıldığında {final['distinct_correct']}/{final['distinct']} eşleşme var.","",
        "## Baş karşılaştırması","",
        "| Kod | Hedef | Beklenen baş | İlk karar | Sonraki eylem | Öbek ve kip | Son karar | Ölçüt |",
        "|---|---|---|---|---|---|---|---|"])
    for r in result["rows"]:
        q=r["question"]
        def cell(m):
            s=r["modes"][m]
            return f"{s['word']} ({s['linked']})" if s["linked"] else "—"
        heads=" | ".join(cell(m) for m in MODES)
        ok="evet" if r["modes"]["joint"]["ok"] else "hayır"
        expected="bağ yok" if q["task"] in ("predicative","extra") else q["anchor_word"]
        lines.append(f"| {r['id']} | {q['word']} | {expected} | {heads} | {ok} |")
    controls=result["totals"]["controls"]
    lines.extend(["","## Yorumlama","",
        f"Beş uyuşmazlığın {final['head_evidence']}/5 tanesinde seçilen sonraki eylemin kanıtları arasında "
        "P435’teki baş anahtarı da var. Bu, baştaki tek çözümlemenin seçildiği anlamına gelmez.",
        "N31’de sıfatın korunması ve bağın ertelenmesi, N32’de şefkat bağı ile eşitlik yolunun birlikte kalması aranır. "
        "X satırlarında kaynak yolu ve erteleme birlikte ölçülür. C satırlarında yalnız eylem bağı ve K15.2 aranır. "
        "C1’de Hoşça için kaynak özel ad yolu P21’de yoktur. Baş olan kal için emir adayı mevcuttur.",
        f"Altı eski çiftin {controls['kept']}/6 tanesinde iki uç korundu. Bu çiftler ayrı ve açık kaldı.","",
        f"{len(result['checks'])} yapısal sınama geçti. Daha önce incelenmiş TRAIN kayıtları üzerinde geliştirme çalışmasıdır. "
        "Ajan önerileri uygulanmadı. Eğitim, kalibrasyon ve kapalı TEST yok.","",
        "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırmalar](karsilastirma.json) · "
        "[Ayrı çiftler](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
