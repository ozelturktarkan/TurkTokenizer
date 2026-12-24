import json


def render(result):
    rows = result["focus"]
    guard = result["guards"]
    groups = {g: [r for r in rows if r["group"] == g] for g in ("positive", "negative", "reference")}
    hits = sum(r["passed"] for r in groups["positive"])
    negatives = sum(r["passed"] for r in groups["negative"])
    controls = sum(r["passed"] for r in groups["reference"])
    verdict = "geçti" if result["full_success"] else "karşılanmadı"
    lines = ["# P218 · Kişi bağıyla hazır özel ad ID’sini açma", "",
             f"Pilot ölçütü **{verdict}**. Doğru fiziksel öneri **{hits}/2**, "
             f"rakip okuma hazırken doğru çekimserlik **{negatives}/2**. "
             f"Hakan referans kontrolü **{controls}/2**.", "",
             "| TRAIN konumu | Yazım | Kaynak yolu | Kişi bağı | Filtre kapalı | Unvan maskeli | P218 önerisi |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        link = r["link"]
        evidence = f"{link['title']} · {link['peer']} · {link['position']}" if link else "yok"
        root, pos, _, final = json.loads(r["reference"])
        lines.append(f"| {r['source']} {r['sentence']} | {r['raw']} | {root} · {pos} → {final} | "
                     f"{evidence} | {r['closed_ids'] or '—'} | {r['without_title_ids'] or '—'} | "
                     f"{r['proposed_ids'] or '—'} |")
    lines.extend(["", "Hakan satırlarında kaynak etiketleri korunur. Kişi bağı bu iki satırda yalnız gözlenir.", "",
                  f"Önceki panelde {guard['unchanged']}/{guard['rows']} karar ve "
                  f"{guard['common_unchanged']}/{guard['common']} cins isim konumu korundu. "
                  f"Panelde iki etkin yalın yazımla örtüşen konum sayısı {guard['in_scope']}.", "",
                  "Bu sayılar önceden incelenmiş TRAIN cümlelerinde aday açılmasını ölçer. "
                  "P185 üretim kabulü ve bağımsız belge başarısı ayrı ölçümlerdir.", ""])
    return "\n".join(lines)
