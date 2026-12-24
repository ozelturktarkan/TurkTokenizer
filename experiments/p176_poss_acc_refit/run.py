import argparse
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee, read
from experiments.p175_bound_genitive.run import verify_files
from experiments.p176_poss_acc_refit.checks import check
from experiments.p176_poss_acc_refit.model import BASE
from experiments.p176_poss_acc_refit.pilot import execute
from stable_p21 import ROOT, digest, verify_lock

PREP = BASE/"preparation-receipt.json"


def verify():
    verify_lock()
    verify_files(ROOT,read(PREP)["sources_sha256"])
    return digest(PREP)


def render(result):
    dev = result["dev"]
    lines = ["# P176 · İyelik ve belirtme için yeni A3 ve A2", "",
             "**"+result["verdict"]+"**", "",
             "| Aynı DEV birimleri | P21 | P176 |","|---|---:|---:|"]
    for metric,label in (("units","Tüm birimler"),("scoped","Seçicinin kapsamındaki birimler"),
                         ("ID_resolved","Tekil fiziksel referans ek ID’si olan hedefler"),
                         ("ID_unresolved","Kapsamda ID referansı çözülemeyen hedefler"),
                         ("scoped_selected_correct","Kapsamda A3 doğru tam yol"),
                         ("accepted_ID_only_correct","Doğru son ek ID’si yayımlanan hedefler"),
                         ("accepted_ID_and_path_correct","Doğru tam yol ve doğru son ek ID’si yayımlanan hedefler"),
                         ("POSS_3_SING_accepted_ID_and_path_correct","Bunlardan iyelik"),
                         ("CASE_ACC_accepted_ID_and_path_correct","Bunlardan belirtme"),
                         ("accepted_ID_mismatch","Çözülebilen hedefte yanlış son ek ID’siyle kabul"),
                         ("accepted_correct","Tüm doğru tam yol kabulleri"),("wrong","Tüm yanlış kabuller"),
                         ("unknown","Tüm referansı belirsiz kabuller")):
        lines.append(f"| {label} | {dev['P21'].get(metric,0)} | {dev['P176'].get(metric,0)} |")
    p = dev["paired"]
    lines.extend(["",f"Tam yol ve ek ID’si birlikte doğru olan kabullerde {p['IDs_gained']} kazanım ve {p['IDs_lost']} kayıp var. "
                  f"{p['new_wrong']} yeni yanlış kabul eklendi, {p['removed_wrong']} eski yanlış kabul kalktı.",
                  "",f"A2 eşiği {result['threshold']}. CALIB desteği {result['calibration_support']}.",
                  "", "A3 yalnız TRAIN’de eğitildi. Eşik ayrı CALIB belgelerinde seçildi. "
                  "DEV daha önce kullanılmış geliştirme verisidir. BPE’ye dönen sözcük doğru ek ID’si kazanımı sayılmaz.",
                  "", "Tekil referans ID, donmuş A1’in referans yoluyla uyumlu kodlanabilir fiziksel çözümlemelerinden elde edildi. "
                  "TRAIN incelemesi ajan incelemesidir. Şüpheli TRAIN örnekleri ve daha önce tasarımda kullanılan kontroller karar ölçütüne girmez.",
                  "",f"Yerel CPU süresi {result['elapsed_seconds']:.1f} saniye."])
    return "\n".join(lines)+"\n"


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P176 zaten çalışıyor.",BASE/"status.json")
            return 2
        done = BASE/"LATEST_COMPLETE.txt"
        if done.exists():
            out = Path(done.read_text(encoding="utf8").strip())
            receipt = read(out/"receipt.json")
            if receipt["preparation_sha256"] != verify():
                raise ValueError("Tamamlanan koşunun hazırlık makbuzu farklı")
            verify_files(out,receipt["outputs_sha256"])
            print("Tamamlanan koşu",out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n",encoding="utf8")
        print("Günlük",out/"run.log",flush=True)
        start = time.monotonic()
        with (out/"run.log").open("w",encoding="utf8") as log, redirect_stdout(Tee(sys.stdout,log)), redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase,state="RUNNING",**details):
                status = dict(state=state,phase=phase,run=str(out),elapsed_seconds=round(time.monotonic()-start,2),
                              updated_utc=datetime.now(timezone.utc).isoformat(),**details)
                for folder in (out,BASE):
                    publish_status(folder/"status.json",status,print)
                print(phase,details or "",flush=True)
            try:
                tick("P21 ve kaynaklar doğrulanıyor")
                prep = verify()
                check()
                result = execute(out,tick)
                if prep != verify():
                    raise ValueError("Koşu sırasında kaynak değişti")
                result.update(state="COMPLETE",run=str(out),elapsed_seconds=time.monotonic()-start)
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",result)
                    (folder/"SONUC.md").write_text(render(result),encoding="utf8")
                files = ("result.json","SONUC.md","training.json","scorer.json","admission-model.json","dev-id-decisions.json","controls.json")
                atomic_json(out/"receipt.json",dict(preparation_sha256=prep,outputs_sha256={n:digest(out/n) for n in files}))
                done.write_text(str(out)+"\n",encoding="utf8")
                tick(result["verdict"],"COMPLETE")
                return 0
            except (Exception,KeyboardInterrupt) as exc:
                traceback.print_exc()
                error = str(exc) or type(exc).__name__
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",dict(state="FAILED",run=str(out),error=error))
                    (folder/"SONUC.md").write_text("# P176 durdu\n\n"+error+"\n",encoding="utf8")
                tick(error,"FAILED")
                return 1


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check",action="store_true")
    if cli.parse_args().check:
        verify()
        check()
        print("P176 hazır. Kilit, kaynaklar, sentetik sıralama, eşik ve fiziksel ek ID denetimleri geçti.")
    else:
        sys.exit(launch())
