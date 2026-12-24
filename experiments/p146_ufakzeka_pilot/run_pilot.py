"""P146: execute the frozen P145 protocol for all three preregistered seeds."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
P145 = BASE.parent / "p145_ufakzeka"
PROJECT = BASE.parents[1]
SEEDS = (145, 146, 147)
RUN_NAMES = {seed: f"p146-pilot-{seed}-20261126" for seed in SEEDS}


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, value):
    with path.open("x", encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def main():
    sys.path[:0] = [str(P145), str(PROJECT)]
    from train import verify_inputs
    from stable_p21 import verify_lock
    lock, model, data = verify_inputs()
    protocol = json.loads((P145 / "protocol.json").read_text(encoding="utf8"))
    assert protocol["training"]["seeds"] == list(SEEDS)
    assert protocol["training"]["pilot_steps"] == 128
    for run_name in RUN_NAMES.values():
        assert not (P145 / "runs" / run_name).exists(), run_name
    prereg = {
        "experiment": "P146", "status": "PREREGISTERED_BEFORE_PILOT", "seeds": list(SEEDS),
        "steps_per_arm": 128, "arms": ["C0", "C1", "C2", "C3"],
        "total_training_runs": 12, "total_optimizer_steps": 1536,
        "run_names": RUN_NAMES, "model_revision": model["revision"],
        "p21_verified_files": len(lock["files_sha256"]), "a1_contract_id": lock["a1_contract_id"],
        "source_sha256": {str(p.relative_to(PROJECT)): sha(p) for p in
                          [P145 / "train.py", P145 / "features.py", P145 / "p143_resolver.py",
                           P145 / "protocol.json", P145 / "data/manifest.json", P145 / "model/receipt.json"]},
        "training_data_examples": data["stats"]["train"]["examples"],
        "development_examples_per_model": data["stats"]["dev"]["examples"],
        "analysis_plan": {
            "primary": "All 112 fixed development items, greedy exact match, final step only, report every seed and arithmetic mean",
            "contrasts": ["C1-C0", "C2-C1", "C3-C2", "C2-C0", "C3-C0"],
            "diagnostics": ["owner/giver/recipient/event", "unknown and ambiguous ownership",
                            "owner-recipient confusion", "all-questions-correct context/family",
                            "removed and shuffled evidence for the SAME trained adapter",
                            "token length, training time, GPU memory"],
            "uncertainty": "Report seed ranges and paired item wins/losses. Repeated models on the same 112 items are not 336 independent examples.",
            "scope": "Agent-authored synthetic development data; shared templates and 6 lexical dev families, not independent natural-language gold",
            "resolver_baseline": "112/112 fields already available to the symbolic interpreter; C3 improvement may be record reading, not new reasoning",
            "selection": "No checkpoint, threshold, seed or arm tuning after scores; keep all raw answers"
        },
        "created_utc": datetime.now(timezone.utc).isoformat()
    }
    save(BASE / "preregister.json", prereg)
    started = time.perf_counter()
    receipts = []
    python = P145 / ".venv/Scripts/python.exe"
    with (BASE / "execution.jsonl").open("x", encoding="utf8") as ledger:
        for seed in SEEDS:
            command = [str(python), "-X", "utf8", str(P145 / "train.py"),
                       "--run-name", RUN_NAMES[seed], "--steps", "128", "--seed", str(seed)]
            t = time.perf_counter()
            print(f"START SEED {seed}", flush=True)
            with (BASE / f"seed-{seed}.log").open("x", encoding="utf8") as log:
                process = subprocess.Popen(command, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                           text=True, encoding="utf8", bufsize=1,
                                           creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
                for line in process.stdout:
                    log.write(line); log.flush()
                    if line.startswith(("C0 ", "C1 ", "C2 ", "C3 ", "COMPLETE", "Traceback")):
                        print(f"[{seed}] {line.rstrip()}", flush=True)
                code = process.wait()
            record = {"seed": seed, "returncode": code, "seconds": time.perf_counter() - t,
                      "run_name": RUN_NAMES[seed], "ended_utc": datetime.now(timezone.utc).isoformat()}
            ledger.write(json.dumps(record) + "\n"); ledger.flush()
            if code:
                raise RuntimeError(f"Seed {seed} failed; original outputs retained, no automatic rerun")
            result = json.loads((P145 / "runs" / RUN_NAMES[seed] / "summary.json").read_text(encoding="utf8"))
            assert result["status"] == "COMPLETE" and result["steps_per_arm"] == 128
            assert len(result["evaluated_ids"]) == 112 and result["p21_verified_after"]
            receipts.append(record)
            print(f"FINISHED SEED {seed}: {record['seconds']:.1f} seconds", flush=True)
    verify_inputs(); verify_lock()
    save(BASE / "execution-summary.json", {"status": "COMPLETE", "runs": receipts,
                                           "wall_seconds": time.perf_counter() - started,
                                           "p21_verified_after": True})
    print("ALL THREE SEEDS COMPLETE", flush=True)


if __name__ == "__main__":
    main()
