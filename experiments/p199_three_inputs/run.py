import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
import os
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import store_marker, verified
from stable_p21 import digest
from .pilot import BASE, SEEDS, execute, verify
from .report import render

OUTPUTS = ["run.json", "triples.jsonl.gz", "data-receipt.json", "result.json", "SONUC.md"] + [
    f"{seed}-P197{ext}" for seed in SEEDS for ext in (".pt",".json","-receipt.json")]


def run_directory(prep):
    latest = BASE / "LATEST_RUN.txt"
    runs = BASE / "runs"
    if latest.exists():
        previous = Path(latest.read_text(encoding="utf8").strip()).resolve()
        if previous.parent != runs.resolve():
            raise ValueError("Geçersiz P199 koşu dizini")
        if read(previous / "run.json")["preparation"] == prep:
            return previous
    out = runs / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    atomic_json(out / "run.json", dict(preparation=prep))
    temp = latest.with_suffix(".tmp")
    temp.write_text(str(out) + "\n", encoding="utf8")
    temp.replace(latest)
    return out


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P199 zaten çalışıyor.")
            return 2
        prep = digest(BASE / "preparation.json")
        out = run_directory(prep)
        print("Günlük", out / "run.log", flush=True)
        with ((out / "run.log").open("a", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout, log)),
              redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (out, BASE):
                    publish_status(folder / "status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P197, P198 ve donmuş taban makbuzları")
                if verify() != prep:
                    raise ValueError("Başlatılan P199 hazırlığı değişti")
                receipt = out / "receipt.json"
                if receipt.exists():
                    verified(receipt, prep, OUTPUTS)
                else:
                    result = execute(out, prep, tick)
                    if verify() != prep:
                        raise ValueError("P199 girdileri koşu sırasında değişti")
                    atomic_json(out / "result.json", result)
                    (out / "SONUC.md").write_text(render(result), encoding="utf8")
                    store_marker(receipt, prep, [out / name for name in OUTPUTS])
                (BASE / "SONUC.md").write_text((out / "SONUC.md").read_text(encoding="utf8"), encoding="utf8")
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
                tick("P199 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as exc:
                traceback.print_exc()
                reason = str(exc) or type(exc).__name__
                (BASE / "SONUC.md").write_text(f"# P199 durdu\n\n{reason}\n\nGünlük `{out / 'run.log'}`.\n", encoding="utf8")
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
        print("P199 hazırlık kontrolleri geçti.")
    else:
        sys.exit(launch())
