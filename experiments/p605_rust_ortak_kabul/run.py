"""P605 · P571 ile aynı karar sırası, Rust çıkarımı ve kapalı iz denetimi."""
import gzip
import msvcrt
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

from experiments.p604_rust_uc_kol.run import (atomic, save, engine, inspect as inspect_arms,
                                             source_batches, MODE)
from .hazirla import (HERE, ROOT, ARMS, SEALS, base, compile_rust, inputs, digest, read, pack, sha,
                      verify, require, SEAL_571, SEAL_567, SEAL_604)
from .karsilastir import compare
from .rapor import report, verdict


def inspect(output, text, thresholds):
    require(set(output) == set(ARMS) | {"P571"}, "Rust sistemleri")
    inspect_arms({k: output[k] for k in ARMS}, text, thresholds)
    base_spans = output["P185"]["spans"]
    final = output["P571"]
    expected = {str(i) for i, s in enumerate(base_spans) if s["kind"] in ("WORD", "ABBREVIATION")}
    require(expected == final["stages"].keys() == final["p567"].keys() == final["paths"].keys(),
            "P571 aşama kapsamı")
    count = 0
    for index, (b, f) in enumerate(zip(base_spans, final["spans"], strict=True)):
        i = str(index)
        require(all(b[k] == f[k] for k in ("start", "end", "kind", "complete", "boundary", "keys",
                                           "chosen", "chosen_ids", "physical_order")), "P185 yolu değişti")
        count += len(f["ids"])
        if i not in expected:
            require(b == f, "Korunan birim")
            continue
        stage = final["stages"][i]
        routes = stage["routes"]
        require(len(routes) == len(stage["reasons"]) == 6 and set(routes) <= {"MORPH", "BPE"}
                and routes[0] == b["route"] and routes[-1] == f["route"], "Aşama sırası")
        bank = final["paths"][i]
        require(sorted(bank) == b["keys"] and (not b["chosen_ids"] or b["chosen_ids"] in bank[b["chosen"]]),
                "P185 fiziksel yolları")
        alt = final["p567"][i]
        require(alt["chosen"] == b["chosen"] and [alt["before"], alt["route"]] == routes[3:5]
                and alt["veto"] == (routes[3] != routes[4]), "P567 ret sırası")
        if alt["alt"]:
            seq = bank[alt["alt"]]
            require(alt["alt"] != b["chosen"] and alt["alt_ids"] == (seq[0] if len(seq) == 1 else [])
                    and (not alt["veto"] or alt["alt_ids"]), "P567 tekil rakip yolu")
        if b["route"] == f["route"]:
            require(b == f, "Aynı rota, farklı çıktı")
        else:
            require(b["complete"] and b["boundary"] and b["chosen_ids"], "Eksik yol veya sınır")
            if f["route"] == "MORPH":
                require(b["reason"] == "P180_BPE" and f["ids"] == b["chosen_ids"]
                        and f["reason"] == "P571_P568_ADMIT", "P185 dışı kabul")
            else:
                require(f["ids"] and all(8 <= x < 2312 for x in f["ids"])
                        and f["reason"] == "P571_P568_BPE", "BPE geri dönüşü")
    require(count == final["tokens"], "P571 ID sayısı")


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
    save(out / "iz_makbuzu.json", dict(tag=tag, files=traces, sentences=count, arms=ARMS, final="P571"))
    return traces


def execute(out, tag, tick):
    tick("P21 kilidi, P604 makbuzu ve model kimlikleri")
    src, plan, prev, prior, model = inputs()
    batches = source_batches()
    tick("Sabit P185, P561-A/B ve P562 kapıları")
    hashes = base.export_models(out / "models", src, plan)
    require(hashes == model["assets"], "P604 model dosyaları")
    tick("Rust · P604 kaynak kopyasında P546 ve P564–P568 derleniyor")
    version = subprocess.check_output(["rustc", "--version"], text=True).strip()
    exe = compile_rust(out / "build", src["rust"])
    tick("Özellik, bağlam, sınır, eşik, ikileme ve özel ad kontrolleri")
    test = subprocess.run([str(exe), "--check"], cwd=exe.parent, capture_output=True)
    require(test.returncode == 0, "Rust denetimi · " + test.stderr.decode("utf8", errors="replace"))
    save(out / "motor.json", dict(phase="P605", controls_passed=True, compiler=version, binary=digest(exe),
         commit=plan["rust_commit"], assets=hashes, models=model["models"], thresholds=model["thresholds"],
         a1=model["a1"], policy=["P564", "P565", "P566", "P567", "P568"], preparation=tag))
    # Rust yalnız UTF-8 cümle alır. Aynı kaynak ve derleyiciyle kapanmış partiler tekrar kullanılabilir.
    cache = sha([tag, version, hashes, model["models"], model["thresholds"]])
    tick("Rust · ham metinden üç kol ve ortak kabul · DEV ve P225")
    traces = scan(out, cache, batches, model["thresholds"], exe, Path(src["rust"]["local_package"]), tick)
    tick("İzler kapandı · P567 rakipleri, P571 kararları ve P604 puanları")
    metrics = compare(out, batches, traces, prev, prior, src["python"]["records"]["P563"], tick)
    ref = dict(P604=SEAL_604, P567=SEAL_567, P571=SEAL_571)
    result = dict(phase="P605", run=out.name, tag=tag, references=ref, models=model["models"],
                  thresholds=model["thresholds"], **metrics, **MODE)
    save(out / "sonuclar.json", result)
    md = report(result)
    atomic(out / "SONUC.md", md)
    verify(ROOT / "releases/p21-stable/lock.json", src["python"]["p21_lock_sha256"])
    files = ["sonuclar.json", "SONUC.md", "motor.json", "iz_makbuzu.json", "farklar.tsv.gz"]
    save(out / "receipt.json", dict(phase="P605", tag=tag, run=out.name, outputs={k: digest(out/k) for k in files},
        exact=result["exact"], structural_match=result["structural_match"], references=ref, **MODE))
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
    status = dict(phase="P605", run="runs/" + name, tag=tag, preparation=tag, state="RUNNING", experiment_started=True, **MODE)
    with (out / "run.log").open("a", encoding="utf8", buffering=1) as log:
        def tick(message):
            print("P605 ·", message, flush=True)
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
            for group, count in result["guards"].items():
                tick(f"{group} · {count}/{result['expected'][group]}")
            tick("Bitti · " + verdict(result))
        except (Exception, KeyboardInterrupt) as exc:
            traceback.print_exc(file=log)
            traceback.print_exc()
            status["state"] = "FAILED"
            msg = str(exc) or type(exc).__name__
            tick(msg)
            for folder in (out, HERE):
                atomic(folder / "SONUC.md", f"# P605 · Koşu tamamlanmadı\n\n{msg}\n\nGünlük {out}/run.log\n")
            return 1
    return 0


if __name__ == "__main__":
    with (HERE / "run.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            sys.exit("P605 zaten çalışıyor.")
        sys.exit(launch())
