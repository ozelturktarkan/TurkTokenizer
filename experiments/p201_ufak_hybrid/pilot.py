from pathlib import Path
import platform
from statistics import mean

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm import data
from experiments.p198_input_lm.report import compare
from experiments.p198_input_lm.run import store_marker, verified, verify as verify_parent
from stable_p21 import ROOT, digest
from .inputs import ARMS, BASE, CACHE, MODEL, P198, P200, SEEDS

OUTPUTS = ["run.json","environment.json","result.json","SONUC.md"] + [
    f"{s}-{a}{ext}" for s in SEEDS for a in ARMS for ext in (".pt",".json","-receipt.json")]


def verify():
    prep = BASE/"preparation.json"
    for k,sha in data.read(prep)["inputs"].items():
        if digest(ROOT/k) != sha:
            raise ValueError("P201 hazırlığı değişti " + k)
    for name,meta in data.read(MODEL/"receipt.json")["files"].items():
        if digest(MODEL/name) != meta["sha256"]:
            raise ValueError("Ufak Zeka dosyası değişti " + name)
    m = data.read(BASE/"material.json")
    if not all(digest(ROOT/k)==h for k,h in m["parents"].items()) or digest(CACHE) != m["cache"]:
        raise ValueError("P201 hizalama makbuzu farklı")
    if (verify_parent() != data.read(P198/"receipt.json")["preparation"] or
            digest(P198/"pairs.jsonl.gz") != data.read(P198/"receipt.json")["outputs"]["pairs.jsonl.gz"] or
            digest(P200/"encoded-news.json") != data.read(P200/"receipt.json")["outputs"]["encoded-news.json"]):
        raise ValueError("P185 yayımlanmış ID makbuzu farklı")
    return digest(prep)


def configure():
    import torch
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("Yerel CUDA ve BF16 gerekli")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.enable_flash_sdp(False)
    torch.backends.cuda.enable_mem_efficient_sdp(False)
    torch.backends.cuda.enable_math_sdp(True)
    torch.backends.cuda.enable_cudnn_sdp(False)
    import transformers
    return dict(device=torch.cuda.get_device_name(0),torch=str(torch.__version__),cuda=torch.version.cuda,
                transformers=transformers.__version__,python=platform.python_version(),base_dtype="bfloat16")


def summary(records, evaluations, role, counts, params):
    # P198's numerical comparison takes a left/right operand under fixed keys.
    operands = {}
    metrics = []
    for s in SEEDS:
        pair = {}
        for key,a in (("P185","hybrid"),("BPE","plain")):
            run = records[s,a]
            if (run["seed"],run["arm"],run["target_tokens"]) != (s,a,2*counts["train"]["target_tokens"]):
                raise ValueError("Eğitim kolu veya hedef token sayısı farklı")
            score = evaluations[f"{s}-{a}"][role]
            operands[s,key] = dict(run, final=score)
            pair[a] = score["bpb"]
        off = evaluations[f"{s}-hybrid"][role+"_off"]["bpb"]
        metrics.append(dict(seed=s, off=off, delta=pair["hybrid"]-pair["plain"], **pair))
    comp = compare(operands,SEEDS,dict(steps=384,train_bytes=80834,parameters=params,dev_bytes=counts[role]["target_bytes"]))
    lo,hi = comp["document_ci95"]
    winner = None
    if hi < 0 and all(r["delta"] < 0 for r in metrics):
        winner = "hybrid"
    elif lo > 0 and all(r["delta"] > 0 for r in metrics):
        winner = "plain"
    return dict(rows=metrics, delta=comp["delta"], ci=[lo,hi], winner=winner,
                relative_gain=-100*comp["delta"]/mean(r["plain"] for r in metrics))


def execute(out,prep,tick):
    import torch
    from . import engine
    env = configure()
    envfile = out/"environment.json"
    if envfile.exists() and env != data.read(envfile):
        raise ValueError("Aynı koşu içinde CUDA ortamı değişti")
    atomic_json(envfile,env)
    material = data.read(BASE/"material.json")
    groups = {k:[] for k in ("train","dev","news")}
    for r in data.records(CACHE):
        groups[r["split"]].append(r)
    tick("Yerel Ufak Zeka ağırlıkları ve eğitim girdileri")
    base = engine.load_base("cuda")
    train = engine.Panel(groups["train"],base.device)
    records = {}
    for i,s in enumerate(SEEDS):
        for a in (ARMS if i%2==0 else ARMS[::-1]):
            record,weights,receipt = [out/f"{s}-{a}{ext}" for ext in (".json",".pt","-receipt.json")]
            if receipt.exists():
                verified(receipt,prep,[record.name,weights.name])
                tick(f"{s} {a} tamamlanmış adaptör doğrulandı")
            else:
                tick(f"{s} {a} girdi katmanı eğitimi")
                metrics = engine.train_arm(base,train,s,a,weights,tick)
                atomic_json(record,metrics)
                store_marker(receipt,prep,[weights,record])
            records[s,a] = data.read(record)
    del train
    panels = {k:engine.Panel(groups[k],base.device) for k in ("dev","news")}
    tick("Donmuş Ufak Zeka için başlangıç kaybı")
    original = {k:engine.evaluate(base,None,p,False) for k,p in panels.items()}
    evaluated = {}
    for s in SEEDS:
        for a in ARMS:
            tick(f"{s} {a} son ağırlıklarıyla DEV ve haberler")
            adapter = engine.InputAdapter()
            adapter.load_state_dict(torch.load(out/f"{s}-{a}.pt",map_location="cpu",weights_only=True))
            if engine.signature(adapter) != records[s,a]["final_sha256"]:
                raise ValueError("Ölçülen adaptör ile son eğitim ağırlıkları farklı")
            adapter.to(base.device).eval()
            item = {}
            for role,p in panels.items():
                item[role] = engine.evaluate(base,adapter,p,a=="hybrid")
                if a == "hybrid":
                    item[role+"_off"] = engine.evaluate(base,adapter,p,False)
            evaluated[f"{s}-{a}"] = item
    return dict(summary={k:summary(records,evaluated,k,material["counts"],engine.PARAMS) for k in panels},
                counts=material["counts"], base_parameters=182492928, trainable=engine.PARAMS, environment=env,
                model_revision=data.read(MODEL/"receipt.json")["revision"], cache_sha256=material["cache"],
                original=original, evaluations=evaluated, training={f"{s}-{a}":v for (s,a),v in records.items()})
