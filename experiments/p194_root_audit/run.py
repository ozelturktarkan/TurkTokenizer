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
from experiments.p194_root_audit.checks import check
from experiments.p194_root_audit.pilot import P185_RUN, P193, BASE, execute, read
from stable_p21 import ROOT, VERSION, digest

OUTPUTS = ("train-decisions.json","documents.json","p193-decisions.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P194 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    if digest(P193/"changes.json") != read(P193/"receipt.json")["outputs"]["changes.json"]:
        raise ValueError("P193 değişim makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    outcome="desteklendi" if r["supported"] else "ölçütü karşılamadı"
    lines=["# P194 · Rakip kök denetimi","",
           f"Kalbur sözlük kuralı ayrı TRAIN belgelerinde {outcome}.",
           "Ölçülen değer, P185’e göre doğru kök seçimindeki değişimdir. A2 kabulü ve yayımlanan ID bu pilotta ölçülmez.",
           "", "| Veri | Tanık | Konum | Puanlanabilir | P185 doğru | Tanıkla doğru | Düzeltti | Bozdu | Net | Farklı köke geçti | Çekimser | Kazanç kök / belge |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    groups=[("IMST TRAIN",r["primary"]),("Belge A",r["halves"]["A"]),("Belge B",r["halves"]["B"]),
            ("Hazır kayıtta bulunmayan yazım",r["unlisted"]),("P185 yumuşak BPE retleri",r["soft_rejects"]),
            ("P193 arşivi · rakip kök",r["archived"]),("P193 arşivi · aynı kök",r["same_root"])]
    labels={"dictionary":"Kök ve ek sözlüğü","listed":"Tam yazım kaydı"}
    for name,arms in groups:
        for method,s in arms.items():
            c,reasons=s["counts"],s["reasons"]
            nums=[c.get(k,0) for k in ("positions","scored","baseline_correct","after_correct","fixed","lost","net")]
            switched=reasons.get("switch",0)
            abstained=c.get("positions",0)-switched-reasons.get("supports_baseline",0)
            lines.append("| "+name+" | "+labels[method]+" | "+" | ".join(map(str,nums+[switched,abstained]))+
                         f" | {s['gain_roots']} / {s['gain_docs']} |")
    lines+=["","## Çekimserlik ve kapsam","",
            "| TRAIN tanığı | Tabanı destekledi | Kanıt yok | Birden çok kök | Aday dışı | Puanlanamayan referans |",
            "|---|---:|---:|---:|---:|---:|"]
    for method,s in r["primary"].items():
        vals=[s["reasons"].get(k,0) for k in ("supports_baseline","no_evidence","ambiguous","outside_candidates")]
        lines.append("| "+labels[method]+" | "+" | ".join(map(str,vals+[s["counts"].get("unscored",0)]))+" |")
    lines+=["",f"Arşivde aynı köklü {r['same_controls']} konumun tamamında tanık çekimser kaldı. "
            "31 rakip kök konumu tekrar incelenmiş DEV tanısıdır. İki tablonun paydaları birleştirilmez.",
            "", "TRAIN’de özgün UD lemmasıyla kodlanabilir yerel aday kök bire bir örtüştüğünde doğru/yanlış sayıldı. "
            "Kalbur hazır kayıtlarının yüzey kapsamı ayrıca gösterildi. Her iki TRAIN yarısında ve hazır kayıtsız "
            "yazımlarda pozitif net kazanç ve en az iki farklı kökte düzeltme arandı. "
            "Bu sonuç önceki pilotlarda kullanılmış olabilen TRAIN kaynaklarında tanısal ölçümdür.",
            "", "train-decisions.json ve p193-decisions.json her konumda dış kökleri, seçimi, gerekçeyi ve özgün referansı içerir."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P194 zaten çalışıyor.")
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
                tick("P21 kilidi, P185 ve P193 makbuzları, Kalbur dosyaları")
                prep = verify()
                r = execute(out, tick)
                if prep != verify():
                    raise ValueError("P194 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P194 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P194 durdu\n\n" + failure + "\n", encoding="utf8")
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
