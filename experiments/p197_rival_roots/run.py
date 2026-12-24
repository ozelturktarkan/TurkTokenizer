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
from experiments.p197_rival_roots.checks import check
from experiments.p197_rival_roots.pilot import P185_RUN, execute, model, read
from stable_p21 import ROOT, VERSION, digest

BASE = model.BASE
OUTPUTS = ("calibration.json","gate.json","changes.json","controls.json","targets.json","name_checks.json","result.json","SONUC.md")


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P197 girdi özeti uyuşmuyor " + name)
    selected = read(ROOT/"releases/selected.json")
    if selected["release"] != VERSION or selected["lock_sha256"] != digest(ROOT/"releases/p21-stable/lock.json"):
        raise ValueError("P21 sürümü veya kilidi farklı")
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(digest(P185_RUN/k) != sha for k,sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(manifest)


def report(r):
    lines=["# P197 · Rakip kök ve normal ek ID’leri","",
           "Pilot ölçütü "+("geçti." if r["passed"] else "karşılanmadı.")+" P185 model ölçümünün tabanıdır.",
           "", "| Kol | DEV sözcüğü | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm,c in r["counts"].items():
        lines.append("| "+arm+" | "+" | ".join(str(c.get(k,0)) for k in
                     ("words","correct","wrong","unknown","bpe","split","partial_morph"))+" |")
    labels={"participle":"Sıfat-fiil bağı","train_context":"TRAIN komşu bağlamı","both":"İkisi birlikte"}
    lines+=["","| A3 kanıtı | Değişen öneri | Doğru kök | Doğru tam yol | Doğru aday ID dizisi | Yeni doğru kabul | Yeni yanlış kabul |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for k,c in r["by_source"].items():
        lines.append("| "+labels[k]+" | "+" | ".join(str(c.get(s,0)) for s in
                     ("proposed","root_correct","full_correct","physical_correct","opened_correct","opened_wrong"))+" |")
    lines+=["","| P196 hedefi | Kök doğru | Tam yol doğru | Fiziksel yol doğru | A2 kabulü | Karar |",
            "|---|---|---|---|---|---|"]
    for t in r["targets"]:
        lines.append("| "+t["word"]+" | "+" | ".join("evet" if t[k] else "hayır" for k in
                     ("root_correct","full_correct","physical_correct","accepted"))+" | "+t["reason"]+" |")
    lines+=["",f"Tam yol ve yayım kontrolleri {r['controls']}/261. Önceki P185 korumaları {r['prior_controls']}/4. "
            f"DEV genelinde kaybedilen doğru seçim {r['risk'].get('lost_choice',0)}.",
            f"Özel ad okuması bulunan DEV birimleri {r['names'].get('candidate_name_units',0)}. "
            f"Ek Tarkan ve Hakan kontrolleri {r['name_probes']}/4.","",
            "| Kol | Morfolojik tek parça -ı | Morfolojik tek parça -i |","|---|---:|---:|"]
    for arm,c in r["regular_affixes"].items():
        lines.append(f"| {arm} | {c.get('ı',0)} | {c.get('i',0)} |")
    lines+=["",f"Sözlük {r['vocabulary']} fiziksel ID içeriyor. Ek sayıları yayımlanan parça adedidir.",
            "", "| A2 kanalı | Uyum (doğru / yanlış / belirsiz) | Ayrı eşik (doğru / yanlış / belirsiz) | Eşiği geçen belge | Durum |",
            "|---|---|---|---:|---|"]
    for k,x in r["rules"].items():
        def fmt(field):
            return " / ".join(str(x[field].get(t,0)) for t in ("correct","wrong","unknown"))
        lines.append(f"| {k} | {fmt('fit')} | {fmt('held')} | {len(x['witness_docs'])} | {x['state']} |")
    lines+=["","no_fit_examples uyum örneği bulunmadığını, unsafe_fit güvenli sınır çıkmadığını, "
            "held_conflict ayrı belgelerde hata görüldüğünü, insufficient_held_documents ayrı belge desteğinin yetersiz kaldığını gösterir.",
            "", "Bu koşu daha önce kullanılan DEV üzerinde seçiciyi ölçer. Küçük modelin öğrenme karşılaştırması sonraki aşamadır."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P197 zaten çalışıyor.")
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
                    raise ValueError("P197 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P197 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                failure = str(error) or type(error).__name__
                for folder in (BASE, out):
                    (folder/"SONUC.md").write_text("# P197 durdu\n\n" + failure + "\n", encoding="utf8")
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
