import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee, read
from experiments.p175_bound_genitive.checks import check
from experiments.p175_bound_genitive.model import BASE, ROOT
from experiments.p175_bound_genitive.pilot import FOCUS, MANDATORY, REVIEW, execute
from stable_p21 import digest, verify_lock

PREP = BASE/"preparation-receipt.json"


def verify_files(folder, hashes):
    for name, expected in hashes.items():
        if digest(folder/name) != expected:
            raise ValueError("Dosya doğrulanamadı " + str(folder/name))


def verify():
    verify_lock()
    verify_files(ROOT, read(PREP)["sources_sha256"])
    review = read(REVIEW)
    ids = [r["id"] for r in review["rows"]]
    if len(ids) != 10 or len(set(ids)) != 10 or not (MANDATORY | {FOCUS}) <= set(ids):
        raise ValueError("P174 hedefleri uyuşmuyor")
    check()
    return digest(PREP)


def render(result, rows):
    focus, = [r for r in rows if r["id"] == FOCUS]
    selected = "belirtme" if result["focus_acc"] else "başka yol"
    lines = ["# P175 · Başka bir isme bağlanan tamlayan", "",
             f"**Gideni** için A3 seçimi **{selected}**, A2 sonrasında çıktı **{focus['new_route']}**. "
             f"Birinci ve ikinci adayın puan farkı {focus['margin']:.6f}.",
             "", "| TRAIN kaydı | Sözcük | P21 → P175 çıktısı | Aday puanları ve eski kabul korundu |",
             "|---|---|---|---|"]
    for row in rows:
        lines.append(f"| {row['id']} | {row['word']} | {row['old_route']} → {row['new_route']} | "
                     f"{'evet' if row['preserved'] else 'hayır'} |")
    lines.extend(["", "Şirketin çalışanı ve cadı kazanı dahil dokuz kontrol eski tam yol, puan, kabul ve sözcük ID’leriyle denetlendi. "
                  "Şüpheli referanslar yalnız değişmezlik kontrolüne girdi.", "",
                  "| Ölçüm | CALIB | Tekrar kullanılan DEV |","|---|---:|---:|"])
    for metric, label in (("changed_scores","Değişen puan dizisi"),("selection_losses","Kaybedilen doğru seçim"),
                          ("gained_correct_accepts","Kazanılan doğru kabul"),("lost_correct_accepts","Kaybedilen doğru kabul"),
                          ("added_wrong_accepts","Eklenen yanlış kabul")):
        lines.append(f"| {label} | {result['calib'][metric]} | {result['dev'][metric]} |")
    for role, s in result["calibration_support"].items():
        lines.append(f"\nA2 {role} bölümünde {s['units']} birimin {s['changed']} tanesinde puan değişti. "
                     f"Bunların {s['eligible_changed']} tanesi etiketli ve kabule uygundu.")
    if any(not s["eligible_changed"] for s in result["calibration_support"].values()):
        lines.append("\nDeğişen puanlar için doğrudan kalibrasyon desteği eksik. Odakta alınan A2 kararı tekil bir gözlemdir.")
    lines.extend(["", f"Pilot değerlendirmesi **{result['verdict']}**. Süre {result['elapsed_seconds']:.1f} saniye.",
                  "Ayrıntılar train-evidence.json, activations.json, regressions.json ve result.json dosyalarında."])
    return "\n".join(lines)+"\n"


def run(out):
    start = time.monotonic()
    with (out/"run.log").open("w",encoding="utf8") as log, redirect_stdout(Tee(sys.stdout,log)), redirect_stderr(Tee(sys.stderr,log)):
        def tick(phase, state="RUNNING", **details):
            status = dict(state=state, phase=phase, run=str(out), updated_utc=datetime.now(timezone.utc).isoformat(),
                          elapsed_seconds=round(time.monotonic()-start,3), **details)
            for folder in (out,BASE):
                publish_status(folder/"status.json",status,print)
            print(phase, details or "",flush=True)
        try:
            tick("P21 ve pilot kaynakları doğrulanıyor")
            preparation = verify()
            result = execute(out,tick)
            if verify() != preparation:
                raise ValueError("Kaynaklar koşu sırasında değişti")
            safe = all(result["all_controls"].values())
            losses = any(result[s][m] for s in ("dev","calib")
                         for m in ("selection_losses","lost_correct_accepts","added_wrong_accepts"))
            if not safe or losses:
                verdict = "GERİLEME İNCELEMESİ"
            elif not result["focus_acc"]:
                verdict = "HEDEF DÜZELMEDİ"
            elif result["focus_route"] != "MORPH":
                verdict = "A3 DÜZELTTİ · A2 ÇEKİMSER"
            else:
                verdict = "HEDEF SEÇİLDİ VE KABUL EDİLDİ"
            result.update(state="COMPLETE", verdict=verdict, elapsed_seconds=time.monotonic()-start,run=str(out))
            report = render(result,read(out/"train-evidence.json"))
            for folder in (out,BASE):
                atomic_json(folder/"result.json",result)
                (folder/"SONUC.md").write_text(report,encoding="utf8")
            outputs = ("result.json","SONUC.md","train-evidence.json","activations.json","regressions.json","admission-model.json")
            atomic_json(out/"receipt.json",dict(preparation_sha256=preparation,outputs_sha256={n:digest(out/n) for n in outputs}))
            (BASE/"LATEST_COMPLETE.txt").write_text(str(out)+"\n",encoding="utf8")
            tick(verdict, "COMPLETE")
            return 0
        except (Exception,KeyboardInterrupt) as exc:
            traceback.print_exc()
            error = str(exc) or type(exc).__name__
            for folder in (out,BASE):
                atomic_json(folder/"result.json",dict(state="FAILED",run=str(out),error=error))
                (folder/"SONUC.md").write_text("# P175 durdu\n\n"+error+"\n",encoding="utf8")
            tick(error,"FAILED")
            return 1


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P175 zaten çalışıyor.", BASE/"status.json")
            return 2
        complete = BASE/"LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip())
            receipt = read(out/"receipt.json")
            if verify() != receipt["preparation_sha256"] or read(out/"result.json")["state"] != "COMPLETE":
                raise ValueError("P175 koşu makbuzu uyuşmuyor")
            verify_files(out,receipt["outputs_sha256"])
            print("Tamamlanan koşu", out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n",encoding="utf8")
        print("Günlük",out/"run.log",flush=True)
        return run(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    if parser.parse_args().check:
        verify()
        print("P175 hazır. P21, kaynaklar ve sentetik puan kontrolleri doğrulandı.")
    else:
        sys.exit(launch())
