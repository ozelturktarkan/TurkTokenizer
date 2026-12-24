"""Replay the frozen P198 examples. Only the visible prefix is passed to P197."""
from collections import Counter
import gzip
import json
from pathlib import Path
import platform

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm import data
from experiments.p198_input_lm.run import store_marker, verified
from stable_p21 import ROOT, digest
from .report import summarize

BASE = Path(__file__).resolve().parent
P197 = ROOT / "experiments/p197_rival_roots/runs/20261205T161431370793Z"
P198 = data.BASE / "runs/20261205T180209252657Z"
SEEDS = (145, 146, 147)


def verify():
    manifest = BASE / "preparation.json"
    for name, sha in data.read(manifest)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P199 sabit girdisi değişti " + name)
    from experiments.p197_rival_roots.run import verify as verify_p197
    for directory in (P197, P198):
        receipt = data.read(directory / "receipt.json")
        source = directory.parents[1] / "preparation.json"
        if receipt["preparation"] != digest(source):
            raise ValueError("Önceki koşunun hazırlık makbuzu farklı " + str(directory))
        for name, expected in receipt["outputs"].items():
            if digest(directory / name) != expected:
                raise ValueError("Önceki koşunun çıktısı farklı " + name)
    # Includes the frozen P185/P21 chain. P198's LM, batching, metrics and I/O
    # sources are also pinned in this experiment's preparation manifest.
    verify_p197()
    return digest(manifest)


def tokenizer():
    from experiments.p197_rival_roots.model import tokenizer as load
    tok = load(P197)
    r = data.read(P197 / "result.json")
    if ((tok.a1_contract_id, tok.scorer.model_id, tok.gate.model_id, len(tok.codec.entries)) !=
            (r["a1"], r["a3"], r["a2"], data.VOCAB)):
        raise ValueError("P197 A1, A3, A2 veya ID sözlüğü farklı")
    return tok


def third_input(tok, row):
    prefix = row["prefix"]
    raw = prefix.encode("utf8")
    ids = tok.encode(prefix)
    if (not 0 < len(ids) <= len(raw) <= data.PREFIX_BYTES or
            any(type(i) is not int or not 8 <= i < data.VOCAB for i in ids)
            or tok.codec.decode_bytes(ids) != raw):
        raise ValueError("P197 fiziksel ID veya geri çözüm hatası " + row["id"])
    return ids


def prepare(path, tick):
    tok = tokenizer()
    counts = {k:Counter(samples=0, target_bytes=0, changed=0, P197_ids=0, P185_ids=0, BPE_ids=0)
              for k in data.CAP}
    with gzip.open(path, "wt", encoding="utf8") as out:
        for row in data.records(P198 / "pairs.jsonl.gz"):
            split = row["split"]
            ids = third_input(tok, row)
            c = counts[split]
            c.update(samples=1, target_bytes=len(row["target"].encode()), changed=int(ids != row["P185"]),
                     P197_ids=len(ids), P185_ids=len(row["P185"]), BPE_ids=len(row["BPE"]))
            out.write(json.dumps(dict(row, P197=ids), ensure_ascii=False) + "\n")
            if c["samples"] % 128 == 0:
                tick(f"{split} · {c['samples']}/{data.CAP[split]} başlangıç")
    archived = data.read(P198 / "data-receipt.json")["audit"]["split"]
    for k, c in counts.items():
        if any(c[field] != archived[k][field] for field in ("samples","target_bytes","P185_ids","BPE_ids")):
            raise ValueError("P198 örnek veya bayt sayısı farklı " + k)
    return counts


def execute(out, prep, tick):
    import torch
    from experiments.p198_input_lm import lm
    if lm.SEEDS != SEEDS or not torch.cuda.is_available():
        raise RuntimeError("P198 tohumları veya yerel CUDA aygıtı kullanılamıyor")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    env = dict(torch=str(torch.__version__), cuda=torch.version.cuda, device=torch.cuda.get_device_name(0),
               python=platform.python_version(), precision="float32")
    if env != data.read(P198 / "environment.json"):
        raise ValueError("P198 ile eşlenmiş çalışma ortamı farklı " + str(env))
    corpus = out / "triples.jsonl.gz"
    marker = out / "data-receipt.json"
    if marker.exists():
        stats = verified(marker, prep, [corpus.name])["stats"]
        tick("Üçlü girdi önbelleği doğrulandı")
    else:
        tick("P197 ile P198 başlangıçlarını kodlama")
        stats = prepare(corpus, tick)
        store_marker(marker, prep, [corpus], stats=stats)
    splits = {k:[] for k in data.CAP}
    for r in data.records(corpus):
        splits[r["split"]].append(r)
    results = {}
    corpus_id = digest(marker)
    for seed in SEEDS:
        for arm in data.ARMS:
            results[seed,arm] = data.read(P198 / f"{seed}-{arm}.json")
        record = out / f"{seed}-P197.json"
        weights = out / f"{seed}-P197.pt"
        receipt = out / f"{seed}-P197-receipt.json"
        if receipt.exists():
            if verified(receipt, prep, [record.name,weights.name])["corpus"] != corpus_id:
                raise ValueError("P197 modelinin girdi önbelleği farklı")
            tick(f"{seed} P197 tamamlanmış ağırlıklar doğrulandı")
        else:
            trained = lm.train_arm(out, seed, "P197", splits, tick)
            atomic_json(record, trained)
            store_marker(receipt, prep, [record,weights], corpus=corpus_id)
        results[seed,"P197"] = data.read(record)
    tick("Üç kolun bütçeleri, belge aralıkları ve bit/bayt karşılaştırması")
    expected = dict(steps=384, train_bytes=80834, padded_slots=589824, parameters=5897552, dev_bytes=6842)
    metrics = summarize(results, SEEDS, expected)
    archived = data.read(P198 / "result.json")["comparison"]
    reproduced = metrics["comparisons"][-1]
    if (reproduced["delta"], reproduced["ci"]) != (archived["delta"], archived["document_ci95"]):
        raise ValueError("Arşivdeki P185 ve BPE karşılaştırması eşleşmedi")
    return dict(stats=stats, environment=env, expected=expected, P197_run=P197.name, P198_run=P198.name, **metrics)
