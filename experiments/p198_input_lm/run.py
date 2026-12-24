"""Local, user-launched P198. Reuse the verified paired corpus and completed arms on retry."""
import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import math
import msvcrt
import os
from pathlib import Path
import platform
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from stable_p21 import ROOT, digest
from . import data
from .data import ARMS, BASE, P185, read
from .report import compare, render


def verify():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P198 sabit girdisi değişti " + name)
    from experiments.p185_plural_owner.run import verify as verify_parent
    receipt = read(P185 / "receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185 / k) != v for k, v in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(prep)


def store_marker(path, prep, files, **extra):
    atomic_json(path, dict(preparation=prep, outputs={p.name:digest(p) for p in files}, **extra))


def verified(path, prep, names):
    marker = read(path)
    if (marker["preparation"] != prep or set(marker["outputs"]) != set(names)
            or any(digest(path.parent / k) != h for k, h in marker["outputs"].items())):
        raise ValueError("P198 kayıt bütünlüğü doğrulanamadı " + str(path))
    return marker


def execute(out, prep, tick):
    import torch
    from . import lm
    if not torch.cuda.is_available():
        raise RuntimeError("P198 yerel CUDA aygıtına erişemedi")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    env = dict(torch=str(torch.__version__), cuda=torch.version.cuda, device=torch.cuda.get_device_name(0),
               python=platform.python_version(), precision="float32")
    env_path = out / "environment.json"
    if env_path.exists() and read(env_path) != env:
        raise ValueError("Devam edilen koşuda GPU veya yazılım ortamı farklı")
    atomic_json(env_path, env)
    corpus = out / "pairs.jsonl.gz"
    marker = out / "data-receipt.json"
    if marker.exists():
        audit = verified(marker, prep, [corpus.name])["audit"]
        tick("İki kolun kayıtlı girdi çiftleri doğrulandı")
    else:
        audit = data.prepare(out, tick)
        store_marker(marker, prep, [corpus], audit=audit)
    splits = {"train": [], "dev": []}
    for row in data.records(corpus):
        splits[row["split"]].append(row)
    results, files = {}, [env_path, marker, corpus]
    for i, seed in enumerate(lm.SEEDS):
        for arm in (ARMS if i % 2 == 0 else ARMS[::-1]):
            record = out / f"{seed}-{arm}.json"
            weights = out / f"{seed}-{arm}.pt"
            receipt = out / f"{seed}-{arm}-receipt.json"
            if receipt.exists():
                checked = verified(receipt, prep, [record.name, weights.name])
                if checked["corpus"] != digest(marker):
                    raise ValueError("Kayıtlı modelin verisi farklı")
                tick(f"{seed} {arm} tamamlanmış model doğrulandı")
            else:
                r = lm.train_arm(out, seed, arm, splits, tick)
                atomic_json(record, r)
                store_marker(receipt, prep, [record, weights], corpus=digest(marker))
            results[seed,arm] = read(record)
            files.extend([receipt, record, weights])
    train, dev = (audit["split"][k] for k in ("train", "dev"))
    expected = dict(steps=lm.EPOCHS * math.ceil(train["samples"] / lm.BATCH),
                    train_bytes=lm.EPOCHS * train["target_bytes"], dev_bytes=dev["target_bytes"],
                    padded_slots=train["samples"] * lm.EPOCHS * lm.LENGTH)
    tick("Eşlenmiş eğitim bütçeleri ve belge bazında bit/bayt farkı")
    comparison = compare(results, lm.SEEDS, expected)
    return dict(data=audit, comparison=comparison, environment=env), files


def current_run(prep):
    latest = BASE / "LATEST_RUN.txt"
    runs = BASE / "runs"
    if latest.exists():
        candidate = Path(latest.read_text(encoding="utf8").strip()).resolve()
        if candidate.parent != runs.resolve():
            raise ValueError("P198 koşu yolu geçersiz")
        if read(candidate / "run.json")["preparation"] == prep:
            return candidate
    out = runs / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    atomic_json(out / "run.json", dict(preparation=prep))
    pointer = latest.with_suffix(".tmp")
    pointer.write_text(str(out) + "\n", encoding="utf8")
    pointer.replace(latest)
    return out


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P198 zaten çalışıyor.")
            return 2
        out = current_run(digest(BASE / "preparation.json"))
        print("Günlük", out / "run.log", flush=True)
        with ((out / "run.log").open("a", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout, log)),
              redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (BASE, out):
                    publish_status(folder / "status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P198, P185 ve P21 makbuzları")
                prep = verify()
                receipt = out / "receipt.json"
                if receipt.exists():
                    from .lm import SEEDS
                    names = ["run.json", "environment.json", "data-receipt.json", "pairs.jsonl.gz", "result.json", "SONUC.md"]
                    names += [f"{s}-{a}{ext}" for s in SEEDS for a in ARMS for ext in (".pt",".json","-receipt.json")]
                    verified(receipt, prep, names)
                else:
                    result, files = execute(out, prep, tick)
                    if verify() != prep:
                        raise ValueError("Koşu sırasında sabit girdiler değişti")
                    atomic_json(out / "result.json", result)
                    (out / "SONUC.md").write_text(render(result), encoding="utf8")
                    store_marker(receipt, prep, files + [out/"result.json", out/"SONUC.md", out/"run.json"])
                (BASE/"SONUC.md").write_text((out/"SONUC.md").read_text(encoding="utf8"), encoding="utf8")
                (BASE/"LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
                tick("P198 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                reason = str(error) or type(error).__name__
                (BASE/"SONUC.md").write_text(f"# P198 durdu\n\n{reason}\n\nGünlük `{out / 'run.log'}`.\n", encoding="utf8")
                tick(reason, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    if parser.parse_args().check:
        from .checks import check
        verify()
        check()
        print("P198 kaynak, nedensellik, bayt hizası ve bütçe kontrolleri geçti.")
    else:
        sys.exit(launch())
