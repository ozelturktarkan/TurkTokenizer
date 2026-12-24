import argparse
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import msvcrt
from pathlib import Path
import sys
import traceback

from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p166_pair_local.run import Tee
from experiments.p185_plural_owner.run import verify as verify_parent
from experiments.p189_context_gate.pilot import MATERIAL, P185_RUN, execute, model, read
from stable_p21 import ROOT, digest

BASE = model.BASE
OUTPUTS = ("train-context.json", "calib.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P189 hazırlık özeti uyuşmuyor " + name)
    receipt = read(P185_RUN / "receipt.json")
    if verify_parent() != receipt["preparation"] or any(
            digest(P185_RUN / name) != sha for name, sha in receipt["outputs"].items()):
        raise ValueError("P185 koşu makbuzu uyuşmuyor")
    manifest = read(MATERIAL / "manifest.json")
    audit = read(MATERIAL / "verification.json")
    if (not manifest["ready"] or manifest["A1"] != read(P185_RUN / "result.json")["a1"]
            or audit["material"] != manifest["material_sha256"]
            or any(audit[k] for k in ("duplicate_windows", "shared_documents", "shared_sentence_hashes", "protected_content_hits"))
            or any(digest(MATERIAL / name) != audit["material"][name] for name in ("train.jsonl.gz", "candidate-ids.json"))):
        raise ValueError("P177 TRAIN malzemesi veya veri ayrımı uyuşmuyor")
    return digest(prep)


def report(result):
    old, new = result["source"]["P185"], result["source"]["P189"]
    groups = Counter(result["review_openings"])
    status = "karşılandı" if result["pilot_criterion_met"] else "karşılanmadı"
    lines = ["# P189 · TRAIN bağlamıyla BPE retleri", "",
             f"BPE sayısı {old['bpe']} → {new['bpe']}. Pilot ölçütü {status}.", "",
             "| Aynı DEV sözcükleri | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi morfoloji |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, counts in result["source"].items():
        lines.append("| " + arm + " | " + " | ".join(str(counts[k]) for k in
                     ("correct", "wrong", "unknown", "bpe", "split", "partial_morph")) + " |")
    lines += ["", "## İncelenmiş 214 konum", "",
              f"Önceden kapalı destekli iyelikte {groups['supported_poss']}/115, belirtmede "
              f"{groups['supported_acc']}/18 yeni kabul. Şüpheli grupta {groups['suspect']}/53, "
              f"okuması açık grupta {groups['open_reading']}/25 yeni kabul. P185’in üç fiziksel kazanımı "
              "ve çoğul sahip vetosu doğrulandı.", "",
              "## P185’teki bütün BPE dönüşleri", "",
              "| Kaynak sözcüğünün durumu | Sayı |", "|---|---:|"]
    for reason, n in sorted(result["p185_bpe"].items(), key=lambda item: -item[1]):
        lines.append(f"| {reason.replace('_', ' ')} | {n} |")
    lines += ["", "## Kalibrasyon", "",
              "| Ek işlevi | Bölüm | Doğru | Uyuşmaz | Belirsiz | Hizasız | Kol etkin |",
              "|---|---|---:|---:|---:|---:|---|"]
    for side, folds in result["calibration"].items():
        for fold, c in folds.items():
            fields = [str(c.get(k, 0)) for k in ("correct", "wrong", "unknown", "unaligned")]
            lines.append("| " + " | ".join([side, fold, *fields, "Evet" if side in result["enabled"] else "Hayır"]) + " |")
    lines += ["", f"Kaynak sözcüğe tam hizalanmayan yeni birim kabulleri {result['unaligned_openings']}.",
              "Bütün yeni yayınlar ve ek ID’leri koşunun decisions.json dosyasında. "
              "Bağlam sınıfları önceki ajan incelemesinden gelir. DEV yeniden kullanılan geliştirme verisidir."]
    return "\n".join(lines) + "\n"


def check():
    verify()
    from experiments.p189_context_gate.pilot import dev_sentences, plan_and_verify, records
    plan = plan_and_verify()
    total = 0
    source_only = {}
    for sid, rows, _ in dev_sentences(plan):
        total += len(rows)
        if sid not in plan["context_by_id"]:
            source_only[sid] = [(r["raw"], r["runtime_status"]) for r in rows]
    if total != read(P185_RUN / "result.json")["source"]["P185"]["words"] or source_only != {
            "3.139.148": [("50", "EXACT_NON_MORPH")], "3.144.61": [("21", "EXACT_NON_MORPH")]}:
        raise ValueError("DEV kaynak paydası veya yalnız kaynakta bulunan konumlar uyuşmuyor")
    print(f"DEV kaynak denetimi: {total} sözcük, {len(source_only)} yalnız kaynakta bulunan cümle.")
    row = next(records(MATERIAL / "train.jsonl.gz"))
    _, _, _, _, words, i, j, affix, _ = row
    if read(MATERIAL / "candidate-ids.json")[words[i]]["ids"][j] != affix:
        raise ValueError("TRAIN örnek şeması uyuşmuyor")
    old = dict(accepted=False, reason="P180_BPE")
    d = {"path": {"key": "k"}, model.MARK: dict(key="k", channel=model.ACC)}
    assert model.channel(old, d) == model.ACC
    assert all(model.channel(dict(old, reason=r), d) is None for r in ("P181_PATH_VETO", model.p185.VETO))
    assert model.channel(dict(old, accepted=True), d) is None
    assert model.channel(old, dict(d, **{model.p185.MARK: {}})) is None
    archived = read(model.p185.PARENT / "inceleme-214.json")
    assert Counter(r["cohort"] for r in archived if not r["accepted"]) == {
        "supported_poss": 115, "supported_acc": 18, "suspect": 53, "open_reading": 25}
    print("P189 hazırlık denetimi geçti. Koşu başlatılmadı.")


def launch():
    with (BASE / "runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("P189 zaten çalışıyor.")
            return 2
        complete = BASE / "LATEST_COMPLETE.txt"
        if complete.exists():
            out = Path(complete.read_text(encoding="utf8").strip()).resolve()
            if out.parent != (BASE / "runs").resolve():
                raise ValueError("Geçersiz P189 koşu konumu")
            receipt = read(out / "receipt.json")
            if receipt["preparation"] != verify() or any(digest(out / name) != receipt["outputs"][name] for name in OUTPUTS):
                raise ValueError("Tamamlanmış P189 makbuzu uyuşmuyor")
            print(out / "SONUC.md")
            return 0
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Günlük", out / "run.log", flush=True)
        with ((out / "run.log").open("w", encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log))):
            def tick(phase, state="RUNNING"):
                print(phase, flush=True)
                for folder in (BASE, out):
                    publish_status(folder / "status.json", dict(state=state, phase=phase, run=str(out),
                                   updated_utc=datetime.now(timezone.utc).isoformat()), print)
            try:
                tick("P21, P185 ve TRAIN makbuzları")
                prep = verify()
                result = execute(out, tick)
                if verify() != prep:
                    raise ValueError("P189 girdileri koşu sırasında değişti")
                atomic_json(out / "result.json", result)
                for folder in (BASE, out):
                    (folder / "SONUC.md").write_text(report(result), encoding="utf8")
                atomic_json(out / "receipt.json", dict(preparation=prep, outputs={k: digest(out / k) for k in OUTPUTS}))
                complete.write_text(str(out) + "\n", encoding="utf8")
                tick("P189 tamamlandı", "COMPLETE")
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
