def render(result):
    focus = result["focus"]
    kept = result["replay"]
    guards = result["guards"]
    hits = sum(r["passed"] for r in focus if r["group"] == "person")
    organization, = [r for r in focus if r["group"] == "organization"]
    verdict = "geçti" if result["full_success"] else "karşılanmadı"
    lines = ["# P219 · Unvanın bağlı olduğu kişi", "",
             f"Pilot ölçütü **{verdict}**. İki kişi hedefinde eşleşen tam yol ve karşılaştırma kontrolleri **{hits}/2**. "
             f"Doğan Holding’de yerel bağ kontrolü **{int(organization['passed'])}/1**.", "",
             "| TRAIN cümlesi | Hedef | Hedefe bağlanan unvan ve ad | P218 önerisi | P219 önerisi | Unvan maskeli | Eski filtre | Özgün fiziksel yol |",
             "|---|---|---|---|---|---|---|---|"]
    for row in focus:
        arm = row["observation"]
        link = arm["link"]
        evidence = f"{link['title']} · {link['peer']}" if link else "çekimser"
        lines.append(f"| {row['sentence']} | {row['text'][row['start']:row['end']]} | {evidence} | "
                     f"{arm['old_ids'] or '—'} | {arm['proposed_ids'] or '—'} | {arm['masked_ids'] or '—'} | "
                     f"{arm['closed_ids'] or '—'} | {arm['original_ids'] or '—'} |")
    elsewhere = organization["observation"]["other_pairs"]
    pairs = ", ".join(f"{p['title']} → {p['first']} {p['surname']}" for p in elsewhere)
    lines.extend(["", f"Doğan Holding cümlesinde başka kişiye bağlanan unvan kaydı **{pairs or 'yok'}**. "
                  "Kurumu adlandıran Doğan kaynakta PROPN etiketlidir. Bu kontrolde kişi ID’si önerisi çekimser kalmalıdır.",
                  "", "| P218 kontrolü | Korunan karar ve fiziksel ID |", "|---|---|"])
    for group, label in (("positive","İki kişi adı"), ("negative","Sıfat ve fiilimsi"), ("reference","Hakan referansları")):
        selected = [r for r in kept if r["role"] == group]
        lines.append(f"| {label} | {sum(r['preserved'] for r in selected)}/{len(selected)} |")
    lines.extend(["", f"Önceki panelde {guards['rows']} konumun {guards['scope_hits']} tanesi iki etkin yalın yazımla örtüşüyor. "
                  f"P218 makbuzundaki {guards['common']} cins isim konumu da bu panelde.", "",
                  "Sonuç önceden incelenmiş TRAIN cümlelerinde kişi bağına dayalı fiziksel aday önerisini ölçer. "
                  "P185 A2 kabulü ve bağımsız belge başarısı ayrı ölçümlerdir.", ""])
    return "\n".join(lines)
