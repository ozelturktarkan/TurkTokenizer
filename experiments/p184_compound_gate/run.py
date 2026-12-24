import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.model import BASE
from experiments.p184_compound_gate.pilot import execute
from stable_p21 import ROOT, digest, verify_lock


OUTPUTS = ("gate.json", "train-pairs.json", "inceleme-214.json", "dev-acilanlar.json", "result.json", "SONUC.md")


def verify():
    verify_lock()
    manifest = BASE/"preparation.json"
    for name, sha in read(manifest)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P184 girdi özeti uyuşmuyor " + name)
    return digest(manifest)


def report(r):
    c = r["cohorts"]
    lines = ["# P184 · Tamlama kanıtıyla A2 kabulü", "",
             f"P181D’nin sabit A3 yolu ile destekli 118 iyelik adayından **{c['supported_poss']['opened']}** "
             f"tanesi beklenen fiziksel ek ID’siyle yayımlandı. 53 şüpheli yolun **{c['suspect']['opened']}** tanesi açıldı.",
             "", "| P183 bağlamsal incelemesi | Kayıt | Kapı öncesi kanıt | A2 kabulü |",
             "|---|---:|---:|---:|"]
    for name, title in (("supported_poss", "Destekli iyelik"), ("suspect", "Şüpheli tam yol"),
                        ("open_reading", "Tam yol açık"), ("supported_acc", "Destekli belirtme")):
        group = c[name]
        lines.append(f"| {title} | {group['total']} | {group['evidence']} | {group['opened']} |")
    suspect = c["suspect"]["by_side"]
    lines += ["", f"Şüpheli iyelikte {suspect['POSS']['opened']}/46, şüpheli belirtmede {suspect['ACC']['opened']}/7 kabul.",
              "Bu 214 konumun özgün referansı P181D’nin seçtiği yolla eşleşir. Şüpheli bir yol açılırsa resmi sayımda "
              "doğru kabul olarak görünür. P183 sütunları ajanın bağlamsal okumasını kullanır.",
              "", "| Tüm DEV | Sözcük | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji¹ |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, counts in {**r["source"], "Fark": r["delta"]}.items():
        lines.append("| "+arm+" | "+" | ".join(str(counts[k]) for k in
                     ("words", "correct", "wrong", "unknown", "bpe", "split", "partial_morph"))+" |")
    lines += ["", "¹ Bölünmüş sözcüklerin içinde sayılır.", "",
              "| Önceki ret / kanıt | CALIB doğru | Uyuşmaz | Belirsiz | Hizasız | Etkin | DEV biriminde ham kanıt |",
              "|---|---:|---:|---:|---:|---|---:|"]
    for key, cnt in r["calibration"].items():
        cols = [cnt.get(k, 0) for k in ("correct", "wrong", "unknown", "unaligned")]
        lines.append("| "+key+" | "+" | ".join(map(str, cols))+" | "+
                     ("Evet" if key in r["enabled"] else "Hayır")+f" | {r['evidence_by_bucket'].get(key, 0)} |")
    verdict = "karşılandı" if r["pilot_criterion_met"] else "karşılanmadı"
    lines.extend(["", f"Pilot ölçütü **{verdict}**. En az bir destekli iyelik kazanımı, tüm DEV’de doğru kabul artışı, "
                  "şüpheli veya açık yollarda sıfır açılış ve uyuşmaz, belirsiz veya kısmi kabulde sıfır artış arandı.",
                  f"Canlı giriş ve geri çözüm {r['live_checks']} ayrı cümle-konum çiftinde denetlendi. "
                  "Bu ölçüm tekrar kullanılan DEV üzerindedir. P21 üretim seçimi sürüyor."])
    return "\n".join(lines)+"\n"


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("Bir P184 koşusu zaten sürüyor.")
            return 2
        complete = BASE/"LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE/"runs").resolve():
                raise ValueError("Geçersiz P184 koşu konumu")
            receipt = read(out/"receipt.json")
            if verify() != receipt["preparation"] or any(digest(out/k) != receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("P184 tamamlanmış koşu makbuzu uyuşmuyor")
            print("Tamamlanan sonuç", out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n", encoding="utf8")
        with (out/"run.log").open("w", encoding="utf8") as log, redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log)):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (out, BASE):
                    publish_status(folder/"status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P21 kilidi, P181D ve P183 kayıtları")
                prep = verify()
                result = execute(out, tick)
                if verify() != prep:
                    raise ValueError("P184 girdileri koşu sırasında değişti")
                for folder in (out, BASE):
                    atomic_json(folder/"result.json", result)
                    (folder/"SONUC.md").write_text(report(result), encoding="utf8")
                atomic_json(out/"receipt.json", dict(preparation=prep, outputs={k: digest(out/k) for k in OUTPUTS}))
                complete.write_text(str(out)+"\n", encoding="utf8")
                tick("P184 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        from experiments.p184_compound_gate.checks import check
        verify()
        check()
    else:
        sys.exit(launch())
