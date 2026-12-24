"""P435 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p434_bag_ozeti"
RUN = PREV / "runs/20261218T020848015142Z"
PIN = "a25480a5bc4046e19bad1641b1522550394e79f9958438772db28e023192fc7b"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P15 TRAIN · P21 adayları ve kayıtlı iç geliştirme önerileri"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P434")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


REF = HERE.parent / "p424_train_kapsam/preparation.json"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
ARCH = ROOT / "results_architecture_p21"
OLD = ROOT / "results_architecture_p20"
P20 = OLD / "training-review-accounting.json"
META = ARCH / "native-trained/example-metadata.jsonl.gz"
INNER = ARCH / "inner-aligned-source.jsonl.gz"
GAPS = ARCH / "train-gap-records.jsonl.gz"
RECEIPTS = {21:"a478d7f0916196fb331a5d46ceac9cdeb02fc091755d7506449998bceeadf0d4",
            20:"e6e022eec4a2648f7a377dcaf8b3ab6c79277febf5d9708e443016aac2f0e84b"}


def lines(path):
    with (gzip.open(path,"rt",encoding="utf8") if path.suffix==".gz" else path.open(encoding="utf8")) as f:
        for line in f:
            yield json.loads(line)


def materials(sources):
    def pin(path,sha):
        require(digest(path)==sha and sources.get(rel(path),sha)==sha,rel(path))
        sources[rel(path)]=sha
    for version,base in [(21,ARCH),(20,OLD)]:
        note = base/"release-receipt.json"
        pin(note,RECEIPTS[version])
        r = read(note)
        require(not r["sealed_used"],"TEST")
        files = [P20] if version==20 else [META,INNER,GAPS]+[ARCH/name for name in (
            "document-plan.json","full-frequencies.json","inner-frequencies.json","train-gap-recovery.json",
            "matrix-verification.json","inner-proposal-evaluation.json","candidate-delta.jsonl.gz")]
        for path in files:
            pin(path,r["artifact_sha256"][str(path.relative_to(base))])
        for name in (["supervision"] if version==20 else ["prepare","data","supervision","evaluate","discover"]):
            path = ROOT/f"training_controls/architecture_p{version}"/(name+".py")
            pin(path,r["source_sha256"][str(path.relative_to(ROOT))])
    lock = read(ROOT/"releases/p21-stable/lock.json")
    for path in ("training_controls/architecture_p12/lexical-review.json","morphology_p12.py",
                 "morphology_p11.py","context_p19.py","boundary_p20.py"):
        pin(ROOT/path,lock["files_sha256"][path])
    require(all(rel(p) in sources for p in (TRAIN,REF,CONTROLS,RUN/"baglar.jsonl",RUN/"kontroller.json",
            REF.parent/"tarama.py",ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz")),
            "Girdi")
    alerts = [r["addresses"] for r in lines(RUN/"baglar.jsonl") if r["alert"]]
    ctr = read(RUN/"kontroller.json")
    regression = [r["addresses"] for r in ctr["regression"]]
    reserved = read(CONTROLS)["controls"]
    require(reserved==ctr["previous"]["reserved"] and len(alerts)==34 and len(regression)==29,"Önceki kümeler")
    write("adresler.json",dict(alerts=alerts,regression=regression,reserved=reserved))
    v = read(REF)["inventory"]
    return dict(sentences=v["sentences"],tokens=v["tokens"],cases=sum(read(P20)["counts"].values()),
                metadata=read(ARCH/"matrix-verification.json")["counts"]["examples"],
                proposals=read(ARCH/"inner-proposal-evaluation.json")["models"]["aligned"]["counts"]["source_words"])


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","kanit.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P435.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P435", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P435", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
