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
from experiments.p191_person_pair.checks import check
from experiments.p191_person_pair.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("train.json","calib.json","gate.json","focus.json","dev-changes.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P191 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    yes = lambda val: "evet" if val else "hayır"
    reg = r["regression"]
    lines = ["# P191 · Ad-soyad bağlamında kök seçimi", "",
             f"İlham Gencer için A3 doğru kökü seçti mi? {yes(r['ilham_a3'])}. A2 yayımladı mı? {yes(r['ilham_accept'])}.",
             f"Dokuz özel adda {r['correct_a3']} doğru A3 seçimi, {r['correct_accept']} doğru kabul, "
             f"{9-r['correct_accept']-r['proper_bpe']} uyuşmayan kabul ve {r['proper_bpe']} BPE var.",
             f"Dokuz cins isim ile Karanfil’de önceki yol, fiziksel ID ve kabulü korunan örnek sayısı {r['kept']}/10.",
             f"Pilot ölçütü karşılandı mı? {yes(r['pilot_criterion_met'])}.", "",
             "| TRAIN hedefi | Referans ve ID | P185 A3 ID | P191 A3 ID | Yeni A2 | Yayımlanan ID’ler |",
             "|---|---|---:|---:|---|---|"]
    for case in r["focus"]:
        a,b = case["P185"], case["P191"]
        lines.append(f"| {case['word']} · {case['id']} | {case['pos']} {case['expected_id']} | "
                     f"{a['selected_ids']} | {b['selected_ids']} | {b['reason']} | {b['ids']} |")
    lines += ["", "| A2 grubu | CALIB öğrenme | CALIB eşik | Sonuç |", "|---|---|---|---|"]
    for key, g in r["calibration"]["groups"].items():
        counts = g["counts"]
        lines.append(f"| {key} | {dict(counts['fit'])} | {dict(counts['threshold'])} | {g['reason']} |")
    lines += ["", "| DEV | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name,c in reg["source"].items():
        lines.append("| "+name+" | "+" | ".join(str(c.get(k,0)) for k in ("correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    lines += ["", f"Üç önceki kazanım ve bir veto içinde korunan karar {reg['kept']}/4. "
             f"DEV’de {r['dev_changes']} A3 değişimi ve {reg['losses'].get('correct_lost',0)} doğru kabul kaybı var. "
             f"Yeni yanlış, belirsiz veya hizasız yol yayımı {reg['losses'].get('bad_publication',0)}.",
             "", "TRAIN hedefleri geliştirme örnekleridir. DEV daha önce incelenmiştir. "
             "Cümleler ve fiziksel yollar focus.json ve dev-changes.json dosyalarında kayıtlıdır."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P191 zaten çalışıyor.")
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
                tick("P21 kilidi, P185 makbuzu ve hedef konumları")
                prep = verify()
                r = execute(out, tick)
                if prep != verify():
                    raise ValueError("P191 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P191 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P191 durdu\n\n" + failure + "\n", encoding="utf8")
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
