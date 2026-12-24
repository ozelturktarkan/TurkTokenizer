"""Local CPU pilot. --check uses sealed file hashes and constructed examples."""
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
from experiments.p171_nonfinite_object.run import verify as verify_p171
from experiments.p172_talep.controls import check
from experiments.p172_talep.inputs import BASE, PRIOR, ROOT, read_json
from experiments.p172_talep.pilot import evaluate, render
from stable_p21 import digest


def verify():
    prep = BASE / "preparation-receipt.json"
    for name, expected in read_json(prep)["sources_sha256"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("Kaynak özeti farklı: " + name)
    protection = verify_p171()
    prior_result = read_json(PRIOR / "result.json")
    receipt = read_json(PRIOR / "receipt.json")
    if (prior_result["state"] != "COMPLETE" or prior_result["protection"] != protection
            or receipt["preparation_sha256"] != protection["preparation_sha256"]):
        raise ValueError("P171 koruma kaydı uyuşmuyor")
    for name, expected in receipt["outputs_sha256"].items():
        if digest(PRIOR / name) != expected:
            raise ValueError("P171 çıktısı değişmiş: " + name)
    return {"p171": protection, "preparation_sha256": digest(prep), "model_calls": 0, "score_updates": 0}


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P172 zaten çalışıyor. status.json dosyasına bak.")
            return 2
        if (BASE / "LATEST_COMPLETE.txt").exists():
            print("P172 tamamlanmış.", BASE / "SONUC.md")
            return 0
        start = time.monotonic()
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Günlük:", out / "run.log", flush=True)
        with (out / "run.log").open("w", encoding="utf8") as log:
            def tick(phase, state="RUNNING"):
                record = {"state": state, "phase": phase, "run": str(out),
                          "updated_utc": datetime.now(timezone.utc).isoformat(),
                          "elapsed_seconds": round(time.monotonic() - start, 3)}
                for folder in (out, BASE):
                    publish_status(folder / "status.json", record, print)
                print(json.dumps(record, ensure_ascii=False), file=log, flush=True)
                print(phase, flush=True)
            try:
                tick("kaynak_ve_P21_kilidi")
                protection = verify()
                fixtures = check()
                rows, report = evaluate(tick)
                tick("sonuc_yazimi")
                result = {"state": "COMPLETE", "run": str(out), **report, "fixtures": fixtures,
                          "near_controls": [r for r in rows if r["group"].startswith("near")],
                          "protection": protection, "elapsed_seconds": round(time.monotonic() - start, 3)}
                with (out / "evidence.jsonl").open("w", encoding="utf8") as f:
                    for r in rows:
                        f.write(json.dumps(r, ensure_ascii=False) + "\n")
                if verify() != protection:
                    raise ValueError("Kaynaklar koşu sırasında değişmiş")
                report_text = render(result)
                atomic_json(out / "result.json", result)
                (out / "SONUC.md").write_text(report_text, encoding="utf8")
                names = ("evidence.jsonl", "result.json", "SONUC.md")
                atomic_json(out / "receipt.json", {"outputs_sha256": {n: digest(out / n) for n in names},
                                                   "preparation_sha256": protection["preparation_sha256"]})
                atomic_json(BASE / "result.json", result)
                (BASE / "SONUC.md").write_text(report_text, encoding="utf8")
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
                tick("tamamlandi", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as exc:
                traceback.print_exc(file=log)
                error = str(exc) or type(exc).__name__
                print(error)
                for folder in (BASE, out):
                    atomic_json(folder / "result.json", {"state": "FAILED", "run": str(out), "error": error})
                    (folder / "SONUC.md").write_text("# P172\n\n" + error + "\n", encoding="utf8")
                tick("durdu", "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        protection = verify()
        print("Sentetik kontrol:", len(check()), "P21 kilitli dosya:",
              protection["p171"]["p170"]["P21_locked_files"])
    else:
        sys.exit(launch())
