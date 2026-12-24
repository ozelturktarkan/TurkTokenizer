"""Yalnız dosyaları ve girdi yapılarını doğrular. Deney modülü yüklemez."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN = "b5578a3ec3dffe3ee8a82a72541a266ad976ceb49fac55d44d91e311f273f448"
SPLIT = "P421 ve P439 tasarımları · P424/P435 TRAIN · geliştirme"
ARCH = HERE.parent / "p438_dal_denetimi_archive"
FIRST = HERE/"runs"/"20261218T155007465311Z"
FIRST_TAG = "d44100b056b6f12abffa0efb2dde9ba7bd5bc8737787876240e9e49e63da8ae4"
DESIGN_SHA = "42c43e2c41d375e69bd9583f335540a3f49f1a6e517869ebaac74452032a88d1"
BASE = {418: HERE.parent/"p418_tamlayan_tamlanan", 419: HERE.parent/"p419_bas_ve_fiilimsi",
        421: HERE.parent/"p421_yanlis_askiya_alma", 424: HERE.parent/"p424_train_kapsam",
        435: HERE.parent/"p435_train_aday_denetimi"}
FILES = ("__init__.py", "BASLAT.cmd", "hazirla.py", "run.py", "kisi.py", "izler.py", "olcum.py",
         "kontrol.py", "rapor.py", "kosu_denetimi.py", "metinler.json", "beklentiler.json",
         "README.md", "YONTEM.md")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rel(p):
    return p.relative_to(ROOT).as_posix()


def lines(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def run(n):
    return BASE[n]/"runs"/read(ARCH/"receipt.json")["previous_runs"][str(n)]


def outside_controls(left, right, controls):
    # P416 adresleri sözlük anahtarı, kontrol gruplarını değer olarak tutar.
    return left not in controls and right not in controls


def recovered_design(pin, texts):
    archive = HERE/"revisions"/"ilk"
    pin(archive/"preparation.json", FIRST_TAG)
    original = read(archive/"preparation.json")
    for file, expected in original["package"].items():
        path = ROOT/file
        if path in (HERE/"hazirla.py", HERE/"izler.py"):
            pin(archive/path.name, expected)
        else:
            require(digest(path) == expected, file)
    status = read(FIRST/"status.json")
    require(status["state"] == "FAILED" and status["preparation"] == FIRST_TAG
            and read(FIRST/"run.json")["preparation"] == FIRST_TAG
            and not (FIRST/"receipt.json").exists() and (FIRST/"train.jsonl").stat().st_size == 0,
            "İlk koşunun durumu")
    for name in ("run.json","status.json"):
        pin(FIRST/name, digest(FIRST/name))
    source = FIRST/"tasarim.jsonl"
    pin(source, DESIGN_SHA)
    rows = list(lines(source))
    expected = {**read(BASE[421]/"metinler.json"), **texts}
    require(len(rows) == len(expected) == 44 and all(r["aligned"] for r in rows)
            and {r["case"]:r["text"] for r in rows} == expected, "Eksik tasarım izi")
    return dict(run=FIRST.name, preparation=FIRST_TAG, file=rel(source), sha256=DESIGN_SHA,
                sentences=len(rows))


def build():
    sources = {}
    def pin(p, expected):
        require(digest(p) == expected, rel(p))
        sources[rel(p)] = expected

    pin(ARCH/"receipt.json", PIN)
    archive = read(ARCH/"receipt.json")
    require(archive["a1_contract_id"] == A1 and archive["archive_only"], "P438")
    for name, sha in archive["output_sha256"].items():
        pin(ARCH/name, sha)
    # Bu arşiv yalnız geliştirme çıktılarıyla eski deney paketlerini birleştirir.
    for name, sha in archive["source_sha256"].items():
        pin(ROOT/name, sha)
    for n in BASE:
        rec = run(n)/"receipt.json"
        require(rel(rec) in sources and read(rec)["a1_contract_id"] == A1 and
                not read(rec)["sealed_test_used"] and not read(rec)["training_applied"], n)
    lock = read(ROOT/"releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    for name in ("stable_p21.py", "typed_candidates_p21.py", "context_p21.py"):
        pin(ROOT/name, lock["files_sha256"][name])
    old = read(BASE[424]/"preparation.json")
    for name in ("results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz",
                 "results_architecture_p21/candidate-delta.jsonl.gz"):
        pin(ROOT/name, old["sources"][name])
    for p in (BASE[421]/"beklentiler.json", BASE[418]/"karsilastirma.json",
              run(419)/"hedefler.json", run(421)/"baglar.jsonl", run(424)/"tarama.jsonl",
              run(435)/"konumlar.jsonl.gz", BASE[424]/"preparation.json"):
        require(rel(p) in sources, rel(p))
    texts, specs = read(HERE/"metinler.json"), read(HERE/"beklentiler.json")
    require(len(texts) == len(specs) == 40 and list(texts) == [r["case"] for r in specs], "Tasarım")
    require(len(set(texts.values())) == len(texts) and not set(texts.values()).intersection(
            read(BASE[421]/"metinler.json").values()), "Yinelenen cümle")
    for spec in specs:
        require(0 <= spec["owner"] < spec["head"] < len(texts[spec["case"]].split())
                and spec["chains"] and spec["left_events"], spec["case"])
    states = read(run(424)/"result.json")["states"]["ek"]
    require(sum(states.values()) == 18376 and states["hypothesis"]+states["supported"] == 3532, "EK")
    controls = {address:group for group, addresses in read(ARCH/"summary.json")["controls"].items()
                for address in addresses}
    require(len(controls)==55 and outside_controls("a","b",controls)
            and all(not outside_controls(x,"b",controls) and not outside_controls("a",x,controls)
                    for x in controls), "İki uçta kontrol adresi üyeliği")
    resume = recovered_design(pin, texts)
    inventory = dict(cache=old["inventory"], states=states,
                     design=Counter(x["kind"] for x in specs), pilot=22, prior=5)
    files = [HERE/f for f in FILES] + [ROOT/"DEVAM-NOKTASI-P439.md"]
    for p in files:
        if p.suffix == ".py":
            compile(p.read_text(encoding="utf-8-sig"), rel(p), "exec")
    manifest = dict(phase="P439", a1_contract_id=A1, split=SPLIT, source_run=run(435).name,
                    previous_runs={str(i):run(i).name for i in BASE}, inventory=inventory,
                    sources=sources, package={rel(p):digest(p) for p in files}, resume=resume,
                    agent_draft=True, model_training=False, training_applied=False,
                    calibration_applied=False, production_changed=False, sealed_test_used=False)
    tag = HERE/"preparation.json"
    latest = (HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip()
    if latest == FIRST.name and digest(tag) == FIRST_TAG:
        require(read(HERE/"status.json") == read(FIRST/"status.json"), "Koşu durumu değişti")
        pending = HERE/"preparation.next.json"
        pending.write_bytes((json.dumps(manifest, ensure_ascii=False, indent=2)+"\n").encode())
        pending.replace(tag)
    else:
        require(manifest == read(tag), "Koşu başlamış. Hazırlık değiştirilemez.")
    if latest == FIRST.name:
        ready = dict(phase="P439", state="READY", experiment_started=False,
                     message="Adres kontrolü düzeltildi. 44 tasarım kaydı hazır. BASLAT.cmd ile devam edilebilir.",
                     resume_from=FIRST.name,
                     run=None, preparation=digest(tag), training_applied=False,
                     calibration_applied=False, sealed_test_used=False)
        (HERE/"status.json").write_bytes((json.dumps(ready, ensure_ascii=False, indent=2)+"\n").encode())
    print("P439", inventory, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
