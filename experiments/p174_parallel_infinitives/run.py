"""Local CPU runner. The preflight checks metadata and constructed inputs only."""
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
from experiments.p173_vehicle_object.run import verify as verify_p173, verify_files
from experiments.p174_parallel_infinitives.checks import check
from experiments.p174_parallel_infinitives.pilot import BASE, ROOT, P173, cases, evaluate, read_json, render, summarize
from stable_p21 import digest
from turktokenizer import load_selected

PREP = BASE / "preparation-receipt.json"
PRIOR = P173 / "runs/20261129T032949130505Z"


def verify():
    verify_files(ROOT, read_json(PREP)["sources_sha256"])
    parent = verify_p173()
    old = read_json(PRIOR / "result.json")
    receipt = read_json(PRIOR / "receipt.json")
    verify_files(PRIOR, receipt["outputs_sha256"])
    if (old["state"] != "COMPLETE" or old["parent_protection"] != parent or
            receipt["preparation_sha256"] != digest(P173 / "preparation-receipt.json")):
        raise ValueError("P173 koşu makbuzu uyuşmuyor")
    return digest(PREP)


def run(out):
    start = time.monotonic()
    with (out / "run.log").open("w", encoding="utf8") as log:
        def tick(phase, state="RUNNING", **info):
            entry = dict(state=state, phase=phase, run=str(out), updated_utc=datetime.now(timezone.utc).isoformat(),
                         elapsed_seconds=round(time.monotonic()-start,3), **info)
            for folder in (out, BASE):
                publish_status(folder / "status.json", entry, print)
            print(json.dumps(entry, ensure_ascii=False), file=log, flush=True)
            print(phase, flush=True)

        try:
            tick("Kaynak ve P21 kilidi")
            prep = verify()
            fixtures = check()
            cohort = cases()
            tick("Yerel P21 yükleniyor")
            tok = load_selected()
            rows = []
            for c in cohort:
                tick(c["sentence_id"] + " · " + c["surface"] + " " + c["predicate"])
                rows.append(evaluate(tok, c))
            counts = summarize(rows)
            state = "COMPLETE" if counts["guards_passed"] else "GUARD_FAILED"
            if verify() != prep:
                raise ValueError("Kaynaklar koşu sırasında değişti")
            report = render(rows, counts)
            result = dict(state=state, run=str(out), counts=counts, synthetic_checks=fixtures,
                          modified_p21_scores=0, new_a2_acceptances=0)
            atomic_json(out / "evidence.json", rows)
            atomic_json(out / "result.json", result)
            (out / "SONUC.md").write_text(report, encoding="utf8")
            atomic_json(out / "receipt.json", {"preparation_sha256": prep, "outputs_sha256":{
                k:digest(out / k) for k in ("result.json","evidence.json","SONUC.md")}})
            atomic_json(BASE / "result.json", result)
            (BASE / "SONUC.md").write_text(report, encoding="utf8")
            if counts["guards_passed"]:
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out)+"\n", encoding="utf8")
            tick(state, state)
            return 0 if counts["guards_passed"] else 1
        except (Exception, KeyboardInterrupt) as exc:
            traceback.print_exc(file=log)
            error = str(exc) or type(exc).__name__
            for folder in (out, BASE):
                atomic_json(folder / "result.json", dict(state="FAILED", run=str(out), error=error))
                (folder / "SONUC.md").write_text("# P174 durdu\n\n" + error + "\n", encoding="utf8")
            tick(error, "FAILED")
            return 1


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P174 zaten çalışıyor.", BASE / "status.json")
            return 2
        complete = BASE / "LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip())
            receipt = read_json(out / "receipt.json")
            verify_files(out, receipt["outputs_sha256"])
            if receipt["preparation_sha256"] != verify() or read_json(out / "result.json")["state"] != "COMPLETE":
                raise ValueError("Tamamlanmış koşunun makbuzu uyuşmuyor")
            print("P174 tamamlanmış.", out / "SONUC.md")
            return 0
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out)+"\n", encoding="utf8")
        print("Günlük:", out / "run.log", flush=True)
        return run(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        verify()
        print(f"{len(cases())} kayıt eşlendi. {len(check())} sentetik kontrol geçti. P21 kilidi doğrulandı.")
    else:
        sys.exit(launch())
