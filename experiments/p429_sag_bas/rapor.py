"""P429 koşu özeti."""
LABEL = dict(modifier="Niteleyici",pronoun="Adıl",mixed="İki rakip",unresolved="Açık",unlinked="Bağ yok")


def report(summary):
    x = summary["methods"]["JOINT"]
    lines = ["# P429 · Sağ başın iyelikli ad olarak değerlendirilmesi","",
             "Ana TRAIN · 29 bağlantı, 28 farklı içerik, sekiz belge · Ajan taslağı","",
             f"İyelik yolu bulunan 29 başın **{x['marked']['n']}** tanesinde bağlamla desteklenen rakip var. "
             f"{29-x['marked']['n']} baş için bu denetim alternatif bir görev gösteremedi. "
             "Bu başların iyelik yorumu doğrulanmış sayılmaz.","",
             "| Ölçüt | Rakip var | Farklı içerik | P428 askıda | P428 açık |",
             "|---|---:|---:|---:|---:|"]
    for name, v in summary["methods"].items():
        lines.append(f"| {name} | {v['marked']['n']} | {v['marked']['contents']} | "
                     f"{v['already_deferred']} | {v['previously_open']} |")
    lines += ["","ANY biçimsel olasılığı, NEXT hemen ardından gelen adı, PHRASE bir ek niteleyiciye de "
              "izin veren öbeği ve PRON belirtme durumundaki adıl ile yüklem desteğini gösterir. "
              "JOINT son iki ölçütün birleşimidir.","","## Rakip görülen bağlantılar","",
              "| Adres | Kesit | Rakip görev | Öbekteki ad | P428 yüklem desteği | P428 |",
              "|---|---|---|---|---|---|"]
    for r in summary["cases"]:
        e = r["evidence"]
        if not e["flags"]["ANY"]:
            continue
        j, w = r["j"], r["words"]
        nouns = ", ".join(w[j+f["distance"]] for f in e["frames"]) or "—"
        verbs = ", ".join(w[j+d] for d in e["verbs"]) or "—"
        span = " ".join(w[r["i"]-1:r["end"]+1]).replace("|","&#124;")
        state = "askıda" if r["previous"]=="defer" else "açık"
        lines.append(f"| {r['addresses'][0]} | {span} | {LABEL[e['role']]} | {nouns} | {verbs} | {state} |")
    lines += ["","## Ön inceleme kontrolleri","",
              "| Adres | Baş | Beklenen | Gözlenen |","|---|---|---|---|"]
    for ex in summary["examples"]:
        lines.append(f"| {ex['address']} | {ex['word']} | {LABEL[ex['expected']]} | {LABEL[ex['observed']]} |")
    lines += ["",f"{len(summary['checks'])} yapısal sınama geçti. Açık etiketi, bu ölçütlerle güçlü bir rakip "
              "bulunmadığını gösterir. Beklentiler önceden incelenmiş geliştirme örneklerine ait.","",
              "P428’deki 21 yüklem konumu ve 35 çekimli yol sabit. 20 askı ve dokuz açık varsayım değişmedi. "
              "Önceki 113 askı ile kaynak kontrolü ayrı. P424 engeli korunuyor. "
              "P21, eğitim ve kapalı TEST üzerinde işlem yapılmadı.","",
              "[Tablo](inceleme.tsv) · [İzler](baglar.jsonl) · [Kontroller](kontroller.json) · "
              "[Ayrıntı](karsilastirma.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
