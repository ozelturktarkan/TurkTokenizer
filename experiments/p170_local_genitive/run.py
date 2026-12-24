"""Local CPU evidence pilot; --check uses sealed metadata and artificial examples."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json, publish_status
from experiments.p170_local_genitive.pilot import BASE, ROOT, P168, P169, evaluate, read_json
from stable_p21 import digest, verify_lock


def verify():
    prep = read_json(BASE / "preparation-receipt.json")
    for name, expected in prep["sources_sha256"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("Source changed: " + name)
    locked = verify_lock()
    protection = read_json(P169 / "protection.json")
    reference = read_json(P168 / "result.json")
    groups = protection["groups"]
    for name, count in {"adj59": 59, "noun45": 45, "radikal2": 2, "tilki1": 1, "A2_six": 6}.items():
        if groups[name]["units"] != count or not groups[name]["scores_and_decisions_unchanged"]:
            raise ValueError("Frozen control mismatch: " + name)
    if (protection["P168_A3_identity"] != reference["a3_model_id"] or
            protection["P168_A2_identity"] != reference["a2_model_id"]):
        raise ValueError("Frozen P168 model identity mismatch")
    return {"P21_locked_files": len(locked["files_sha256"]), "recorded_control_groups": groups,
            "method": "verified frozen records", "model_calls": 0, "score_updates": 0,
            "preparation_sha256": digest(BASE / "preparation-receipt.json")}


def render(result):
    def percent(number):
        return "—" if number is None else f"%{100*number:.1f}".replace(".", ",")
    rows = ["# P170 yerel tamlayan pilotu", "", f"Durum **{result['state']}**.", ""]
    if result["state"] != "COMPLETE":
        return "\n".join(rows + [result["error"], "Ayrıntı koşunun run.log dosyasında."]) + "\n"
    rows.extend(["| Ölçüm | TRAIN | Ayrı TRAIN belgeleri |", "|---|---:|---:|"])
    splits = [result["roles"][role] for role in ("train", "heldout")]
    for key, title in [("targets_screened","Taranan hedef"), ("pairs","İyelik–belirtme çifti"),
                       ("evaluable","Referans çiftin içinde"), ("outside_pair","Referans çiftin dışında"),
                       ("p169_decided","P169'un tercih bildirdiği değerlendirilebilir çift"),
                       ("support","Yerel tercih referansla uyumlu"), ("conflict","Yerel tercih referansa ters"),
                       ("abstain_evaluable","Kararsız değerlendirilebilir çift")]:
        rows.append(f"| {title} | {splits[0][key]} | {splits[1][key]} |")
    for key, title in [("coverage","Yerel kuralın karar kapsamı"), ("agreement","Tercihlerde kaynak uyumu"),
                       ("unconditional_poss_share","Tüm değerlendirilebilir çiftlerde iyelik referansı payı")]:
        rows.append(f"| {title} | {percent(splits[0][key])} | {percent(splits[1][key])} |")
    rows.append("")
    for r in result["design_example"]:
        rows.append(f"Tasarım örneği **{r['left_word']} → {r['target_word']}**. "
                    f"Sol aday durumu `{r['link']['class']}`. Referans tarafı `{r['reference_side']}`.")
    remaining = splits[0]["excluding_design_sentence"]
    rows.extend(["", f"Tasarım cümlesi hariç TRAIN'de {remaining['evaluable']} değerlendirilebilir çift, "
                 f"{remaining['support']} uyumlu tercih ve {remaining['conflict']} ters tercih var.",
                 "", f"Koşu {result['elapsed_seconds']:.2f} saniye sürdü. "
                 "P21 kilidi ve P168 kontrol kayıtları doğrulandı.",
                 "Oranlar yeniden kullanılan TRAIN kaynak etiketlerine göre hesaplandı. "
                 "Payda sıfırsa tablo — gösterir. Kanıt yalnız aday çiftini karşılaştırır."])
    return "\n".join(rows) + "\n"


def launch():
    lock = BASE / "RUNNING.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print("P170 RUNNING.lock var. Acik kosunun durumunu kontrol et.")
        return 2
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(str(os.getpid()))
        if (BASE / "LATEST_COMPLETE.txt").exists():
            print("Tamamlanan P170 sonucu SONUC.md dosyasinda.")
            return 0
        started = time.monotonic()
        out = BASE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        (BASE / "LATEST_RUN.txt").write_text(str(out) + "\n", encoding="utf8")
        print("Gunluk:", out / "run.log")
        with (out / "run.log").open("w", encoding="utf8") as log, (BASE / "GUNLUK.log").open("a", encoding="utf8") as journal:
            def tick(phase, state="RUNNING"):
                item = {"state": state, "phase": phase, "run": str(out),
                        "elapsed_seconds": round(time.monotonic()-started, 3),
                        "updated_utc": datetime.now(timezone.utc).isoformat()}
                for path in (out / "status.json", BASE / "status.json"):
                    publish_status(path, item, print)
                for stream in (log, journal, sys.stdout):
                    print(json.dumps(item, ensure_ascii=False), file=stream, flush=True)
            try:
                tick("verify_frozen_inputs")
                protection = verify()
                data = evaluate(out, tick)
                atomic_json(out / "review-queue.json", data.pop("review"))
                atomic_json(out / "protection.json", protection)
                tick("verify_final_hashes")
                if verify() != protection:
                    raise ValueError("Frozen evidence changed during evaluation")
                result = {"state":"COMPLETE", **data, "protection": protection}
            except (Exception, KeyboardInterrupt) as exc:
                traceback.print_exc(file=log)
                result = {"state": "FAILED", "error": str(exc) or type(exc).__name__}
            result.update(elapsed_seconds=round(time.monotonic()-started, 3), run=str(out))
            for folder in (out, BASE):
                atomic_json(folder / "result.json", result)
                (folder / "SONUC.md").write_text(render(result), encoding="utf8")
            if result["state"] == "COMPLETE":
                hashes = {p.name: digest(p) for p in out.iterdir() if p.name not in ("status.json", "run.log")}
                atomic_json(out / "receipt.json", {"outputs_sha256": hashes,
                            "preparation_sha256": protection["preparation_sha256"]})
                (BASE / "LATEST_COMPLETE.txt").write_text(str(out) + "\n", encoding="utf8")
            tick("finished", result["state"])
            return int(result["state"] != "COMPLETE")
    finally:
        lock.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        from experiments.p170_local_genitive.check_contract import check
        check()
        print(json.dumps(verify(), ensure_ascii=False))
        print("Hazirlik kontrolu gecti. TRAIN pilotu kullanici baslatinca calisir.")
    else:
        sys.exit(launch())
