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
from experiments.p192_person_context.checks import check
from experiments.p192_person_context.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("calib.json","gate.json","focus.json","review-results.json","p191-sites.json","native-calib.json",
           "dev-changes.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P192 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    yes = "geçti" if r["pilot_criterion_met"] else "geçmedi"
    reg = r["regression"]
    lines = ["# P192 · Kişiye bağlanan unvan ve eylem", "",
             f"Pilot ölçütü **{yes}**. Kaynakla desteklenen 13 kişi hedefinde P185’e göre net doğru özel ad kabulü {r['net_confirmed']:+d}.",
             f"A3 doğru özel ad yolunu {r['selected_confirmed']}/13 konumda seçti. A2 doğru ID’yi "
             f"{r['published_confirmed']}/13 konumda yayımladı. Doğru seçilip yayımlanmayan {r['selected_confirmed']-r['published_confirmed']} yol var.",
             f"Dokuz cins isim ve Karanfil {r['kept']}/10. Görev, kurum ve diğer karşı örnekler {r['abstain_kept']}/7. "
             f"Hedef Sevr ve Vergi Mahkemesi {r['archive_kept']}/2. P185’in üç kazanımı ve bir vetosu {reg['kept']}/4.",
             "", "| Hedef | Kayıt | P185 A3 ID | P192 A3 ID | P192 A2 | Yayımlanan ID |",
             "|---|---|---|---|---|---|"]
    kinds = {"confirmed":"kaynakla örtüşen kişi", "disputed":"tartışmalı referans", "abstain":"karşı örnek"}
    for v in r["focus"]+r["review"]:
        a,b = v["P185"],v["P192"]
        ref = v["pos"] if "pos" in v else kinds[v["kind"]]
        lines.append(f"| {v['word']} · {ref} | {v['id']} | {a['selected_ids']} | {b['selected_ids']} "
                     f"| {b['reason']} | {b['ids']} |")
    lines += ["","| A2 bağlamı ve konumu | IMST öğrenme | Ayrı IMST eşik belgeleri | Sonuç |","|---|---|---|---|"]
    for group,data in r["calibration"]["groups"].items():
        c = data["counts"]
        lines.append(f"| {group} | {dict(c['fit'])} | {dict(c['threshold'])} | {data['reason']} |")
    lines += ["",f"Özgün CALIB’de kapsam içindeki {r['native_calib_changed']} A3 değişiminde yanlış, belirsiz "
              f"veya hizasız etiketle açılan kabul {r['native_calib_unsafe']}.",
              "", "| DEV | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,counts in reg["source"].items():
        lines.append("| "+name+" | "+" | ".join(str(counts.get(k,0)) for k in
                    ("correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    lines += ["",f"DEV’de {r['dev_changes']} A3 değişimi, {reg['losses'].get('correct_lost',0)} eski doğru kabul kaybı, "
              f"{reg['losses'].get('bad_publication',0)} yeni yanlış veya doğrulanamayan yol yayımı ve "
              f"{reg['losses'].get('new_partial',0)} yeni kısmi morfoloji görüldü.",
              "", "TRAIN hedefleri geliştirme örnekleridir. Tartışmalı üç kaynak etiketi net kazanca girmez. "
              "Özgün CALIB ve daha önce kullanılmış DEV sonuçları regresyon denetimidir. "
              "Somut kanıt ve iki kolun fiziksel ID’leri tarihli koşu klasöründedir."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P192 zaten çalışıyor.")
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
                    raise ValueError("P192 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P192 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P192 durdu\n\n" + failure + "\n", encoding="utf8")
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
