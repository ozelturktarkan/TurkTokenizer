from statistics import mean

from experiments.p198_input_lm.report import compare

ARMS = ("P185", "P197", "BPE")
PAIRS = (("P197","P185"), ("P197","BPE"), ("P185","BPE"))


def summarize(results, seeds, expected):
    scores = {}
    for seed in seeds:
        scores[seed] = {}
        for arm in ARMS:
            r = results[seed,arm]
            if (r["seed"], r["arm"]) != (seed, arm):
                raise ValueError("Tohum/kol kaydı yanlış")
            scores[seed][arm] = dict(bpb=r["final"]["bpb"], first_byte=r["final"]["first_byte_bits"],
                                     seconds=r["train_seconds"], peak_mib=r["peak_allocated_mib"])
    comparisons = []
    for left, right in PAIRS:
        # P198's frozen two-arm calculator indexes its positional inputs under
        # these two fixed keys. Use only its numeric outputs with the real labels.
        operands = {}
        for seed in seeds:
            operands[seed,"P185"] = results[seed,left]
            operands[seed,"BPE"] = results[seed,right]
        comp = compare(operands, seeds, expected)
        deltas = [p["delta"] for p in comp["pairs"]]
        lo, hi = comp["document_ci95"]
        winner = None
        if hi < 0 and max(deltas) < 0:
            winner = left
        elif lo > 0 and min(deltas) > 0:
            winner = right
        comparisons.append(dict(left=left, right=right, delta=comp["delta"], ci=[lo,hi],
                                by_seed=dict(zip(seeds, deltas, strict=True)), winner=winner))
    return dict(scores=scores, comparisons=comparisons)


def render(r):
    primary = r["comparisons"][0]
    summary = (f"Birincil karşılaştırmada {primary['winner']} üç tohumda da daha düşük kayıp verdi "
               "ve belge aralığı sıfırı dışladı." if primary["winner"] else
               "Birincil karşılaştırmada P197 ile P185 arasında güvenilir bir üstünlük saptanamadı.")
    lines = ["# P199 · P185, P197 ve düz BPE", "", summary, "",
             "| Tohum | P185 bit/bayt | P197 bit/bayt | BPE bit/bayt | P185 ilk bayt (bit) | P197 ilk bayt (bit) | BPE ilk bayt (bit) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for seed, s in r["scores"].items():
        values = [s[a][k] for k in ("bpb","first_byte") for a in ARMS]
        lines.append(f"| {seed} | " + " | ".join(f"{x:.4f}" for x in values) + " |")
    avg = [mean(s[a][k] for s in r["scores"].values()) for k in ("bpb","first_byte") for a in ARMS]
    lines.extend(["| Ortalama | " + " | ".join(f"{v:.4f}" for v in avg) + " |", "",
                  "| Karşılaştırma | Fark (bit/bayt) | %95 belge aralığı | Üç tohum ve aralık ölçütü |",
                  "|---|---:|---|---|"])
    for c in r["comparisons"]:
        lo, hi = c["ci"]
        lines.append(f"| {c['left']} − {c['right']} | {c['delta']:+.4f} | [{lo:+.4f}, {hi:+.4f}] | "
                     f"{c['winner'] or 'Ayırt edilemedi'} |")
    lines.extend(["", "Düşük kayıp daha iyidir. Negatif fark soldaki kolu destekler. "
                  "Belge aralıkları üç sabit tohumun ortalamasıyla, her ikili karşılaştırma için ayrı hesaplandı. "
                  "BPE karşılaştırmaları ikincildir.", "",
                  "| Bölüm | Örnek | P197 ve P185 girdisi farklı | P185 ID | P197 ID | BPE ID |",
                  "|---|---:|---:|---:|---:|---:|"])
    for split, c in r["stats"].items():
        lines.append(f"| {split} | {c['samples']} | {c['changed']} | {c['P185_ids']} | {c['P197_ids']} | {c['BPE_ids']} |")
    if all(c["changed"] == 0 for c in r["stats"].values()):
        lines += ["", "Bu örneklerin tamamında P197 ve P185 aynı fiziksel ID’leri verdi. Bu veri iki seçicinin "
                  "farklı kararlarının öğrenmeye etkisini ölçemiyor."]
    lines += ["", "Her model 5.897.552 parametreyle aynı sırada 384 adım, 80.834 hedef baytı ve 589.824 dolgulu "
              "konum işledi. P185 ve BPE skorları P198 makbuzlarından geldi. İlk bayt ölçümü yalnız görünen "
              "başlangıca dayanır. Sonuç, daha önce kullanılmış 36 DEV belgesindeki 512 kısa devam için geçerlidir."]
    return "\n".join(lines) + "\n"
