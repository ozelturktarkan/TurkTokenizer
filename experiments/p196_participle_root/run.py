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
from experiments.p196_participle_root.checks import check
from experiments.p196_participle_root.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("calibration.json","gate.json","changes.json","controls.json","targets.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P196 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    yes = lambda v: "evet" if v else "hayır"
    lines = ["# P196 · Sıfat-fiil kökü ve tam yol kabulü", "",
             "İki hedef ve gerileme ölçütü "+("geçti." if r["passed"] else "karşılanmadı."), "",
             "| Hedef | Kök doğru | Kanonik tam yol doğru | Fiziksel aday ID’leri doğru | A2 doğru yolu yayımladı | Gerekçe |",
             "|---|---|---|---|---|---|"]
    for t in r["targets"]:
        lines.append("| "+t["word"]+" | "+" | ".join(yes(t[k]) for k in
                     ("root_correct","full_correct","physical_correct","correct_accept"))+" | "+t["reason"]+" |")
    for t in r["targets"]:
        lines += ["",f"**{t['word']}** · {t['text']}",
                  f"- P185 seçimi `{t['before']}`",f"- P196 seçimi `{t['after']}`",
                  f"- Referans `{t['reference']}`",f"- Seçili fiziksel yol {t['path_ids']}, yayımlanan ID’ler {t['emitted']}."]
    lines += ["",f"Eski 261 doğru seçimin {r['preserved']} tanesi tam yol, fiziksel ID, yayımlanan ID ve kapı kararıyla korundu. "
              f"P185’in üç kazanım ve veto denetimi {r['prior_controls']}/4.",
              "", "| Sürüm | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm,c in r["counts"].items():
        lines.append("| "+arm+" | "+" | ".join(str(c.get(k,0)) for k in
                     ("words","correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    lines += ["", f"DEV’de {r['changed']} A3 değişimi, {r['risk'].get('fixed_choice',0)} tam yol düzeltmesi, "
              f"{r['risk'].get('lost_choice',0)} tam yol kaybı.",
              "", "## A2 için tam yol tanıkları", "",
              "| Bağlam / zincir / rekabet | Uyum doğru / yanlış / belirsiz | Ayrı eşik doğru / yanlış / belirsiz | Eşiği geçen belge | Etkin eşik | Durum |",
              "|---|---|---|---:|---|---|"]
    for bucket,c in r["rules"].items():
        def counts(k):
            return " / ".join(str(c[k].get(t,0)) for t in ("correct","wrong","unknown"))
        cut = c["cut"] if c["cut"] is not None else "kapalı"
        lines.append(f"| {bucket} | {counts('fit')} | {counts('held')} | {len(c['witness_docs'])} | {cut} | {c['state']} |")
    lines += ["", "no_fit_examples uyum örneği bulunmadığını, no_safe_fit_cut güvenli uyum eşiği çıkmadığını, "
              "insufficient_held_documents ayrı belgelerde yeterli tanık olmadığını, held_conflict ayrı belgelerde "
              "yanlış veya belirsiz bir tam yolun eşiği geçtiğini belirtir. below_cut seçili yolun etkin eşiğin altında kaldığını gösterir.",
              "", "Tam DEV geliştirmede kullanılmıştır. targets.json iki hedefin rakip yollarını, puanlarını ve fiziksel ID’lerini içerir."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P196 zaten çalışıyor.")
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
                    raise ValueError("P196 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P196 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P196 durdu\n\n" + failure + "\n", encoding="utf8")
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
