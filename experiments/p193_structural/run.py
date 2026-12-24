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
from experiments.p193_structural.checks import check
from experiments.p193_structural.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("structure.json","calibration.json","gates.json","changes.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P193 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    lines=["# P193 · Sözcükten bağımsız morfolojik seçim","",
           "| Kol | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for a,c in r["counts"].items():
        lines.append("| "+a+" | "+" | ".join(str(c.get(k,0)) for k in
                     ("correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    lines+=["",f"P185’in kapsam içindeki BPE sözcüklerinin dağılımı {dict(r['baseline_scope'])}.",
            f"TRAIN’de {r['training']['tokens']} konum ve {r['training']['kept_cells']} desteklenen bağlam–yol çifti.",
            f"Her iki kolda denetlenen önceki P185 kazanım ve veto sayısı {r['controls']}.",
            "","| Kol | A3 düzeltti | A3 bozdu | Yeni doğru kabul | Yeni yanlış | Belirsiz/hizasız | Doğru kök / belge | Ölçüt |",
            "|---|---:|---:|---:|---:|---:|---|---|"]
    for a,m in r["metrics"].items():
        bad=m.get("opened_unknown",0)+m.get("opened_unaligned",0)
        lines.append(f"| {a} | {m.get('fixed_choice',0)} | {m.get('lost_choice',0)} | "
                     f"{m.get('opened_correct',0)} | {m.get('opened_wrong',0)} | {bad} | "
                     f"{m['correct_roots']} / {m['correct_docs']} | {'geçti' if r['passed'][a] else 'geçmedi'} |")
    for a,cfg in r["calibration"].items():
        m=r["metrics"][a]
        lines+=["",f"## {a}","",f"CALIB öğrenme {dict(cfg['fit'])}, ayrı eşik belgeleri {dict(cfg['threshold'])}. "
                f"Öğrenilen eşik {cfg['cut']}, eşikten geçen CALIB tanığı {cfg['threshold_accepts']}.",
                f"DEV’de A3 yolu değişen {m.get('reranked',0)}, önceki şüpheli/açık okumalarda yeni kabul "
                f"{m.get('review_risk',0)}, gözlenemeyen özel ad referansında değişim {m.get('reference_name_touched',0)}.",
                "","| Son ek ailesi veya eksiz sözcük türü | Doğru | Uyuşmaz | Belirsiz/hizasız | A3 değişti, yine BPE |",
                "|---|---:|---:|---:|---:|"]
        for fam,c in sorted(r["by_family"][a].items()):
            lines.append(f"| {fam} | {c.get('correct',0)} | {c.get('wrong',0)} | "
                         f"{c.get('unknown',0)+c.get('unaligned',0)} | {c.get('reranked_bpe',0)} |")
    lines+=["","A2 kolunda P185 A3’ü sabittir. A3_A2 kolu komşu sözcüklerin olası türleriyle "
            "tam ek zincirlerini yeniden puanlar ve kendi kapısını kullanır. "
            "İki kol da yalnız P185’in yumuşak retlerine müdahale eder. "
            "Tam DEV geliştirmede kullanılmıştır. Ayrıntılı değişimler ve özgün etiketler changes.json içindedir."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P193 zaten çalışıyor.")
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
                    raise ValueError("P193 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P193 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P193 durdu\n\n" + failure + "\n", encoding="utf8")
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
