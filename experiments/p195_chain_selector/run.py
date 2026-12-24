import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p185_plural_owner.run import verify as verify_parent
from experiments.p195_chain_selector.checks import check
from experiments.p195_chain_selector.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("calibration.json","gate.json","changes.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P195 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    train_receipt = read(model.TRAIN_TABLE.parent/"receipt.json")
    if (digest(model.TRAIN_TABLE) != train_receipt["outputs"]["structure.json"] or
            digest(model.structural.BASE/"preparation.json") != train_receipt["preparation"]):
        raise ValueError("Bağlam tablosu P193 TRAIN makbuzuyla uyuşmuyor")
    return digest(manifest)


def report(r):
    lines = ["# P195 · Aynı kökte rakip ek zincirleri", "",
             "Pilot ölçütü "+("geçti." if r["passed"] else "karşılanmadı."), "",
             "| Sürüm | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, c in r["counts"].items():
        lines.append("| "+arm+" | "+" | ".join(str(c.get(k,0)) for k in
                     ("words","correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    lines += ["","| A3 kararı | Kapsam | Düzeltti | Bozdu | İkisi de uyuşmadı | Çözümsüz | Yeni doğru | Yeni yanlış | Belirsiz/hizasız kabul |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for channel,m in r["channels"].items():
        label = "Ek zinciri değişti" if channel == "switch" else "Eski yol korundu"
        nums = [m.get(k,0) for k in ("eligible","fixed","lost","other","unresolved","opened_correct","opened_wrong")]
        nums.append(m.get("opened_unknown",0)+m.get("opened_unaligned",0))
        lines.append("| "+label+" | "+" | ".join(map(str,nums))+" |")
    lines += ["",f"Korunan P185 kazanım ve veto sayısı {r['controls']}. Güvenli doğru açılışlar "
              f"{r['correct_roots']} köke ve {r['correct_docs']} belgeye yayılıyor.",
              "Kapsam ve güvenlik ölçütü "+("geçti." if r["safe_coverage"] else "karşılanmadı."),
              "A3 net seçim kazancı ve en az bir yayımlanmış doğru zincir değişimi ölçütü "
              +("geçti." if r["a3_gain"] else "karşılanmadı."),
              "", "## Yeni A2'nin kalibrasyonu", "",
              "| Kanal | Uyum belgeleri | Uyum (doğru / yanlış / belirsiz) | Eşik belgeleri | Eşik (doğru / yanlış / belirsiz) | Eşik | Kabul tanığı |",
              "|---|---:|---|---:|---|---|---:|"]
    for channel,c in r["calibration"].items():
        def totals(k):
            return " / ".join(str(c[k].get(t,0)) for t in ("correct","wrong","unknown"))
        cut = str(c["cut"]) if c["cut"] is not None else "kapalı"
        label = "Değişti" if channel == "switch" else "Korundu"
        lines.append(f"| {label} | {c['fit_docs']} | {totals('fit')} | {c['threshold_docs']} | "
                     f"{totals('threshold')} | {cut} | {c['threshold_accepts']} |")
    lines += ["","DEV daha önce geliştirmede kullanılmıştır. Doğru ve uyuşmaz sayıları özgün tam yol referansına göredir. "
              "Kapsamdaki A1 eksikleri, A3 hataları ve A2 retleri result.json içinde ayrı sayılır. "
              "Değişen yollar, cümleleri ve yayımlanan fiziksel ID’ler changes.json içindedir."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P195 zaten çalışıyor.")
            return 2
        complete = BASE / "LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE / "runs").resolve():
                raise ValueError("Geçersiz koşu konumu")
            receipt = read(out / "receipt.json")
            if receipt["preparation"] != verify() or any(digest(out / k) != receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("Tamamlanmış koşunun makbuzu uyuşmuyor")
            print(out / "SONUC.md")
            return 0
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Günlük", out / "run.log", flush=True)
        with ((out / "run.log").open("w", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout, log)),
              redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (BASE, out):
                    publish_status(folder / "status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P21 kilidi, P185 makbuzu ve sabit veri bölümleri")
                prep = verify()
                r = execute(out, tick)
                if prep != verify():
                    raise ValueError("P195 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P195 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P195 durdu\n\n" + failure + "\n", encoding="utf8")
                tick(failure, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        verify()
        check()
    else:
        sys.exit(launch())
