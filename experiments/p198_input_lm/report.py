import math
import random
from statistics import mean

from .data import ARMS


def compare(results, seeds, expected):
    pairs = []
    documents = None
    diffs = []
    for seed in seeds:
        left, right = (results[seed, arm] for arm in ARMS)
        for k in ("init_sha256", "parameters", "schedule_sha256", "steps", "train_bytes", "padded_slots"):
            if left[k] != right[k] or (k in expected and left[k] != expected[k]):
                raise ValueError(f"Eşlenmiş eğitim bütçesi veya başlangıç farklı {seed} {k}")
        a, b = left["final"], right["final"]
        docs = sorted(a["docs"])
        if (docs != sorted(b["docs"]) or documents is not None and documents != docs
                or a["bytes"] != b["bytes"] or a["bytes"] != expected["dev_bytes"]):
            raise ValueError("DEV belge/bayt eşleşmesi bozuk")
        documents = docs
        row = {}
        for d in docs:
            x, y = a["docs"][d], b["docs"][d]
            if (x["bytes"], x["samples"]) != (y["bytes"], y["samples"]):
                raise ValueError("Aynı belge farklı hedefler içeriyor")
            row[d] = ((x["nats"] - y["nats"]) / math.log(2), x["bytes"])
        diffs.append(row)
        pairs.append(dict(seed=seed, delta=a["bpb"]-b["bpb"], **{arm:results[seed,arm] for arm in ARMS}))
    # Average paired seeds inside each document, then resample whole documents.
    # Repeated seeds are not additional independent DEV documents.
    bits = [mean(t[d][0] for t in diffs) for d in documents]
    sizes = [diffs[0][d][1] for d in documents]
    if any(row[d][1] != size for row in diffs for d, size in zip(documents, sizes)):
        raise ValueError("Tohumlar arasında DEV hedefi değişti")
    rng = random.Random(198)
    samples = []
    for _ in range(4000):
        indices = rng.choices(range(len(bits)), k=len(bits))
        samples.append(sum(bits[i] for i in indices) / sum(sizes[i] for i in indices))
    samples.sort()
    lo, hi = samples[99], samples[3899]
    delta = sum(bits) / sum(sizes)
    if not math.isclose(delta, mean(p["delta"] for p in pairs), abs_tol=1e-9):
        raise ValueError("Belge ve tohum toplamları uyuşmuyor")
    if hi < 0 and all(p["delta"] < 0 for p in pairs):
        verdict = "P185 girdisi bu pilotta daha düşük kayıp verdi."
    elif lo > 0 and all(p["delta"] > 0 for p in pairs):
        verdict = "Düz BPE girdisi bu pilotta daha düşük kayıp verdi."
    else:
        verdict = "Bu pilot iki girdi arasında güvenilir bir üstünlük ayıramadı."
    return dict(pairs=pairs, delta=delta, document_ci95=[lo,hi], verdict=verdict)


def render(result):
    comp, data = result["comparison"], result["data"]["split"]
    rows = ["# P198 · P185 ve düz BPE ile devam tahmini", "", comp["verdict"], "",
            "Birincil ölçü, aynı devamın UTF-8 baytı başına bit maliyetidir. Düşük değer daha iyidir.",
            "", "| Tohum | P185 başlangıç → son | BPE başlangıç → son | Son fark (P185 − BPE) |",
            "|---:|---:|---:|---:|"]
    for p in comp["pairs"]:
        vals = [f"{p[a]['initial_bpb']:.4f} → {p[a]['final']['bpb']:.4f}" for a in ARMS]
        rows.append(f"| {p['seed']} | {vals[0]} | {vals[1]} | {p['delta']:+.4f} |")
    lo, hi = comp["document_ci95"]
    rows += ["", f"Üç tohumun ortalama farkı **{comp['delta']:+.4f} bit/bayt**. "
             f"Eşlenmiş belge bootstrap %95 aralığı [{lo:+.4f}, {hi:+.4f}]. "
             "Aralık belge örneklemesindeki belirsizliği gösterir. Karar için üç tohumda da aynı yön aranır.",
             "", "| Bölüm | Belge | Metin çifti | Ortak girdi baytı | P185 ID | BPE ID | Ortak hedef baytı |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k, d in data.items():
        rows.append(f"| {k} | {d['documents']} | {d['samples']} | {d['prefix_bytes']} | "
                    f"{d['P185_ids']} | {d['BPE_ids']} | {d['target_bytes']} |")
    rows += ["", "| Tohum | Kol | Parametre | Adım | Eğitim hedef baytı | İşlenen konum (dolgulu) | "
             "İlk bayt (bit) | Eğitim sn | Tepe GPU MiB |", "|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for p in comp["pairs"]:
        for arm in ARMS:
            r = p[arm]
            rows.append(f"| {p['seed']} | {arm} | {r['parameters']} | {r['steps']} | {r['train_bytes']} | "
                        f"{r['padded_slots']} | {r['final']['first_byte_bits']:.4f} | "
                        f"{r['train_seconds']:.1f} | {r['peak_allocated_mib']:.1f} |")
    rows += ["", "İki kol aynı ham başlangıcı görüp aynı kısa devamı üretmeyi öğrendi. İlk bayt sütunu, "
             "modelin henüz devamın hiçbir baytını görmediği tahmindir. Ölçüm, daha önce seçici geliştirmede "
             "incelenen DEV belgeleriyle ve bu eğitim bütçesiyle sınırlıdır."]
    return "\n".join(rows) + "\n"
