"""P257 is a TRAIN diagnostic. It produces neither a gate nor new labels."""
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p251_scoped_pairs.compare import load_router
from experiments.p252_agreement_gate.material import batches
from experiments.p255_cok_right_pos.model import prepare, shared, witness
from stable_p21 import digest
from .audit import annotate, check_totals, summarize
from .material import BASE, P255, observation, plan, previous, verify_inputs
from .report import examples

OUTPUTS = ("run.json","train.json","train-receipt.json","COGUL.md","result.json","SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def collect(rt, item):
    ctx,base,peer,owners,blocked,before,after = prepare(rt, item["text"])
    result = []
    for req in item["rows"]:
        i = req["unit"]
        u = ctx.units[i]
        if (u.start,u.end,ctx.text[u.start:u.end]) != (req["start"],req["end"],req["raw"]):
            raise ValueError("P257 canlı TRAIN konumu farklı")
        result.append(dict(req, neighbor=witness(ctx,i,base,peer),
                           shared_pair=shared(rt,i,base,peer,owners,blocked,before,after)))
    return dict(text=item["text"], rows=result)


def extract(out, tick, layers):
    refs, observed, items = plan()
    needed = sum(len(t["rows"]) for t in items)
    cached = len(observed)
    tick(f"P257 · P255 arşivinden 674 kayıt · {needed} ayrı konum için {len(items)} metin")
    router = None

    def process(item):
        nonlocal router
        if router is None:
            tick("P257 · P185 ve P249 yükleniyor")
            router = load_router()
            if router.layers != layers:
                raise ValueError("P257 model ve A1 kimlikleri farklı")
        return collect(router, item)

    def progress(message):
        tick(message.replace("P252","P257"))

    stream = batches(out, progress, "TRAIN", digest(P255 / "train.json"), items, process)
    for item,(record,_) in zip(items,stream,strict=True):
        for req, got in zip(item["rows"],record["rows"],strict=True):
            key = item["text"], req["unit"]
            if key in observed or any(got[k] != v for k,v in req.items()):
                raise ValueError("P257 ara kayıt konumu farklı")
            observed[key] = observation(got)
    tick("P257 · Öneriler hazır, TRAIN kaynak çözümlemeleri eşleştiriliyor")
    rows = [annotate(r,observed[r["text"],r["unit"]]) for r in refs]
    if len(observed) != len({(r["text"],r["unit"]) for r in refs}):
        raise ValueError("Ayrı TRAIN metni ve birim sayısı tutmuyor")
    return dict(rows=rows, archive_rows=674, archive_locations=cached, new_locations=needed,
                new_texts=len(items), archive_sha256=digest(P255 / "train.json"), layers=layers)


def execute(out, tick):
    prep = read(out / "run.json")["preparation"]
    gate = read(P255 / "gate.json")
    marker = out / "train-receipt.json"
    data = out / "train.json"
    if not marker.exists():
        train = extract(out, tick, gate["layers"])
        check_totals(train["rows"], summarize(train["rows"]))
        atomic_json(data,train)
        store_marker(marker,prep,[data])
    verified(marker,prep,[data.name])
    train = read(data)
    if train["layers"] != gate["layers"] or train["archive_sha256"] != digest(P255 / "train.json"):
        raise ValueError("P257 arşiv kimliği farklı")
    rows = train.pop("rows")
    tick("P257 · Çoğul kökleri ve ayrı puan grupları raporlanıyor")
    summary = summarize(rows)
    check_totals(rows, summary)
    (out / "COGUL.md").write_text(examples(rows),encoding="utf8")
    return dict(phase="P257", diagnostic_only=True, split="TRAIN", production_selected=False,
                training_run=False, thresholds_changed=False, rule_enabled=False, sealed_test_used=False,
                thresholds=gate["thresholds"], train_receipt=digest(marker), **train, **summary)
