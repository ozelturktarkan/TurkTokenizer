"""P604 kullanıcı koşusu. Rust yalnızca ham cümle okur."""
import gzip
import json
import math
import msvcrt
import os
import subprocess
import sys
import time
import traceback
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .hazirla import (HERE, ROOT, DEV, WEB, P81, P111, ARMS, PANELS, SEALS, compile_rust,
                      digest, export_models, pack, read, require, sha, sources, validate, verify)
from .karsilastir import compare, STRUCT
from .rapor import report

MODE = dict(training_applied=False, calibration_applied=False, thresholds_changed=False, sealed_test_used=False,
            independent_result=False, production_changed=False, rust_transfer_complete=False, published=False)


def atomic(path, data):
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temp.write_bytes(data if isinstance(data, bytes) else data.encode("utf8"))
    for attempt in range(8):
        try:
            temp.replace(path)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(0.05 * (attempt + 1))


def save(path, obj):
    atomic(path, json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def source_batches():
    data = {k: {} for k in PANELS}
    with gzip.open(ROOT / DEV, "rb") as f:
        for line in f:
            row = json.loads(line)
            item = row["document"], row["text"]
            require(data["DEV"].setdefault(row["id"], item) == item, "DEV cümlesi")
    for r in read(ROOT / WEB):
        require(r["sentence"] not in data["P225"], "P225 cümlesi")
        data["P225"][r["sentence"]] = r["document"], r["text"]
    batches = {}
    for panel, mapping in data.items():
        docs = [dict(sentence=k, document=d, text=t) for k, (d, t) in sorted(mapping.items())]
        require(len(docs) == PANELS[panel][0], panel + " cümle sayısı")
        for i in range(0, len(docs), 50):
            batches[f"{panel}_{i:04d}"] = docs[i:i+50]
    require(len(batches) == 51, "Parti sayısı")
    return batches


@contextmanager
def engine(exe, package, dest, out):
    env = dict(os.environ, TURKTOKENIZER_LOOKUP_INDEX=str(package / P111))
    with (out / "rust.log").open("ab") as log:
        with subprocess.Popen([str(exe), str(package / P81), str(dest)], cwd=exe.parent, env=env,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log) as process:
            def analyze(text):
                process.stdin.write(pack(text) + b"\n")
                process.stdin.flush()
                line = process.stdout.readline()
                if not line:
                    raise RuntimeError("Rust işlemi kapandı · " + (out / "rust.log").read_bytes()[-1100:].decode(
                        "utf8", errors="replace"))
                return json.loads(line)
            try:
                yield analyze
                process.stdin.close()
                require(process.wait(timeout=45) == 0, "Rust çıkışı · rust.log")
            finally:
                if process.poll() is None:
                    process.kill()


def inspect(output, text, thresholds):
    require(set(output) == set(ARMS), "Eksik veya fazla kol")
    for arm in ARMS:
        record = output[arm]
        pos = tokens = 0
        for s in record["spans"]:
            require(set(s) == set(STRUCT) | {"prob", "risk"} and s["start"] == pos < s["end"], "Rust aralığı")
            pos = s["end"]
            ok = s["route"] == "MORPH"
            require(s["route"] in ("MORPH", "BPE") and s["ids"], "Yol")
            if s["chosen"] is not None:
                require(s["chosen"] in s["keys"], "A3 seçimi")
            if ok:
                require(s["complete"] and s["boundary"] and s["chosen"] and s["ids"] == s["chosen_ids"],
                        arm + " A2 fiziksel yolu")
            else:
                require(all(8 <= i < 2312 for i in s["ids"]), arm + " BPE aralığı")
            for ids in (s["ids"], s["chosen_ids"] or []):
                require(all(type(i) is int and 0 <= i < 345127 for i in ids), "ID sözleşmesi")
            for v in (s["prob"], s["risk"]):
                require(v is None or (math.isfinite(v) and 0 <= v <= 1), arm + " puan")
            if arm in thresholds:
                require(s["prob"] == s["risk"] and ok == (s["prob"] is not None and s["prob"] >= thresholds[arm]),
                        arm + " P562 eşik kararı")
            else:
                require(s["prob"] is None, "P185 olasılık alanı")
            tokens += len(s["ids"])
        require(tokens == record["tokens"] and pos == len(text), "Metin ve kimlik kapsamı")


def scan(out, tag, batches, thresholds, exe, package, tick):
    from contextlib import ExitStack
    traces = {}
    folder = out / "izler"
    folder.mkdir(exist_ok=True)
    count = reused = 0
    with ExitStack() as stack:
        analyze = None
        for index, (name, docs) in enumerate(batches.items(), 1):
            path, mark = folder / (name + ".json.gz"), folder / (name + ".sha.json")
            meta = dict(tag=tag, batch=name, n=len(docs), source=sha(docs))
            if mark.exists() and path.exists() and read(mark) == dict(meta, sha256=digest(path)):
                reused += len(docs)
            else:
                if analyze is None:
                    analyze = stack.enter_context(engine(exe, package, out / "models", out))
                data = []
                for doc in docs:
                    try:
                        text = doc["text"]
                        output = analyze(text)
                        inspect(output, text, thresholds)
                        data.append(dict(sentence=doc["sentence"], text_sha=sha(text), **output))
                    except Exception as e:
                        raise RuntimeError(f"{name} · {doc['sentence']} · {e}") from e
                atomic(path, gzip.compress(pack(data), compresslevel=3, mtime=0))
                save(mark, dict(meta, sha256=digest(path)))
            traces[name] = read(mark)["sha256"]
            count += len(docs)
            tick(f"Rust · {index}/51 parti · {count}/2497 cümle · {reused} kayıtlı")
    require(count == 2497, "Koşu cümleleri")
    save(out / "iz_makbuzu.json", dict(tag=tag, files=traces, sentences=count, arms=ARMS))
    return traces


def execute(out, tag, tick):
    tick("P21 kilidi, P603 kaynakları, P563 model kimlikleri ve ham girdiler")
    src, plan = sources()
    folder, receipt = validate(src, plan)
    batches = source_batches()
    tick("P185 tabloları, P561 A/B ağırlıkları, P562 sıklıkları ve iki sabit eşik")
    hashes = export_models(out / "models", src, plan)
    tick("P119 kaynak kopyası ve P604 · rustc ile yerel derleme")
    version = subprocess.check_output(["rustc", "--version"], text=True).strip()
    exe = compile_rust(out / "build", src["rust"])
    tick("Rust · dört özellik ailesi, A2 ölçekleme, P181 tanıklığı ve yol özeti sınamaları")
    check = subprocess.run([str(exe), "--check"], cwd=exe.parent, capture_output=True)
    require(check.returncode == 0, "Rust kontrolü · " + check.stderr.decode("utf8", errors="replace"))
    metadata = dict(controls_passed=True, compiler=version, binary=digest(exe), assets=hashes, models=receipt["models"],
                    thresholds=receipt["thresholds"], commit=plan["rust_commit"], a1=plan["a1_contract_id"])
    save(out / "motor.json", metadata)
    key = sha([tag, version, hashes, receipt["models"], receipt["thresholds"]])
    tick("Üç Rust kolu · ham metinden DEV ve P225 · her kolda geri çözüm")
    traces = scan(out, key, batches, receipt["thresholds"], exe, Path(src["rust"]["local_package"]), tick)
    tick("Rust izleri kapandı · P563’ün 153 parçası ve 28.450 konumu karşılaştırılıyor")
    metrics = compare(out, folder, receipt, batches, traces, tick)
    result = dict(phase="P604", run=out.name, tag=tag, reference=src["python"]["records"]["P563"],
                  models=receipt["models"], thresholds=receipt["thresholds"], **metrics, **MODE)
    save(out / "sonuclar.json", result)
    md = report(result)
    atomic(out / "SONUC.md", md)
    verify(ROOT / "releases/p21-stable/lock.json", src["python"]["p21_lock_sha256"])
    files = ["sonuclar.json", "SONUC.md", "motor.json", "iz_makbuzu.json", "farklar.tsv.gz"]
    save(out / "receipt.json", dict(phase="P604", tag=tag, run=out.name, outputs={k: digest(out/k) for k in files},
                                    exact=result["exact"], structural_match=result["structural_match"], **MODE))
    atomic(HERE / "SONUC.md", md)
    return metrics


def launch():
    preparation = read(HERE / "preparation.json")
    tag = sha(preparation)
    status_path = HERE / "status.json"
    last = read(status_path) if status_path.exists() else {}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    reuse = last.get("tag") == tag and last.get("state") in ("RUNNING", "FAILED")
    name = Path(last["run"]).name if reuse else stamp
    require(len(name) == len(stamp) and name.replace("T", "").replace("Z", "").isdigit(), "Koşu adı")
    out = HERE / "runs" / name
    out.mkdir(exist_ok=True, parents=True)
    print("Günlük", out / "run.log", flush=True)
    status = dict(phase="P604", run="runs/" + name, tag=tag, preparation=tag, state="RUNNING", experiment_started=True, **MODE)
    with (out / "run.log").open("a", encoding="utf8", buffering=1) as log:
        def tick(message):
            print("P604 ·", message, flush=True)
            status.update(message=message, updated_utc=datetime.now(timezone.utc).isoformat())
            print(status["updated_utc"], message, file=log)
            for folder in (out, HERE):
                save(folder / "status.json", status)
        try:
            tick("Çevrimdışı kullanıcı koşusu · eğitim ve yayın yok")
            require(preparation["sources"] == SEALS, "P603 kimliği")
            for path, expected in preparation["package"].items():
                verify(HERE / path, expected)
            result = execute(out, tag, tick)
            status.update(state="COMPLETE", exact=result["exact"], structural_match=result["structural_match"],
                          scores_close=result["scores_close"])
            for arm, c in result["arms"].items():
                tick(f"{arm} · {c['positions']-c['position_diff']}/{c['positions']} aynı karar · "
                     f"{c['token_sentences']}/{c['sentences']} aynı ID dizisi · {c['struct_diff']} birim farkı")
            tick("Bitti · " + ("üç kolda tam eşleşme" if result["exact"] else "fark var · SONUC.md ve farklar.tsv.gz"))
        except (Exception, KeyboardInterrupt) as exc:
            traceback.print_exc(file=log)
            traceback.print_exc()
            status["state"] = "FAILED"
            msg = str(exc) or type(exc).__name__
            tick(msg)
            for folder in (out, HERE):
                atomic(folder / "SONUC.md", f"# P604 · Koşu tamamlanmadı\n\n{msg}\n\nGünlük {out}/run.log\n")
            return 1
    return 0


if __name__ == "__main__":
    with (HERE / "run.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            sys.exit("P604 zaten çalışıyor.")
        sys.exit(launch())
