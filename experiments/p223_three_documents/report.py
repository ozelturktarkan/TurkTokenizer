def number(x):
    return "—" if x is None else f"{x:.5f}".replace(".", ",")


def render(result):
    lines = ["# P223 · Üç belge tanığıyla soyadı kabulü", "",
             f"A2 eşiği **{number(result['threshold'])}**. Kullanılabilir dış belge tanığı **{result['usable_witnesses']}/27**. "
             f"Pilot ölçütü **{'geçti' if result['passed'] else 'karşılanmadı'}**.", "",
             "| Dış belge | İlk A2 eşiğini geçen | Kişi bağıyla doğru kök ID’si | Tabanlıoğlu Mimarlık, kişi koşulsuz | "
             "Tabanlıoğlu Mimarlık, kişi koşullu | Aynı BPE ID’lerinde kalan yer/kurum |",
             "|---:|---:|---:|---|---|---:|"]
    for arm in result["arms"]:
        lines.append(f"| {arm['documents']} | {arm['crossed']}/9 | {arm['correct']}/9 | "
                     f"{arm['organization_unguarded']} | {'Aynı BPE' if arm['organization_bpe'] else 'Değişti'} | "
                     f"{arm['places_bpe']}/33 |")
    lines += ["", "| Hedef | TRAIN cümlesi | 1 belge | 2 belge | 3 belge | Beklenen kök ID’si | Son çıktı |",
              "|---|---|---:|---:|---:|---:|---|"]
    for r in result["rows"]:
        if r["cohort"] != "person":
            continue
        scores = " | ".join(number(a["first_score"]) for a in r["arms"])
        final = r["arms"][-1]["final"]
        lines.append(f"| {r['raw']} | {r['sentence']} | {scores} | {r['expected_id']} | {final['route']} {final['ids']} |")
    org, = [r for r in result["rows"] if r["cohort"] == "organization"]
    arm = org["arms"][-1]
    lines += ["", f"**Tabanlıoğlu Mimarlık** için yerel bağlam gerekçesi «{org['cue']}». "
              f"Üç belgeli ilk A2 puanı {number(arm['first_score'])}. Kişi koşulu olmadan "
              f"{arm['unguarded']['route']} {arm['unguarded']['ids']}, koşulla {arm['final']['route']} {arm['final']['ids']}. "
              f"P185’in çıktısı {org['baseline']['route']} {org['baseline']['ids']}.",
              "", f"Diğer 33 yer/kurum kontrolünün {result['matching_places']} tanesinde bu dokuz soyadından biri geçiyor. "
              "Bunların tek tek kararları decisions.jsonl dosyasında. Tanıkların kaynak cümleleri, belge kimlikleri ve "
              "fiziksel yolları witnesses.json dosyasında.",
              "", "Bu, önceden incelenmiş TRAIN kayıtlarında yeniden üretim ölçümüdür. Vikipedi’de belge ayrımı arşiv "
              "kimliğine dayanır. Bazı arşiv başlıkları cümlenin konusuyla uyuşmaz.", ""]
    return "\n".join(lines)
