"""Niteleyici başı ile sözcüğün yolunu ayrı göster."""
from .nitele import MODES, LABELS

ROLE={"ADJ":"sıfat","VERB":"çekimli fiil","ADV":"zarf"}
GUARDS={"title":"başlık sınırı","question":"soru","end":"son","neighbor_missing":"komşu adayı eksik",
        "participle_alternative":"tarz olasılığı açık","manner_or_modifier":"ad ve eylem yarışıyor"}


def report(result):
    groups=result["totals"]["groups"]
    c=result["totals"]["controls"]
    a=groups["train"]["joint"]
    lines=["# P445 · Niteleyici ile adın ortak bağı","",
           f"Son koşulda yedi doğal niteleme örneğinin **{a['correct']}/7** tanesinde önerilen baş ve yol birlikte bulundu. "
           f"Üç karşı örnekte {a['false_link']} ad bağı önerildi. "
           f"Altı eski rakipten {c['kept']} çift ayrı denetimde kaldı.","",
           "Doğal baş beklentileri önceki ajan incelemelerinden geliyor. Kaynakla karşılaştırma ayrıca gösterilir. "
           "Kalan tek aday bile otomatik olarak kabul edilmedi."]
    for group,title in (("train","On TRAIN cümlesi"),("design","Altı tasarım")):
        final=groups[group]["joint"]
        lines.extend(["","## "+title,"",
            "| Koşul | K15.3 | K16.2 | Baş ve yol | Yanlış baş | Karşı örneğe bağ | Önerilen yol kaybı |",
            "|---|---:|---:|---:|---:|---:|---:|"])
        for m,label in zip(MODES,LABELS):
            s=groups[group][m]
            lines.append(f"| {label} | {s['branches']['K15.3']} | {s['branches']['K16.2']} | "
                         f"{s['correct']}/{s['positive']} | {s['extra']-s['false_link']} | "
                         f"{s['false_link']}/{s['negative']} | {s['lost']} |")
        lines.extend(["",f"Son koşulda {final['target_missing']} hedef veya baş için gerekli aday eksikti. "
                      f"{final['limited_negative']} karşı örnekte sağ komşu için aday yoktu. "
                      f"Yalnız önerilen yolun kaldığı konum sayısı {final['unique']}."])
        if group=="train":
            lines.extend(["",f"Son koşuldaki deneme süzgecinde eski kaynak yollarının {final['source_kept']}/"
                          f"{final['source_count']} tanesi korunuyor. Kaynak ve öneri uyuşmazlığı kesin hata sayılmadı."])
        lines.extend(["","| Kod | Hedef | Beklenen okuma | Beklenen baş | Önerilen baş | Kalan yol | Kaynak kaldı | Not |",
                      "|---|---|---|---|---|---:|---|---|"])
        for r in result["rows"]:
            q=r["question"]
            if q["group"]!=group:
                continue
            def label(i):
                return r["words"][i]+f" ({i})" if i is not None else "—"
            s=r["modes"]["joint"]
            src={None:"—",True:"evet",False:"hayır"}[s["source_kept"]]
            note=", ".join(GUARDS[g] for g in r["location"]["guards"]) if r["detected"] else "işaret yok"
            lines.append(f"| {r['id']} | {label(q['pos'])} | {ROLE[q['role']]} | {label(q['head'])} | "
                         f"{label(s['linked'])} | {len(s['kept'])} | {src} | {note} |")
    lines.extend(["","## Yorumlama","",
                  "Dal sütunları P416 dalının etkinleşme sayısıdır. Baş ve yol sütunu doğru konumda beklenen "
                  "kanonik anahtarın da kaldığı örnekleri sayar. Baş bulunmaması zarf veya yüklem seçildiğini kanıtlamaz.",
                  "Son iki koşul aynı baş aramasını kullanır. Birincisi P417’nin bütün adaylar şartını korur. "
                  "İkincisinde gelecek sıfat-fiili için aynı anahtarda PART_FUT ve ADJ aranır.",
                  "G07, T08 ve T33 ana paydalardan ayrıdır. Altı çift için iki ucun hâlâ kullanılabildiği denetlendi. "
                  "Bu çiftler çözülmüş sayılmadı.","",
                  f"{len(result['checks'])} yapısal sınama geçti. Eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yok.","",
                  "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırmalar](karsilastirma.json) · "
                  "[Ayrı kontrol](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
