"""Offline Windows runner. --check never evaluates the six natural records."""
import argparse
from datetime import datetime, timezone
import json
import msvcrt
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p172_talep.run import verify as verify_parent
from experiments.p173_vehicle_object.controls import check
from experiments.p173_vehicle_object.inputs import BASE, ROOT, read_json
from experiments.p173_vehicle_object.pilot import evaluate, render
from stable_p21 import digest

PREP = BASE / "preparation-receipt.json"
P172_RUN = ROOT / "experiments/p172_talep/runs/20261128T122828052981Z"


def verify_files(folder, hashes):
    for name, expected in hashes.items():
        if digest(folder / name) != expected:
            raise ValueError("Dosya özeti farklı " + name)


def verify():
    verify_files(ROOT, read_json(PREP)["sources_sha256"])
    parent = verify_parent()
    receipt = read_json(P172_RUN / "receipt.json")
    verify_files(P172_RUN, receipt["outputs_sha256"])
    result = read_json(P172_RUN / "result.json")
    if (result["state"] != "COMPLETE" or result["protection"] != parent
            or receipt["preparation_sha256"] != parent["preparation_sha256"]):
        raise ValueError("P172 kapanış kaydı uyuşmuyor")
    return parent


def run(out):
    start = time.monotonic()
    with (out / "run.log").open("w", encoding="utf8") as log:
        def tick(phase, state="RUNNING", **details):
            entry = dict(state=state, phase=phase, run=str(out), updated_utc=datetime.now(timezone.utc).isoformat(),
                         elapsed_seconds=round(time.monotonic()-start, 3), **details)
            for folder in (out, BASE):
                publish_status(folder / "status.json", entry, print)
            print(json.dumps(entry, ensure_ascii=False), file=log, flush=True)
            print(phase, flush=True)

        try:
            tick("Kaynaklar ve P21 kilidi")
            protection = verify()
            fixtures = check()
            tick("İki TRAIN hedefi, üç kontrol ve başlangıç örneği")
            rows, counts = evaluate(read_json(BASE / "train-cases.json"))
            ok = counts["veda_safe"] and counts["control_triggers"] == 0
            state = "COMPLETE" if ok else "GUARD_FAILED"
            if protection != verify():
                raise ValueError("Koşu sırasında koruma kaydı değişti")
            report = render(rows, counts)
            result = dict(state=state, run=str(out), counts=counts, synthetic_checks=fixtures,
                          parent_protection=protection, model_calls=0, score_updates=0)
            atomic_json(out / "evidence.json", rows)
            atomic_json(out / "result.json", result)
            (out / "SONUC.md").write_text(report, encoding="utf8")
            names = ("evidence.json", "result.json", "SONUC.md")
            atomic_json(out / "receipt.json", dict(preparation_sha256=digest(PREP), outputs_sha256={
                n: digest(out / n) for n in names}))
            atomic_json(BASE / "result.json", result)
            (BASE / "SONUC.md").write_text(report, encoding="utf8")
            if ok:
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
            tick(state, state)
            return 0 if ok else 1
        except (Exception, KeyboardInterrupt) as exc:
            traceback.print_exc(file=log)
            error = str(exc) or type(exc).__name__
            for folder in (BASE, out):
                (folder / "SONUC.md").write_text("# P173 koşusu durdu\n\n" + error + "\n", encoding="utf8")
                atomic_json(folder / "result.json", dict(state="FAILED", run=str(out), error=error))
            tick("Koşu durdu", "FAILED", error=error)
            print(error)
            return 1


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P173 zaten çalışıyor.", BASE / "status.json")
            return 2
        complete = BASE / "LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip())
            receipt = read_json(out / "receipt.json")
            verify()
            verify_files(out, receipt["outputs_sha256"])
            if receipt["preparation_sha256"] != digest(PREP) or read_json(out / "result.json")["state"] != "COMPLETE":
                raise ValueError("Tamamlanmış P173 koşusunun makbuzu uyuşmuyor")
            print("P173 tamamlanmış.", out / "SONUC.md")
            return 0
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Günlük:", out / "run.log", flush=True)
        return run(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        verify()
        print(f"{len(check())} sentetik kontrol geçti. P21 kilidi ve kaynak makbuzları doğrulandı.")
    else:
        sys.exit(launch())
