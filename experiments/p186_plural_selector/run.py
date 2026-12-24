import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p180_bulk_admission.run import read
from experiments.p185_plural_owner.run import verify as verify_p185
from experiments.p186_plural_selector.model import BASE, PARENT
from experiments.p186_plural_selector.pilot import execute, report
from stable_p21 import ROOT, digest


OUTPUTS = ("gate.json", "calib-evidence.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, sha in read(manifest)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P186 girdi özeti uyuşmuyor " + name)
    receipt = read(PARENT/"receipt.json")
    if verify_p185() != receipt["preparation"] or any(digest(PARENT/k) != h for k,h in receipt["outputs"].items()):
        raise ValueError("P185 tamamlanmış koşu makbuzu uyuşmuyor")
    return digest(manifest)


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("Bir P186 koşusu zaten sürüyor.")
            return 2
        complete = BASE/"LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE/"runs").resolve():
                raise ValueError("Geçersiz P186 koşu konumu")
            receipt = read(out/"receipt.json")
            if verify() != receipt["preparation"] or any(digest(out/k) != receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("P186 tamamlanmış koşu makbuzu uyuşmuyor")
            print("Tamamlanan sonuç", out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n", encoding="utf8")
        with (out/"run.log").open("w", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log)):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (out, BASE):
                    publish_status(folder/"status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P21 kilidi ve tamamlanan P185 makbuzu")
                prep = verify()
                result = execute(out, tick)
                if verify() != prep:
                    raise ValueError("P186 girdileri koşu sırasında değişti")
                for folder in (out, BASE):
                    atomic_json(folder/"result.json", result)
                    (folder/"SONUC.md").write_text(report(result), encoding="utf8")
                atomic_json(out/"receipt.json", dict(preparation=prep, outputs={k: digest(out/k) for k in OUTPUTS}))
                complete.write_text(str(out)+"\n", encoding="utf8")
                tick("P186 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        from experiments.p186_plural_selector.checks import check
        verify()
        check()
    else:
        sys.exit(launch())
