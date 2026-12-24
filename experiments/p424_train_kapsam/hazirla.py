"""P424 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p423_obek_siniri_kisi"
RUN = PREV / "runs/20261217T224659687726Z"
PIN = "4f25023bcf89ed488a516af7acfe2e3113af75898359b4a61759a2cd01af1baf"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "Ana TRAIN · P15 ham sözcükleri, P11 ve P21 aday önbelleği"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(file, data):
    (HERE / file).write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rel(path):
    return path.relative_to(ROOT).as_posix()


def previous():
    sources = {}
    def pin(path, expected):
        require(digest(path) == expected, rel(path))
        sources[rel(path)] = expected
    note = PREV / "kosu_inceleme_makbuzu.json"
    pin(note, PIN)
    audit = read(note)
    pin(RUN / "receipt.json", audit["receipt_sha256"])
    pin(PREV / "preparation.json", audit["preparation_sha256"])
    prep = read(PREV / "preparation.json")
    receipt = read(RUN / "receipt.json")
    require(audit["run"] == RUN.name and receipt["preparation"] == audit["preparation_sha256"]
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P423")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    pin(TRAIN_META, "0ac8e0ff4f7d411f857b258e70350adc5a502aa30b938860fb6c9772a18628a1")
    pin(PARENT_META, "7368faf16cc827aa2ab75c7c657ccc4b7fb9236c2ca0c106ee2ec8fe3ff3b50d")
    pin(CARDS, read(CARDS.parent / "receipt.json")["output_sha256"][rel(CARDS)])
    require(read(TRAIN_META)["export_sha256"] == sources[rel(TRAIN)] and
            read(PARENT_META)["sha256"] == sources[rel(PARENT)] and
            read(DELTA_META)["sha256"] == sources[rel(DELTA)] and
            read(DELTA_META)["native_manifest"] == lock["native_manifest"], "Veri makbuzları")
    return sources


TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
TRAIN_META = TRAIN.with_name("repaired-train-manifest.json")
PARENT = ROOT / "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
PARENT_META = PARENT.with_name("candidate-manifest.json")
DELTA = ROOT / "results_architecture_p21/candidate-delta.jsonl.gz"
DELTA_META = DELTA.with_name("candidate-delta-manifest.json")
P418 = HERE.parent / "p418_tamlayan_tamlanan"
CARDS = HERE.parent / "p416_ortak_morfolojik_kurallar_archive/kontrol_disi.jsonl"
CONTROL_FILE = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


def build():
    sources = previous()
    for p in (CONTROL_FILE, P418/"metinler.json", P418/"onbellek.json", RUN/"baglar.jsonl"):
        require(rel(p) in sources, rel(p))
    counts = read(TRAIN_META)["counts"]
    inventory = dict(sentences=counts["sentences"], tokens=counts["tokens"],
          parent=read(PARENT_META)["counts"]["words"], delta=read(DELTA_META)["counts"]["recomputed_forms"],
          controls={name: len(v) for name, v in read(CONTROL_FILE)["controls"].items()},
          previous=read(RUN / "result.json")["source_edges"])
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "tarama.py", "sayim.py",
                "rapor.py", "kontrol.py", "run.py", "BASLAT.cmd", "README.md", "YONTEM.md")]
    files.append(ROOT / "DEVAM-NOKTASI-P424.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P424", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P424", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
