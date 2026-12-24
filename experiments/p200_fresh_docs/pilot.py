"""Matched P185/BPE replication. Hold external news aside until final checkpoints exist."""
import json
import math
from pathlib import Path
import platform
from statistics import mean

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm import data
from experiments.p198_input_lm.report import compare
from experiments.p198_input_lm.run import store_marker, verified, verify as verify_p198
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P198 = data.BASE / "runs/20261205T180209252657Z"
SEEDS = (201, 202, 203)
ARMS = data.ARMS
FIXED = dict(parameters=5897552, steps=384, train_bytes=80834, padded_slots=589824)
OUTPUTS = ["run.json","environment.json","result.json","SONUC.md","encoded-news.json","data-receipt.json"]
OUTPUTS += [f"{s}-{a}{ext}" for s in SEEDS for a in ARMS for ext in (".pt",".json","-receipt.json")]


def verify():
    manifest = BASE / "preparation.json"
    for name, expected in data.read(manifest)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P200 hazırlığı değişti " + name)
    receipt = data.read(P198 / "receipt.json")
    if verify_p198() != receipt["preparation"] or any(digest(P198/k) != h for k,h in receipt["outputs"].items()):
        raise ValueError("P198 modeli veya veri makbuzu değişti")
    return digest(manifest)


def read_news():
    audit = data.read(BASE / "material.json")
    with (BASE/"fresh.jsonl").open(encoding="utf8") as stream:
        rows = list(map(json.loads,stream))
    if (digest(BASE/"fresh.jsonl") != audit["sample_sha256"] or
            len(rows) != len({r["doc"] for r in rows}) or len(rows) != audit["selected"] or len(rows) != 512 or
            len({data.content_key(r["prefix"]) for r in rows}) != len(rows) or
            sum(len(r["target"].encode()) for r in rows) != audit["target_bytes"]):
        raise ValueError("Yeni haber seçkisi değişti")
    return rows


def encode_news(rows, tick):
    from experiments.p185_plural_owner.model import tokenizer
    tok = tokenizer()
    identity = data.read(P198 / "data-receipt.json")["audit"]["identity"]
    if (tok.a1_contract_id,tok.scorer.model_id,tok.gate.model_id) != (identity["a1"],identity["a3"],identity["gate"]):
        raise ValueError("P198 ile kullanılan P185 farklı")
    encoded = []
    for i, r in enumerate(rows, 1):
        pair = data.encode_pair(tok, r["prefix"])
        encoded.append(dict(id=r["id"], doc=r["doc"], target=r["target"], **pair))
        if i % 64 == 0:
            tick(f"Yeni haber başlangıcı {i}/{len(rows)}")
    return encoded


def compact(results, seeds, byte_count):
    comp = compare(results, seeds, dict(FIXED,dev_bytes=byte_count))
    rows = []
    for pair in comp["pairs"]:
        scores = {a:pair[a]["final"]["bpb"] for a in ARMS}
        if not all(map(math.isfinite, scores.values())):
            raise ValueError("Sonlu olmayan değerlendirme skoru")
        first = {a:pair[a]["final"]["first_byte_bits"] for a in ARMS}
        rows.append(dict(seed=pair["seed"], **scores, delta=pair["delta"], first_byte=first))
    bpe = mean(r["BPE"] for r in rows)
    return dict(rows=rows, delta=comp["delta"], ci=comp["document_ci95"], verdict=comp["verdict"],
                relative_gain_percent=-100*comp["delta"]/bpe,
                means={a:mean(r[a] for r in rows) for a in ARMS}, docs=len(results[seeds[0],ARMS[0]]["final"]["docs"]),
                bytes=byte_count)


