def score(value):
    return "—" if value is None else f"{value:.5f}".replace(".", ",")


def render(result):
    targets = result["targets"]
    places = result["places"]
    threshold = score(result["threshold"])
    lines = [
        "# P222 · Dış TRAIN tanığı ve hedefte kişi bağı", "",
        f"12 dış tanığın {result['usable_witnesses']} tanesinde kaynak cümlesindeki yalın yol ve fiziksel ID doğrulandı.",
        f"14 kişi geçişinin {result['eligible']} tanesi puanlanabildi. {threshold} eşiğini **{result['crossed']}/14** geçti. "
        f"P185’in sonraki kapılarından sonra **{result['accepted']}/14** doğru kök ID’si kabul edildi. "
        f"Bunların {result['gained']} tanesi, aynı belge ayrımındaki dış tanıksız kola göre yeni kabul.", "",
        f"Yer ve kurumlarda **{result['places_bpe']}/{len(places)}** aynı BPE ID’lerinde kaldı. "
        f"12 tanık soyadı bu kontrollerin {result['matching_places']} tanesinde geçiyor. "
        f"Kişi bağı aranmayan karşılaştırmada {result['unguarded_places']} yer veya kurum kabul edildi. "
        f"Tüm kontrol gruplarında {result['protected']}/{result['controls']} karar ve ID korundu.", "",
        "| TRAIN cümlesi | Soyadı | P185 | Hedef belge hariç, dış tanık yok | Dış tanıkla | Kişi bağıyla nihai karar |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in targets:
        stages = r["stages"]
        final = r["arms"]["person"]
        decision = f"Kabul {final['ids']}" if final["accepted"] else f"BPE ({final['reason']})"
        lines.append(f"| {r['sentence']} | {r['raw']} | {score(r['arms']['baseline']['score'])} | "
                     f"{score(stages.get('without_external', {}).get('score'))} | "
                     f"{score(stages.get('external', {}).get('score'))} | {decision} |")
    lines.extend(["", "## Yer ve kurum kontrolleri", "",
                  "| Cümle | Sözcük | Kişi bağı | Dış tanıkla, kişi koşulsuz | Kişi koşullu |",
                  "|---|---|---|---|---|"])
    for r in places:
        lines.append(f"| {r['sentence']} | {r['raw']} | {r['cue']} | {r['arms']['external']['reason']} | "
                     f"{r['arms']['person']['reason']} |")
    lines.extend(["", "Bu sonuç önceden incelenmiş TRAIN panelinin tanısal ölçümüdür. "
                  "Sıklıklar P185’ten başlar. Yeni kanıt her soyadında tek bir dış belgeden gelir. "
                  "İki güvenilirlik tablosunda hedef belgenin ve panelde o belgeyle eşleşen cümlelerin oyları çıkarılır. "
                  "Dış tanıksız ve tanıklı sütunlar aynı belge ayrımındaki ilk A2 puanını gösterir. "
                  "Nihai karar P185’in bütün kabul zincirinden geçer.",
                  "", "Belge kimlikleri ve kaynak cümleler `witnesses.json`, bütün kararlar ve iki tablonun katkıları "
                  "`decisions.jsonl` dosyasındadır.", ""])
    return "\n".join(lines)
