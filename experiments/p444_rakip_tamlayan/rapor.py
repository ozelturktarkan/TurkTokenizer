"""P444 sonuç tablosu."""
import json
from .bag import MODES, LABELS


def report(result):
    rows=result["rows"]
    by={r["id"]:r for r in rows}
    stats=result["totals"]["modes"]
    last=stats["context"]
    lines=["# P444 · Rakip tamlayan ve kişi uyumu","",
           f"Son koşulda {last['ready']}/33 soru değerlendirilebildi. Baş beklenen {last['positive']} sorunun "
           f"{last['exclusive']} tanesinde yalnız beklenen konum ve en az bir beklenen yol bulundu. "
           f"Baş beklenmeyen {last['negative']} sorunun {last['false_head']} tanesinde baş önerildi. "
           f"Sekiz eski ad çiftinin {last['rivals']} tanesi etkin kaldı.","",
           "## Beş karşılaştırma","",
           "| Koşul | Beklenen konum | Beklenen yol | Yalnız beklenen konum ve yol¹ | Fazladan baş olan soru | "
           "Baş beklenmezken öneri | P443 aynı / 17 | Etkin eski çift / 8 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m,label in zip(MODES,LABELS):
        s=stats[m]
        lines.append(f"| {label} | {s['target']} | {s['path']} | {s['exclusive']} | {s['extra']} | "
                     f"{s['false_head']} | {s['same']} | {s['rivals']} |")
    lines.extend(["","¹ Tek konumda birden fazla yol bulunabilir. İlk 17 metinde P443’ün önerdiği yollardan "
                  "en az birinin kalması ve bütün kümenin değişmeden kalması ayrı sayılır. "
                  f"Tam veri bulunmayan soru sayısı {last['unavailable']}, beklenen baş yolunun adaylarda bulunmadığı "
                  f"soru sayısı {last['missing']}.","",
                  "## Yeni metinler ve karşılaştırma örnekleri","",
                  "Sayılar cümlede sıfırdan başlayan konumlardır. Aynı sözcük tekrarlandığında konumu izleyin.","",
                  "| Kod | Cümle | Tamlayan | Beklenti | Kişi | Rakip | Öbek | Birlikte | Son |",
                  "|---|---|---|---|---|---|---|---|---|"])
    for r in rows:
        if r["group"]=="prior" and r["id"] not in ("K2","G33"):
            continue
        def mark(j):
            return f"{r['words'][j]} ({j})" if j is not None else "yok"
        for item in r["results"]:
            q=item["query"]
            values=[]
            for m in MODES:
                s=item["modes"][m]
                value=", ".join(str(k) for k in s["heads"]) or "—"
                if not item["ready"]:
                    value="eksik"
                elif item["available"] is False:
                    value+=" (yol eksik)"
                elif s["hit"] and not s["paths"]:
                    value+=" (farklı yol)"
                values.append(value)
            lines.append(f"| {r['id']} | {r['text']} | {mark(q['owner'])} | {mark(q['head'])} | "
                         +" | ".join(values)+" |")
    lines.extend(["","## Aynı yol ve rakip çiftler",""])
    chain=by["D6"]["chains"]
    for m,label in zip(MODES,LABELS):
        s=chain[m]
        lines.append(f"- {label} · D6’da aynı ara anahtarı kullanan {s['consistent']} birleşim, "
                     f"iki ayrı okumayı birleştirecek {s['mixed']} uyumsuz birleşim.")
    lines.extend(["","| Kod | İlk adın yolu | Eski baş | Etkin kaldığı koşullar |","|---|---|---|---|"])
    for r in rows:
        for a in r["rivals"]:
            _,j,l,h=a["pair"]
            root,_,seq,_=json.loads(l)
            text=" + ".join([root]+[x for x,y in seq])
            active=", ".join(label for m,label in zip(MODES,LABELS) if m in a["active"]) or "—"
            lines.append(f"| {r['id']} | {text} | {r['words'][j]} | {active} |")
    lines.extend(["","Bir ad rakibinin bekletilmesi doğru baş bulunduğu anlamına gelmez. "
                  "G39 ile D7 ilgeç ve iyelikli ad karşılaştırmasıdır. Tasarım beklentileri ajan taslağıdır. "
                  "Sözdizimsel ilişkinin bağımsız doğruluk ölçümü yapılmadı.","",
                  f"{len(result['checks'])} yapısal sınama geçti. P21, eski kararlar ve kaynak etiketleri değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
                  "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırma](karsilastirma.json) · "
                  "[Veri](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
