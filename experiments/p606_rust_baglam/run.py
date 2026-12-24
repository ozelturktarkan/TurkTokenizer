"""P606 · P601 ile aynı karar sırası, Rust çıkarımı ve kapalı iz denetimi."""
import gzip
import msvcrt
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

from experiments.p604_rust_uc_kol.run import (atomic, save, engine,
                                             source_batches, MODE)
from experiments.p605_rust_ortak_kabul.run import inspect as inspect_parent
from .hazirla import (HERE, ROOT, ARMS, SEALS, base, compile_rust, inputs, digest, read, pack, sha,
                      verify, require, SEAL_601, SEAL_605, STAGES)
from .karsilastir import compare
from .rapor import report, verdict


def inspect(output,text,thresholds):
    inspect_parent({k:v for k,v in output.items() if k!="P601"},text,thresholds)
    base = output["P571"]
    result = output["P601"]
    require([v[0] for v in result["history"]]==STAGES, "P601 adım sırası")
    replay = {}
    path = {}
    for step, edits in result["history"]:
        visited = set()
        for i,key,ids in edits:
            j = str(i)
            span = base["spans"][i]
            require(j not in visited and span["route"]=="MORPH" and ids
                    and ids in base["paths"][j][key] and key in span["keys"],step+" aday yolu")
            visited.add(j)
            require(path.get(j,(span["chosen"],span["ids"]))!=(key,ids),step+" boş değişiklik")
            replay.setdefault(j,[]).append(step)
            path[j] = key,ids
    require(replay==result["steps"] and not result["veto"].keys() & result["applied"].keys()
            and result["veto"].keys() | result["applied"].keys() <= path.keys(), "P601 iz kapsamı")
    count = 0
    for i,(s,t) in enumerate(zip(base["spans"],result["spans"],strict=True)):
        j=str(i)
        count += len(t["ids"])
        key,ids=path.get(j,(s["chosen"],s["ids"]))
        if j in result["applied"]:
            cue = dict(previous_route="MORPH",previous_key=s["chosen"],selected_key=key,
                       same_ids=ids==s["ids"],steps=replay[j])
            require(key!=s["chosen"] and s["complete"] and s["boundary"] and result["applied"][j]==cue
                    and t==dict(s,chosen=key,ids=ids,chosen_ids=ids,reason="P601_RULE_ACCEPT",
                                prob=None,risk=None),"P601 kural kabulü")
        else:
            require(t==s and (j in result["veto"] or (key,ids)==(s["chosen"],s["ids"])),
                    "P601 sabit yol veya veto")
    require(count==result["tokens"], "P601 token sayısı")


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
    save(out / "iz_makbuzu.json", dict(tag=tag, files=traces, sentences=count, arms=ARMS, final="P601"))
    return traces


def execute(out, tag, tick):
    tick("P21 kilidi, P605 makbuzu ve model kimlikleri")
    src, plan, prev, prior, model, cfg = inputs()
    require(model["models"]==cfg["models"], "P601 sabit modelleri")
    from .cevir import build
    rules, order = build()
    require(order==STAGES and rules==(HERE/"rust/context_rules.rs").read_text("utf8"),
            "P601 kural kaynağı veya aktarım sırası değişti")
    batches = source_batches()
    tick("Sabit P185, P561-A/B ve P562 kapıları")
    hashes = base.export_models(out / "models", src, plan)
    require(hashes == model["assets"], "P604 model dosyaları")
    tick("Rust · P605 kopyasında P601’in 21 bağlam adımı derleniyor")
    version = subprocess.check_output(["rustc", "--version"], text=True).strip()
    exe = compile_rust(out / "build", src["rust"])
    tick("Özellik, bağlam, sınır, eşik, ikileme, P591 ve P597 kontrolleri")
    test = subprocess.run([str(exe), "--check"], cwd=exe.parent, capture_output=True)
    require(test.returncode == 0, "Rust denetimi · " + test.stderr.decode("utf8", errors="replace"))
    save(out / "motor.json", dict(phase="P606", controls_passed=True, compiler=version, binary=digest(exe),
         commit=plan["rust_commit"], assets=hashes, models=model["models"], thresholds=model["thresholds"],
         a1_contract_id=model["a1"], policy=plan["required"]["stages"], preparation=tag,
         selector=cfg["selector"],gate=cfg["gate"], rules=digest(HERE/"rust/context_rules.rs")))
    # Rust yalnız UTF-8 cümle alır. Aynı kaynak ve derleyiciyle kapanmış partiler tekrar kullanılabilir.
    cache = sha([tag, version, hashes, model["models"], model["thresholds"]])
    tick("Rust · ham metinden üç kol, ortak kabul ve 21 adım · DEV ve P225")
    traces = scan(out, cache, batches, model["thresholds"], exe, Path(src["rust"]["local_package"]), tick)
    tick("İzler kapandı · P605 tabanı, P601 kararları, fiziksel yollar ve kazanım adresleri")
    metrics = compare(out, batches, traces, prev, prior, src["python"]["records"]["P563"], tick)
    ref = dict(P605=SEAL_605, P601=SEAL_601)
    result = dict(phase="P606", run=out.name, tag=tag, references=ref, models=model["models"],
                  thresholds=model["thresholds"], **metrics, **MODE)
    save(out / "sonuclar.json", result)
    md = report(result)
    atomic(out / "SONUC.md", report(result,local=True))
    verify(ROOT / "releases/p21-stable/lock.json", src["python"]["p21_lock_sha256"])
    files = ["sonuclar.json", "SONUC.md", "motor.json", "iz_makbuzu.json", "farklar.tsv.gz"]
    save(out / "receipt.json", dict(phase="P606", tag=tag, run=out.name, outputs={k: digest(out/k) for k in files},
        exact=result["exact"], structural_match=result["structural_match"], references=ref, passed=result["passed"], **MODE))
    atomic(HERE / "SONUC.md", md)
    return metrics


def launch():
    preparation = read(HERE / "preparation.json")
    tag = sha(preparation)
    status_path = HERE / "status.json"
    last = read(status_path) if status_path.exists() else {}
    if last.get("tag")==tag and last.get("state")=="COMPLETE":
        print("P606 tamamlanmış ·",last["run"],"· SONUC.md",flush=True)
        return 0 if last["passed"] else 2
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    reuse = last.get("tag") == tag and last.get("state") in ("RUNNING", "FAILED")
    name = Path(last["run"]).name if reuse else stamp
    require(len(name) == len(stamp) and name.replace("T", "").replace("Z", "").isdigit(), "Koşu adı")
    out = HERE / "runs" / name
    out.mkdir(exist_ok=True, parents=True)
    print("Günlük", out / "run.log", flush=True)
    status = dict(phase="P606", run="runs/" + name, tag=tag, preparation=tag, state="RUNNING", experiment_started=True, **MODE)
    with (out / "run.log").open("a", encoding="utf8", buffering=1) as log:
        def tick(message):
            print("P606 ·", message, flush=True)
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
                          scores_close=result["scores_close"], passed=result["passed"])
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
                atomic(folder / "SONUC.md", f"# P606 · Koşu tamamlanmadı\n\n{msg}\n\nGünlük {out}/run.log\n")
            return 1
    return 0 if result["passed"] else 2


if __name__ == "__main__":
    with (HERE / "run.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            sys.exit("P606 zaten çalışıyor.")
        sys.exit(launch())
