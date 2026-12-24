"""Yerel P421 koşusu. BASLAT.cmd ile proje kökünden başlatılır."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import json
import msvcrt
from pathlib import Path
import sys
import traceback

from .hazirla import HERE, ROOT, read, require, digest, A1, SPLIT

OUTPUTS = ("baglar.jsonl", "hedefler.json", "result.json", "SONUC.md")


def stamp():
    return datetime.now(timezone.utc)


def atomic(path, value):
    temp = path.with_name(path.name + ".tmp")
    temp.write_bytes(value.encode("utf8"))
    temp.replace(path)


def save(path, obj):
    atomic(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


class Tee:
    def __init__(self, output, log):
        self.output, self.log = output, log

    def write(self, value):
        self.log.write(value)
        self.output.write(value)
        return len(value)

    def flush(self):
        self.output.flush()
        self.log.flush()


def verify(prep):
    require(prep["a1_contract_id"] == A1 and prep["phase"] == "P421", "Hazırlık kimliği")
    for section in ("sources", "package"):
        for name, expected in prep[section].items():
            path = (ROOT / name).resolve()
            require(path.is_relative_to(ROOT) and path.is_file() and digest(path) == expected, name)


def open_run(tag):
    marker = HERE / "LATEST_RUN.txt"
    if marker.exists():
        name = marker.read_text(encoding="utf8").strip()
        out = (HERE / "runs" / name).resolve()
        require(out.parent == HERE / "runs", "Koşu yolu")
        if read(out / "run.json")["preparation"] == tag:
            return out
    out = HERE / "runs" / stamp().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out / "run.json", dict(preparation=tag))
    atomic(marker, out.name + "\n")
    return out


def launch():
    with (HERE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P421 zaten çalışıyor.")
            return 2
        manifest = HERE / "preparation.json"
        tag = digest(manifest)
        out = open_run(tag)
        print("Günlük", out / "run.log")
        with ((out / "run.log").open("a", encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print("P421 ·", phase, flush=True)
                status = dict(phase="P421", state=state, experiment_started=True, message=phase, run=f"runs/{out.name}",
                              preparation=tag, updated_utc=stamp().isoformat())
                for dest in (out, HERE):
                    save(dest / "status.json", status)

            try:
                tick("P21 kilidi ve P416–P420 kayıtları")
                verify(read(manifest))
                receipt = out / "receipt.json"
                if not receipt.exists():
                    from stable_p21 import verify_lock
                    lock_data = verify_lock()
                    require(lock_data["a1_contract_id"] == A1, "Kararlı sürüm")
                    from .kontrol import tests
                    from .zincir import predict
                    from .karsilastir import compare, summarize
                    from .rapor import report
                    tick("Aday eksikliği, kapsam ve yanlış askıya alma sayımı")
                    checks = tests()
                    tick(f"{len(checks)} sınama geçti. Dört metin · P419, T, K ve TK")
                    predict(out / "baglar.jsonl", lock_data, tick)
                    tick("Dört beklenen ilişki ve bir yanıltıcı ilişki")
                    rows, edges = compare(out / "baglar.jsonl")
                    summary = summarize(rows, edges, checks)
                    save(out / "hedefler.json", rows)
                    save(out / "result.json", summary)
                    atomic(out / "SONUC.md", report(summary, rows))
                    verify(read(manifest))
                    require(tag == digest(manifest), "Hazırlık değişti")
                    save(receipt, dict(phase="P421", preparation=tag, a1_contract_id=A1,
                            split=SPLIT, agent_draft=True, sealed_test_used=False,
                            applied=False, production_changed=False, training_applied=False,
                            source_run=read(manifest)["source_run"], modes=list(summary["modes"]),
                            finished_utc=stamp().isoformat(), checks=len(checks),
                            outputs={n: digest(out / n) for n in OUTPUTS}))
                else:
                    tick("Kayıtlı sonuç doğrulanıyor")
                done = read(receipt)
                require(done["preparation"] == tag and done["outputs"] ==
                        {n: digest(out / n) for n in OUTPUTS}, "Koşu makbuzu")
                report_text = (out / "SONUC.md").read_text(encoding="utf8")
                for name in (*OUTPUTS, "receipt.json"):
                    report_text = report_text.replace(f"]({name})", f"](runs/{out.name}/{name})")
                atomic(HERE / "SONUC.md", report_text)
                atomic(HERE / "LATEST_COMPLETE.txt", out.name + "\n")
                tick("Tamamlandı · SONUC.md", "COMPLETE")
                print(report_text.split("##")[0], flush=True)
                return 0
            except Exception as exc:
                traceback.print_exc()
                tick(str(exc), "FAILED")
                return 1


if __name__ == "__main__":
    sys.exit(launch())
