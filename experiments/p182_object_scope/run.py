import argparse
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
import msvcrt
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json,publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p180_bulk_admission.run import read
from experiments.p182_object_scope.model import BASE
from experiments.p182_object_scope.pilot import execute
from stable_p21 import ROOT,digest,verify_lock

OUTPUTS = ("scorer.json","admission-model.json","train-evidence.jsonl","hedefler.json",
           "degisimler.json","result.json","SONUC.md")


def verify():
    verify_lock()
    prep = BASE/"preparation.json"
    for k,v in read(prep)["inputs"].items():
        if digest(ROOT/k)!=v:
            raise ValueError("Hazırlık girdisi değişmiş "+k)
    return digest(prep)


def report(r):
    goals = [t for t in r["review"] if t["group"]=="hedef"]
    train = r["train"]["constructions"]
    lines = ["# P182 · İyelik ve belirtme", "",
             f"11 hedefte A3 doğru tam yolu {sum(t['P182']['path_ok'] for t in goals)} kez seçti. "
             f"A2 bu hedeflerin {sum(t['P182']['id_ok'] for t in goals)} tanesinde beklenen fiziksel ek ID’sini kabul etti.",
             "", "| Tüm DEV | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE |", "|---|---:|---:|---:|---:|"]
    p = r["P21"]
    lines.append(f"| Kararlı P21 | {p['correct']} | {p['mismatch']} | {p['unknown']} | {p['bpe']} |")
    for arm,c in r["source"].items():
        lines.append(f"| {arm} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} |")
    lines.extend(["","| Hedef | Grup | P181D yol / kabul edilen ID | P182 yol / kabul edilen ID | Beklenen ID |",
                  "|---|---|---|---|---:|"])
    def cell(d):
        from experiments.p182_object_scope.model import parse
        side = parse(d["key"])[2][-1][0]
        return side+" / "+(str(d["emitted_id"]) if d["accepted"] else "BPE")
    for t in r["review"]:
        lines.append(f"| {t['word']} ({t['number']}) | {t['group']} | {cell(t['P181D'])} | {cell(t['P182'])} | {t['expected_id']} |")
    c = r["selected"]
    d = r["paired"]
    lines.extend(["",f"Kapsama giren {c['scoped']} kaynak sözcüğünde {c['switched']} yol değişti. "
                  f"Referansla eşleşen A3 yolu P181D’de {c['P181D_correct']}, P182’de {c['P182_correct']}.",
                  f"Tüm DEV’de {sum(n for k,n in d.items() if k.endswith('->wrong') and not k.startswith('wrong->'))} yeni uyuşmaz kabul oluştu. "
                  f"{sum(n for k,n in d.items() if k.startswith('wrong->') and not k.endswith('->wrong'))} eski uyuşmaz kabul kalktı.",
                  "", f"TRAIN’de {train['simple_object']} yalın nesne, {train['compound_object']} bütün tamlamanın nesne olduğu iyelik ve "
                  f"{train['possessive_phrase']} diğer tanıklı iyelik kullanıldı. A2 {r['calibration']['fit_labels']} etiketli CALIB örneğinde eğitildi. "
                  f"Ayrı belgelerde seçilen eşik {r['calibration']['threshold']}.",
                  "", "Ürünleri için dilsel kontrol iyelik, özgün referans belirtme. Genel DEV sayımı özgün referansı kullanır. "
                  "13 hedefin yolu ve kabul edilen fiziksel ID’si canlı girişte doğrulandı. Sonuç tekrar kullanılmış DEV üzerinde bir regresyon ölçümüdür."])
    return "\n".join(lines)+"\n"


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P182 zaten çalışıyor.")
            return 2
        completed = BASE/"LATEST_COMPLETE.txt"
        if completed.exists():
            out = Path(completed.read_text(encoding="utf8").strip()).resolve()
            if out.parent!=(BASE/"runs").resolve():
                raise ValueError("Geçersiz koşu yolu")
            receipt = read(out/"receipt.json")
            if verify()!=receipt["preparation"] or any(digest(out/k)!=receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("Tamamlanan koşunun makbuzu farklı")
            print("Tamamlanan sonuç",out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n",encoding="utf8")
        with (out/"run.log").open("w",encoding="utf8") as log, redirect_stdout(Tee(sys.stdout,log)), redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase,state="RUNNING"):
                print(phase,flush=True)
                status = dict(state=state,phase=phase,run=str(out),updated_utc=datetime.now(timezone.utc).isoformat())
                for folder in (out,BASE):
                    publish_status(folder/"status.json",status,print)
            try:
                tick("P21 kilidi ve pilot girdileri")
                prep = verify()
                r = execute(out,tick)
                if verify()!=prep:
                    raise ValueError("Pilot sırasında girdiler değişti")
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",r)
                    (folder/"SONUC.md").write_text(report(r),encoding="utf8")
                atomic_json(out/"receipt.json",dict(preparation=prep,outputs={k:digest(out/k) for k in OUTPUTS}))
                completed.write_text(str(out)+"\n",encoding="utf8")
                tick("P182 tamamlandı","COMPLETE")
                return 0
            except (Exception,KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__,"FAILED")
                return 1


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    if parser.parse_args().check:
        from experiments.p182_object_scope.checks import check
        verify()
        check()
    else:
        sys.exit(launch())
