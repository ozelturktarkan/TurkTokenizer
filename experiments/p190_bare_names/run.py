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
from experiments.p190_bare_names.pilot import P185_RUN, execute, focus, model, qualifying_channels, read
from stable_p21 import ROOT, digest

BASE = model.BASE
OUTPUTS = ("train.json", "calib.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P190 girdi özeti uyuşmuyor " + name)
    receipt = read(P185_RUN / "receipt.json")
    if verify_parent() != receipt["preparation"] or any(
            digest(P185_RUN / name) != sha for name, sha in receipt["outputs"].items()):
        raise ValueError("P185 koşu makbuzu uyuşmuyor")
    return digest(prep)


def report(r):
    a, b = r["source"]["P185"], r["source"]["P190"]
    verdict = "karşılandı" if r["pilot_criterion_met"] else "karşılanmadı"
    lines = ["# P190 · Eksiz özel adların kabulü", "",
             f"P185’in 241 reddinden {r['gained']} tanesi referanstaki kök ID yoluyla yayımlandı. "
             f"{r['targets_with_witness']} hedefte kabul öncesi TRAIN kanıtı bulundu. Pilot ölçütü {verdict}.", "",
             "| 23.478 DEV sözcüğü | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, counts in (("P185", a), ("P190", b)):
        lines.append("| " + name + " | " + " | ".join(str(counts[k]) for k in
                     ("correct", "wrong", "unknown", "bpe", "split", "partial_morph")) + " |")
    lines += ["", f"Hedeflerle harf büyüklüğünden bağımsız aynı yazıma sahip {r['common_nouns']} yalın cins isim "
              f"kontrolünün {r['exact_common']} tanesi birebir aynı yazımdadır. Toplam yeni yanlış özel ad kabulü "
              f"bu kontrollerde {r['false_common']}. Tam hizasız yeni kabul {r['outcomes'].get('unaligned', 0)}. "
              "P185’in üç kazanımı ve çoğul sahip vetosu fiziksel ID dizileriyle denetlendi.", "",
              "| TRAIN kanıtı | CALIB bölümü | Doğru | Uyuşmaz | Belirsiz | Hizasız | Etkin |",
              "|---|---|---:|---:|---:|---:|---|"]
    titles = {"documented_name": "Aynı ad", "name_frame": "Bitişik sözcük"}
    for ch, folds in r["calibration"].items():
        for role, counts in folds.items():
            values = [str(counts.get(k, 0)) for k in ("correct", "wrong", "unknown", "unaligned")]
            lines.append("| " + " | ".join([titles[ch], role, *values, "Evet" if ch in r["enabled"] else "Hayır"]) + " |")
    lines += ["", "Tam yollar ve açılan fiziksel ID’ler tarihli koşunun decisions.json dosyasındadır. "
              "DEV daha önce geliştirmede kullanılmıştır. Rakamlar donmuş referansla eşleşmeyi ölçer."]
    return "\n".join(lines) + "\n"


def check():
    from experiments.p184_compound_gate.pilot import plan_and_verify
    verify()
    plan_and_verify()
    focus()
    table = {"names": {"Deniz": {"root": "deniz"}}, "frames": {"R|Bey": {}}}
    evidence = model.Evidence(table)
    proper = dict(root="deniz", root_pos="PROPN", final_pos="PROPN", events=[],
                  parts=[dict(kind="ROOT")], key='["deniz","PROPN",[],"PROPN"]')
    words = ["dün", "Deniz", "geldi"]
    d = {"path": proper}
    old = dict(accepted=False, reason="P180_BPE")
    marked = evidence.attach(words, 1, d)
    assert model.channel(old, marked) == "documented_name"
    assert model.Evidence(dict(table, names={})).lookup(["dün", "Deniz", "Bey"], 1)["channel"] == "name_frame"
    for reason in ("P181_PATH_VETO", "P21_KNOWN_NAME_ROOT_AMBIGUITY"):
        assert model.channel(dict(old, reason=reason), marked) is None
    assert model.channel(dict(old, accepted=True), marked) is None
    noun = {"path": dict(proper, root_pos="NOUN", final_pos="NOUN", key='["deniz","NOUN",[],"NOUN"]')}
    assert evidence.attach(words, 1, noun) is noun
    assert evidence.attach(["Deniz", "geldi"], 0, d) is d
    assert evidence.attach(["dün", "DENİZ", "geldi"], 1, d) is d
    affixed = {"path": dict(proper, events=[["CASE_ACC", "-"]])}
    assert evidence.attach(words, 1, affixed) is affixed
    rows = [dict(channel="documented_name", role=role, root=root, outcome="correct")
            for role, root in (("fit", "deniz"), ("threshold", "duru"))]
    assert qualifying_channels(rows) == ["documented_name"]
    assert not qualifying_channels(rows[:1])
    assert not qualifying_channels(rows + [dict(rows[1], outcome="wrong")])
    print("P190 hazırlık denetimi geçti. 241 hedef, veri makbuzları ve A2 koşulları doğrulandı.")


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P190 zaten çalışıyor.")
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
                focus()
                r = execute(out, tick)
                if prep != verify():
                    raise ValueError("P190 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", r)
                for folder in (out, BASE):
                    (folder / "SONUC.md").write_text(report(r), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P190 tamamlandı", "COMPLETE")
                return 0
            except (Exception, KeyboardInterrupt) as error:
                traceback.print_exc()
                tick(str(error) or type(error).__name__, "FAILED")
                return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        check()
    else:
        sys.exit(launch())
