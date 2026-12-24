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
from experiments.p186_plural_selector.run import verify as verify_parent
from experiments.p187_direct_owner.model import BASE
from experiments.p187_direct_owner.pilot import execute, report
from stable_p21 import ROOT, VERSION, digest

OUTPUTS = ("gate.json", "calib-evidence.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    prep = read(manifest)
    for name, expected in prep["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P187 hazırlık özeti değişti "+name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 seçimi veya kilidi değişti")
    # Also verifies the P185 run outputs and the pinned P21 files transitively.
    if verify_parent() != prep["p186_preparation"]:
        raise ValueError("Önceki hazırlık makbuzu değişti")
    return digest(manifest)


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("Bir P187 koşusu zaten açık.")
            return 2
        complete = BASE/"LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE/"runs").resolve():
                raise ValueError("Geçersiz P187 koşu konumu")
            receipt = read(out/"receipt.json")
            if receipt["preparation"] != verify() or any(digest(out/k) != receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("P187 sonuç makbuzu uyuşmuyor")
            print("Tamamlanan sonuç", out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n", encoding="utf8")
        with (out/"run.log").open("w", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout,log)), redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for directory in (out, BASE):
                    publish_status(directory/"status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P21 kilidi, P185 makbuzu ve P187 girdileri")
                prep = verify()
                result = execute(out, tick)
                if prep != verify():
                    raise ValueError("P187 girdileri koşu sırasında değişti")
                for directory in (out, BASE):
                    atomic_json(directory/"result.json", result)
                    (directory/"SONUC.md").write_text(report(result), encoding="utf8")
                atomic_json(out/"receipt.json", dict(preparation=prep, outputs={k:digest(out/k) for k in OUTPUTS}))
                complete.write_text(str(out)+"\n", encoding="utf8")
                tick("P187 tamamlandı", "COMPLETE")
                print(out/"SONUC.md")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        from experiments.p187_direct_owner.checks import check
        verify()
        check()
    else:
        sys.exit(launch())
