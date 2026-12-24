"""Sabit girdiler ve P609'a özel, kesintiye dayanıklı çıktı kayıtları."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P129 = Path("V:/TurkTokenizer/Deneyler/P129-20260924")
HF = P129.parent / "hf-runtime-v1"
PYTHON = HF / "venv/Scripts/python.exe"
P198 = HERE.parent / "p198_input_lm/runs/20261205T180209252657Z"
NEWS = HERE.parent / "p200_fresh_docs"
P200 = NEWS / "runs/20261206T044450259676Z"
P607 = HERE.parent / "p607_bagimsiz_rust_rc2/runs/20261224T192437287795Z"
P608 = HERE.parent / "p608_github_rust_rc2"
ZIP = "TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip"
PIN = "515e53c8cfda2e364a444ef3fdb5e38390c1360802be6e5c36401d1dbd63d103"
QA = (12911, 12923, 12937)
LM = (201, 202, 203)
ARMS = ("plain", "graph", "morph", "shuffled")
SPLITS = ("iid", "lexical", "order", "composition")


def require(test, msg):
    if not test:
        raise ValueError(msg)


def now():
    return datetime.now(timezone.utc).isoformat()


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def rows(p):
    with p.open(encoding="utf8") as f:
        return [json.loads(line) for line in f]


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(p, expected):
    require(p.is_file() and digest(p) == expected, "Dosya eksik veya özeti farklı · "+str(p))


def atomic(p, data):
    tmp = p.with_name(p.name + f".{os.getpid()}.tmp")
    tmp.write_bytes(data.encode("utf8"))
    for i in range(10):
        try:
            tmp.replace(p)
            return
        except PermissionError:
            if i == 9:
                raise
            time.sleep(.08 * (1+i))


def save(p, obj):
    atomic(p, json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+"\n")


def marker(out, label, files, write=False):
    """Bitmiş bir aşamayı yalnızca kaynak ve çıktı kayıtları eşleşirse atla."""
    path = out/(label+".ok.json")
    if not write and not path.exists():
        return False
    record = dict(plan=digest(HERE/"preparation.json"),
                  files={p.relative_to(out).as_posix():digest(p) for p in files})
    if write:
        save(path, record)
    else:
        require(read(path) == record, label+" kayıt bütünlüğü")
    return True


def verify_inputs(tick):
    plan = read(HERE/"preparation.json")
    for rel, expected in plan["pinned"].items():
        verify(ROOT / rel, expected)
    tick("P608 yayın kaydı, P607 Rust ZIP ve P21 kilidi")
    release = read(P608/"receipt.json")
    require(release["published"] and release["public_download_verified"] and
            release["release"]["tag"]=="v0.2.0-rc.2" and release["release"]["prerelease"], "P608")
    for f in (P607/ZIP, P607/(ZIP+".sha256")):
        verify(f, release["inputs"][f.relative_to(ROOT).as_posix()])
    require(digest(P607/ZIP)==PIN==read(P607/"paket.json")["sha256"],"RC2 ZIP")
    previous = read(P607/"receipt.json")
    require(previous["exact"],"P607 eşitliği")
    verify(P607/"paket.json",previous["outputs"]["paket.json"])
    tick("P198 ve P200 · kayıtlı eğitim, BPE ve P185 denetimleri")
    for folder, names in ((P198, ["pairs.jsonl.gz", "data-receipt.json"]),
                          (P200, ["result.json","encoded-news.json","environment.json"] +
                           [f"{s}-{a}.json" for a in ("BPE","P185") for s in LM])):
        hashes = read(folder/"receipt.json")["outputs"]
        for name in names:
            verify(folder/name, hashes[name])
    verify(NEWS/"fresh.jsonl",read(NEWS/"material.json")["sample_sha256"])
    verify(P198/"pairs.jsonl.gz",read(P200/"result.json")["training_source_sha256"])
    tick("P129 · kaynaklar, soru grupları, sabit kontroller ve yerel Qwen ağırlıkları")
    stamp = read(P129/"release-receipt.json")
    require(stamp["status"]=="COMPLETE" and stamp["engineering"]=="PASS", "P129")
    for name, expected in stamp["files_sha256"].items():
        if name.startswith(("scripts/", "results/train-", "results/eval-")) or name in (
                "data/episodes.json", "data/schema.json", "data/train.jsonl", "data/eval.jsonl", "data/manifest.json",
                "summary.json", "protocol.json", "controls/execution-freeze.json"):
            verify(P129/name,expected)
    frozen = read(P129/"controls/execution-freeze.json")
    for path in (ROOT/"releases/p21-stable/lock.json", HF/"install.json", HF/"Qwen3-0.6B-Base/download-receipt.json"):
        verify(path, frozen["external_receipts"][str(path)])
    for name, expected in read(HF/"Qwen3-0.6B-Base/download-receipt.json")["files_sha256"].items():
        verify(HF/"Qwen3-0.6B-Base"/name,expected)
    require(PYTHON.is_file(),"P129 Python ortamı")
    cfg = read(P129/"protocol.json")
    require(tuple(cfg["seeds"])==QA and cfg["batch_size"]==16 and cfg["microbatch"]==2 and
            cfg["epochs"]==3 and cfg["bootstrap_samples"]==10000,"P129 protokolü")
    return plan
