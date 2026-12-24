import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee, read
from experiments.p179_object_phrase.checks import check
from experiments.p179_object_phrase.model import BASE, ROOT
from experiments.p179_object_phrase.pilot import execute
from stable_p21 import digest, verify_lock


PREP = BASE/"preparation-receipt.json"
OUTPUTS = ("admission-model.json", "dev-id-decisions.json", "comparisons.json", "result.json", "SONUC.md")


def verify():
    verify_lock()
    for file,expected in read(PREP)["sha256"].items():
        if digest(ROOT/file) != expected:
            raise ValueError("Sabitlenen dosya farklı "+file)
    return digest(PREP)


def render(result):
    lines = ["# P179 · Tarif cümlelerinde nesnenin kapsamı", "", "**"+result["verdict"]+"**", "",
             "| İncelenen hedef | Beklenen ek ID | P21 | P178 | P179 |",
             "|---|---:|---|---|---|"]
    for field in ("focus", "compound"):
        row = result[field]
        cells = []
        for arm in ("P21","P178","P179"):
            d = row[arm]
            label = "belirtme" if '"CASE_ACC"' in d["key"] else "iyelik"
            cells.append(label+" / "+(str(d["emitted_id"]) if d["accepted"] else "BPE"))
        lines.append(f"| {row['raw']} · {row['id']}/{row['unit']} | {row['expected_id']} | "+" | ".join(cells)+" |")
    lines += ["", "Tavuk suyu için bağlamsal inceleme iyelik, özgün kaynak etiketi belirtmedir. "
              "Aşağıdaki toplu ölçüm özgün etiketleri kullanır.", "",
              "| Tekrar kullanılan DEV | P21 | P178 | P179 |","|---|---:|---:|---:|"]
    for key,title in (("scoped_selected_correct","Doğru A3 tam yolu"),("accepted_ID_and_path_correct","Doğru yol ve ek ID kabulü"),
                      ("wrong","Tüm yanlış kabuller"),("unknown","Referansı belirsiz kabuller")):
        lines.append("| "+title+" | "+" | ".join(str(result["dev"][arm][key]) for arm in ("P21","P178","P179"))+" |")
    p = result["vs_P178"]
    lines += ["", f"P178’e göre {p['strict_id_gained']} doğru ID kabulü eklendi, {p['strict_id_lost']} kaybedildi. "
              f"{p['wrong_gained']} yeni yanlış kabul oluştu, {p['wrong_lost']} yanlış kabul kalktı. "
              f"77 kaydın bağlamsal incelemesinde önceden doğru olan {result['review_loss']} ek işlevi bozuldu.",
              "", "| CALIB belge rolü | Puanı değişen | Etiketli ve kabule uygun değişim | Tamlama |",
              "|---|---:|---:|---:|"]
    for role,s in result["rule_support"].items():
        lines.append(f"| {role} | {s['changed']} | {s['eligible_labelled_changed']} | {s['compound']} |")
    if not all(s["eligible_labelled_changed"] for s in result["rule_support"].values()):
        lines += ["", "Kuralın etkinleştiği örnekler için doğrudan CALIB desteği eksik. "
                  "Bu iki DEV hedefindeki kararlar genelleme ölçümü sağlamaz."]
    lines += ["", f"104 tarihsel hedef P21 geçişinde. A2 eşiği {result['threshold']}.",
              "", "77 hedef, kaynak ve inceleme ayrımı, değişen kararlar ve A3 puanları comparisons.json dosyasında."]
    return "\n".join(lines)+"\n"


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P179 zaten çalışıyor.", BASE/"status.json")
            return 2
        completed = BASE/"LATEST_COMPLETE.txt"
        if completed.exists():
            out = Path(completed.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE/"runs").resolve():
                raise ValueError("Koşu yolu geçersiz")
            receipt = read(out/"receipt.json")
            if verify() != receipt["preparation"] or any(digest(out/k) != receipt["outputs"][k] for k in OUTPUTS):
                raise ValueError("Tamamlanan koşunun makbuzu farklı")
            print("Tamamlanan koşu", out/"SONUC.md")
            return 0
        out = BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n", encoding="utf8")
        start = time.monotonic()
        with (out/"run.log").open("w",encoding="utf8") as log, redirect_stdout(Tee(sys.stdout,log)), redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase, state="RUNNING"):
                status = dict(state=state, phase=phase, run=str(out), updated_utc=datetime.now(timezone.utc).isoformat(),
                              elapsed_seconds=round(time.monotonic()-start, 2))
                for folder in (out,BASE):
                    publish_status(folder/"status.json", status, print)
                print(phase,flush=True)
            try:
                tick("P21, P178 ve pilot girdileri doğrulanıyor")
                prep = verify()
                result = execute(out, tick)
                if verify() != prep:
                    raise ValueError("Koşu sırasında girdi değişti")
                result.update(state="COMPLETE", elapsed_seconds=round(time.monotonic()-start, 2))
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",result)
                    (folder/"SONUC.md").write_text(render(result),encoding="utf8")
                atomic_json(out/"receipt.json",dict(preparation=prep,outputs={k:digest(out/k) for k in OUTPUTS}))
                completed.write_text(str(out)+"\n", encoding="utf8")
                tick(result["verdict"], "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        verify()
        count = check()
        print(f"P179 hazır. İki özgün DEV hedefi ve {count} bağlam kontrolü geçti.")
    else:
        sys.exit(launch())