def execute(out, prep, tick):
    import torch
    from experiments.p198_input_lm import lm
    if not torch.cuda.is_available():
        raise RuntimeError("Yerel CUDA aygıtına erişilemiyor")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    env = dict(torch=str(torch.__version__), cuda=torch.version.cuda, device=torch.cuda.get_device_name(0),
               python=platform.python_version(), precision="float32")
    if env != data.read(P198 / "environment.json"):
        raise ValueError("Eşlenmiş P198 çalışma ortamı farklı " + str(env))
    atomic_json(out/"environment.json", env)
    splits = {"train":[], "dev":[]}
    for row in data.records(P198 / "pairs.jsonl.gz"):
        splits[row["split"]].append(row)
    if (len(splits["train"]),len(splits["dev"])) != (3072,512) or set(SEEDS) & set(lm.SEEDS):
        raise ValueError("Kaynak bölümleri veya yeni tohumlar farklı")
    fresh = read_news()
    old_prefix = {data.content_key(r["prefix"]) for group in splits.values() for r in group}
    old_docs = {r["doc"] for group in splits.values() for r in group}
    if any(r["doc"] in old_docs or data.content_key(r["prefix"]) in old_prefix for r in fresh):
        raise ValueError("P198 TRAIN/DEV ile yeni panel arasında örtüşme")
    results = {}
    for s in lm.SEEDS:
        for a in ARMS:
            results[s,a] = data.read(P198 / f"{s}-{a}.json")
    corpus = digest(P198/"pairs.jsonl.gz")
    for i, s in enumerate(SEEDS):
        for a in (ARMS if i % 2 == 0 else ARMS[::-1]):
            record, weights, receipt = (out/f"{s}-{a}{ext}" for ext in (".json",".pt","-receipt.json"))
            if receipt.exists():
                if verified(receipt, prep, [record.name,weights.name])["corpus"] != corpus:
                    raise ValueError("Tamamlanmış modelin veri kimliği farklı")
                tick(f"{s} {a} tamamlanmış model doğrulandı")
            else:
                trained = lm.train_arm(out, s, a, splits, tick)
                atomic_json(record, trained)
                store_marker(receipt, prep, [record,weights], corpus=corpus)
            results[s,a] = data.read(record)
    for (s,a),r in results.items():
        if (r["seed"],r["arm"]) != (s,a):
            raise ValueError("Model ve kayıt kimliği uyuşmuyor")
    cells = {label:compact(results, seeds, 6842) for label,seeds in (("old_old",lm.SEEDS),("new_old",SEEDS))}
    if cells["old_old"]["delta"] != data.read(P198/"result.json")["comparison"]["delta"]:
        raise ValueError("Başlangıç karşılaştırması arşivle uyuşmuyor")
    tick("Eğitim tamamlandı · dondurulmuş dış haberlerde son ağırlıkların ölçümü")
    path, receipt = out/"encoded-news.json", out/"data-receipt.json"
    if receipt.exists():
        verified(receipt, prep, [path.name])
        encoded = data.read(path)
    else:
        encoded = encode_news(fresh, tick)
        atomic_json(path, encoded)
        store_marker(receipt, prep, [path])
    count = sum(len(r["target"].encode()) for r in fresh)
    external = {}
    doc_metrics = {}
    for a in ARMS:
        packed = tuple(t.cuda() for t in lm.tensors(encoded, a))
        for s in (*lm.SEEDS, *SEEDS):
            tick(f"{s} {a} · dış haber ölçümü")
            folder = out if s in SEEDS else P198
            net = lm.LanguageModel()
            net.load_state_dict(torch.load(folder/f"{s}-{a}.pt", map_location="cpu", weights_only=True))
            scores = lm.evaluate(net.cuda(), packed, encoded)
            external[s,a] = dict(results[s,a], final=scores)
            doc_metrics[f"{s}-{a}"] = scores
            del net
    cells.update(old_new=compact(external, lm.SEEDS, count), new_new=compact(external, SEEDS, count))
    return dict(cells=cells, fresh_by_document=doc_metrics, environment=env, budget=FIXED,
                source=data.read(BASE/"material.json"), training_source_sha256=corpus)
