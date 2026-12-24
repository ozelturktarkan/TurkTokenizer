from experiments.p201_ufak_hybrid.inputs import SEEDS
from experiments.p203_root_ids.report import number


def render(result):
    lines = ["# P204 · Kökleri ikili kapatınca ne değişiyor?", "",
             "Birim, hedef devamın tamamı için bittir. Her kapatma farkı bütün kökler açıkken ölçülen "
             "kayba göredir. Pozitif fark tahminin kötüleştiğini, negatif fark iyileştiğini gösterir."]
    for case in sorted(result["cases"].values(),key=lambda c:c["meta"]["focus_seed"]):
        meta, seeds = case["meta"],case["seeds"]
        labels = {r["id"]:r["surface"] for r in meta["roots"]}
        a,b = case["focus_ids"]
        focus_seed = meta["focus_seed"]
        focus = seeds[str(focus_seed)]["pairs"][0]
        lines += ["", f"## {labels[a]} + {labels[b]} → {meta['target'].strip()}", "",
                  f"Görünen başlangıç `{meta['prefix']}` → hedef `{meta['target']}`.",
                  "", f"**{focus_seed} tohumunda** tekil kapatmaların toplamı {number(focus['expected_bits'])} bit, "
                  f"iki kökü birlikte kapatınca ölçülen değişim {number(focus['delta_bits'])} bit. "
                  f"Aradaki fark {number(focus['interaction_bits'])} bit. "
                  f"Kalan üçüncü kökü de kapatınca kayıp ayrıca {number(focus['third_given_pair_bits'])} bit değişti.",
                  "", f"| Tohum | Yalnız {labels[a]} ({a}) | Yalnız {labels[b]} ({b}) | Tekillerin toplamı | "
                  "Ölçülen çift | Çift eksi toplam | Üçüncü kökü de kapatınca |",
                  "|---:|---:|---:|---:|---:|---:|---:|"]
        for s in SEEDS:
            p = seeds[str(s)]["pairs"][0]
            values = [*p["single_bits"],p["expected_bits"],p["delta_bits"],p["interaction_bits"],p["third_given_pair_bits"]]
            lines.append(f"| {s} | " + " | ".join(map(number,values)) + " |")
        lines += ["", "P203’te üç kökü birlikte kapatmanın etkisi ile üç tekil etkinin toplamı arasında "
                  "görülen fark aşağıda ayrıştırılmıştır. İlk üç satırda her çiftin ölçülen etkisinden "
                  "o iki kökün tekil etkileri çıkarılır.", "",
                  "| Etkileşim (bit) | 201 | 202 | 203 |","|---|---:|---:|---:|"]
        for i,pair in enumerate(seeds[str(focus_seed)]["pairs"]):
            pair_label = " + ".join(labels[k] for k in pair["ids"])
            values = [seeds[str(s)]["pairs"][i]["interaction_bits"] for s in SEEDS]
            lines.append(f"| {pair_label} | " + " | ".join(map(number,values)) + " |")
        for k,label in (("three_way_bits","Üç çift hesaba katılınca kalan üçlü etkileşim"),
                        ("p203_residual_bits","P203’teki toplam sapma")):
            lines.append(f"| {label} | " + " | ".join(number(seeds[str(s)][k]) for s in SEEDS) + " |")
    worst = max(x for c in result["cases"].values() for rec in c["seeds"].values()
                for x in rec["replay_error_bpb"].values())
    lines += ["", f"P203’ün açık ve tüm kökler kapalı ölçümlerinden en büyük sapma {worst:.8f} bit/bayt. "
              "Bu karşılaştırma, P203’ten seçilen iki haber devamındaki kök ID’lerinin etkisini gösterir."]
    return "\n".join(lines) + "\n"
