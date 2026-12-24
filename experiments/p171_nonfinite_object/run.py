"""Offline runner. --check verifies inputs and exercises fixtures only."""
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
from experiments.p170_local_genitive.run import verify as verify_parent
from experiments.p171_nonfinite_object.pilot import BASE, P170, ROOT, evaluate, read_json, render
from stable_p21 import digest


def verify():
    prep = BASE / "preparation-receipt.json"
    for name, expected in read_json(prep)["sources_sha256"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("Kaynak özeti değişmiş: " + name)
    parent = verify_parent()
    receipt = read_json(P170 / "receipt.json")
    for name, expected in receipt["outputs_sha256"].items():
        if digest(P170 / name) != expected:
            raise ValueError("P170 koşu kaydı değişmiş: " + name)
    if (parent != read_json(P170 / "protection.json") or read_json(P170 / "result.json")["state"] != "COMPLETE"
            or parent["preparation_sha256"] != receipt["preparation_sha256"]):
        raise ValueError("P170 koruma kaydı uyuşmuyor")
    return {"p170": parent, "preparation_sha256": digest(prep), "model_calls": 0, "score_updates": 0}


def launch():
    # Windows releases the byte lock on process exit, including interrupted launches.
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P171 zaten çalışıyor. status.json dosyasına bak.")
            return 2
        if (BASE / "LATEST_COMPLETE.txt").exists():
            print("P171 tamamlanmış. Sonuç:", BASE / "SONUC.md")
            return 0
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Günlük:", out / "run.log")
        start = time.monotonic()
        with (out / "run.log").open("w", encoding="utf8") as log:
            def tick(phase, state="RUNNING"):
                info = {"state": state, "phase": phase, "run": str(out),
                        "updated_utc": datetime.now(timezone.utc).isoformat(),
                        "elapsed_seconds": round(time.monotonic() - start, 3)}
                for folder in (out, BASE):
                    publish_status(folder / "status.json", info, print)
                print(json.dumps(info, ensure_ascii=False), file=log, flush=True)
                print(phase, flush=True)

            try:
                tick("verify_frozen_sources")
                protection = verify()
                stats, rows = evaluate(tick)
                tick("write_evidence")
                suspect = []
                with (out / "pairs.jsonl").open("w", encoding="utf8") as evidence:
                    for role, entries in rows.items():
                        for entry in entries:
                            item = {"split": role, **entry}
                            evidence.write(json.dumps(item, ensure_ascii=False) + "\n")
                            if entry["group"] == "suspect":
                                suspect.append(item)
                atomic_json(out / "suspect-references.json", suspect)
                if verify() != protection:
                    raise ValueError("Korunan kayıtlar koşu sırasında değişti")
                result = {"state": "COMPLETE", "run": str(out), "roles": stats, "protection": protection,
                          "elapsed_seconds": round(time.monotonic() - start, 3)}
                report = render(stats, rows)
                atomic_json(out / "result.json", result)
                (out / "SONUC.md").write_text(report, encoding="utf8")
                names = ("result.json", "SONUC.md", "pairs.jsonl", "suspect-references.json")
                atomic_json(out / "receipt.json", {"outputs_sha256": {k: digest(out / k) for k in names},
                            "preparation_sha256": protection["preparation_sha256"]})
                atomic_json(BASE / "result.json", result)
                (BASE / "SONUC.md").write_text(report, encoding="utf8")
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
                tick("finished", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as exc:
                traceback.print_exc(file=log)
                error = str(exc) or type(exc).__name__
                print(error)
                for folder in (out, BASE):
                    atomic_json(folder / "result.json", {"state": "FAILED", "run": str(out), "error": error})
                    (folder / "SONUC.md").write_text("# P171\n\n" + error + "\n", encoding="utf8")
                tick("stopped", "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        from experiments.p171_nonfinite_object.check_contract import check
        check()
        print("Sentetik kontroller geçti. P21 kilitli dosya sayısı:", verify()["p170"]["P21_locked_files"])
    else:
        sys.exit(launch())
