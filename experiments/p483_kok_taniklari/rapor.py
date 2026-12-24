"""Tanık bağlantısını, belgeyi ve fiziksel yolu ayrı say."""
import json


def counts(proof,mode):
    return " / ".join(str(len(proof[mode][t])) for t in ("NOUN","ADJ"))


def report(result):
    totals = result["totals"]
    all_rows = totals["all_rows"]
    after = totals["main"]["full"]
    study = totals["study"]
    evidence = result["comparison"]["evidence"]
    entries = {r["position"]:r for r in evidence if r["proof"]}
    refs = [x for r in entries.values() for x in r["proof"]["records"] if x["previous"]]
    saved = sum(r["valid"] for r in refs)
    lines = ["# P483 · Kök türü tanıkları","",
             f"**10 çoklu sorudan {after['one']} tanesi tek yola indi.** "
             f"{after['multi']} çoklu soru kaldı. 347 eski tek yoldan {totals['controls']['full']['one']} tanesi korundu.","",
             "| 389 soru | Tek yol | Çoklu | Ajan tercihi | Kaynak yolu |",
             "|---|---:|---:|---:|---:|"]
    for mode,label in (("old","P482"),("shape","Doğrudan ad çekimi"),("full","Sıfat ve ad başı dahil")):
        v = all_rows[mode]
        lines.append(f"| {label} | {v['one']} | {v['multi']} | {v['preferred']} | {v['source']} |")
    lines.extend(["","## Beş kök sorusu","",
                  f"Önceki 121 tanık bağlantısının {saved} tanesi yeni koşulları karşıladı. "
                  f"{len(refs)-saved} bağlantı elendi. Bir cümle birden çok hedefte kullanılabilir. "
                  "Hücrelerdeki sayılar ad / sıfat sırasındadır.","",
                  "| Konum | Yazım | P482 | Önceki tanıklardan kalan | Yeniden tarama | Kalan kök ve tür |",
                  "|---|---|---:|---:|---:|---|"])
    for position,v in entries.items():
        p = v["proof"]
        values = " | ".join(counts(p,m) for m in ("previous","filtered","expanded"))
        roots = ", ".join("/".join(json.loads(k)[:2]) for k in v["full"])
        lines.append(f"| {position} | {v['raw']} | {values} | {roots} |")
    lines.append("")
    for k,v in entries.items():
        lines.append(f"- {k} “{v['raw']}” · {v['note']}" + (" · Öneri seçimden ayrıdır." if v["hint"] else ""))
    for key,label in (("preferred_loss","Ajan tercih desteği"),("source_loss","Kaynak yolu"),("one_loss","Tek yol")):
        lost = all_rows["full"][key]
        lines.append(f"- {label} kaybı · {len(lost)}" + (" · "+", ".join(lost) if lost else ""))
    roots = study["lemmas"]
    loss = [z["position"] for z in roots if z["old"] and not z["full"]]
    physical = totals["main"]["full"]["source"]
    lines.extend(["",f"On soruda {sum(z['full'] for z in roots)} kaynak kökü ve türü, {physical} tam kaynak yolu destekleniyor. "
                  f"Kök ve tür kaybı · {len(loss)}" + (" · "+", ".join(loss) if loss else ""),
                  "Kalan yollardan birinin eşleşmesi desteğe yeter. Tek yol kalması doğruluk garantisi vermez. "
                  "Özellikle COP_WHILE ve CONV_KEN ayrı anahtarlardır.","",
                  "## Karşılaştırma","",
                  "İki “kapatmadan”, “bulunmadan”, “alma” ve “sağlayacaktır” karşılaştırma grubundadır. "
                  f"Önceki {study['warnings']} görev uyarısı ve {study['command']} emir önerisi korundu. "
                  f"Emir seçilseydi {len(study['conflicts'])} kaynak desteği kaybolacaktı.","",
                  f"24 çiftte {totals['divergent']} ayrışma, hedefler dışında {totals['extra_changed']} daralma görüldü. "
                  f"{len(result['checks'])} yapay sınama geçti. 383 bağ uyumu ve altı açık ilişki önceki kayıttan gelir. "
                  "TRAIN örnekleri daha önce incelendi. Eğitim, kalibrasyon, kapalı TEST, etiket veya üretim değişikliği yok.","",
                  "[10 soru](coklu.tsv) · [Tanıklar](taniklar.tsv) · [Kanıt](kanit.tsv) · [Rakipler](rakipler.tsv) · "
                  "[389 soru](inceleme.tsv) · [347 kontrol](kontroller.tsv) · [Altı açık](acik.tsv) · "
                  "[Diğer izler](yan_etkiler.tsv) · [Sonuç](result.json) · [Karşılaştırma](karsilastirma.json) · "
                  "[Sınamalar](kontroller.json) · [Girdiler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
