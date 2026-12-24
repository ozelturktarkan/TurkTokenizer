"""Yerel P490 koşusu. BASLAT.cmd ile proje kökünden başlatılır."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
import sys
import traceback

from .hazirla import HERE, ROOT, read, require, digest, A1, SPLIT
from .dosya import atomic, save, progress

OUTPUTS = ('izler.jsonl', 'birimler.jsonl', 'ek_train.json', 'varlik.tsv', 'adresler.tsv', 'diger_bicimler.tsv', 'ek_train.tsv', 'koruma.tsv', 'yan_etkiler.tsv', 'inceleme.tsv', 'kaynak_kontrol.tsv', 'acik.tsv', 'coklu.tsv', 'rakipler.tsv', 'karsilastirma.json', 'kontroller.json', 'result.json', 'SONUC.md')


def stamp():
    return datetime.now(timezone.utc)


def checkpoint(out, tag, tick, lock_data, prep):
    marker=out/"tarama.json"
    trace=out/"izler.jsonl"
    if marker.exists():
        info=read(marker)
        require(info["preparation"]==tag and digest(trace)==info["trace_sha256"]
                and digest(out/"birimler.jsonl")==info["control_sha256"] and digest(out/"ek_train.json")==info["external_sha256"] and len(info["checks"])==prep["inventory"]["checks"],"Tarama kaydı")
        tick("Kayıtlı sözcük izlerinden rapora devam ediliyor")
    else:
        from .kontrol import tests
        from .izler import scan
        tick("Varlık, hareket, yönelme ve karşı örnekler")
        checks=tests()
        require(len(checks)==prep["inventory"]["checks"],"Sınama sayısı")
        tick(f"{len(checks)} sınama geçti. P466–P474 birimleri ve diğer TRAIN belgeleri")
        scan(out,lock_data,tick)
        info=dict(preparation=tag,checks=checks,external_sha256=digest(out/"ek_train.json"),trace_sha256=digest(trace),control_sha256=digest(out/"birimler.jsonl"))
        save(marker,info)
    return info["checks"]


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
    require(prep["a1_contract_id"] == A1 and prep["phase"] == "P490", "Hazırlık kimliği")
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
            print("P490 zaten çalışıyor.")
            return 2
        manifest = HERE / "preparation.json"
        tag = digest(manifest)
        out = open_run(tag)
        print("Günlük", out / "run.log")
        with ((out / "run.log").open("a", encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print("P490 ·", phase, flush=True)
                status = dict(phase="P490", state=state, experiment_started=True, message=phase, run=f"runs/{out.name}",
                              preparation=tag, updated_utc=stamp().isoformat())
                progress(out, HERE, status)

            try:
                tick("P21 kilidi, P466–P489 kayıtları")
                prep = read(manifest)
                verify(prep)
                require(tag == digest(manifest), "Hazırlık değişti")
                receipt = out / "receipt.json"
                if not receipt.exists():
                    from stable_p21 import verify_lock
                    lock_data = verify_lock()
                    require(lock_data["a1_contract_id"] == A1, "Kararlı sürüm")
                    from .olcum import summarize
                    from .rapor import report
                    checks = checkpoint(out,tag,tick,lock_data,prep)
                    tick("İzler kapandı · 7 adres, 218 soru ve 122 kaynak kontrolü")
                    summary = summarize(out, checks)
                    save(out / "result.json", summary)
                    atomic(out / "SONUC.md", report(summary))
                    verify(read(manifest))
                    require(tag == digest(manifest), "Hazırlık değişti")
                    save(receipt, dict(phase="P490", preparation=tag, a1_contract_id=A1,
                            split=SPLIT, agent_draft=True, sealed_test_used=False,
                            applied=False, production_changed=False, training_applied=False, calibration_applied=False,
                            source_run=prep["source_run"], checkpoint=digest(out/"tarama.json"), split_counts=summary["totals"],
                            finished_utc=stamp().isoformat(), checks=len(checks),
                            outputs={n: digest(out / n) for n in OUTPUTS}))
                else:
                    tick("Kayıtlı sonuç doğrulanıyor")
                done = read(receipt)
                require(done["preparation"] == tag and done["outputs"] ==
                        {n: digest(out / n) for n in OUTPUTS}, "Koşu makbuzu")
                from .kosu_denetimi import audit
                audit(out)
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
