import json

from experiments.p198_input_lm.data import P185, read
from experiments.p198_input_lm.run import verified, store_marker
from stable_p21 import ROOT, digest, verify_lock
from .material import BASE, SIZE
from .score import compare

OUTPUTS = ("run.json","P21.jsonl","P185.jsonl","predictions-receipt.json","pairs.jsonl","result.json","SONUC.md")


def verify_package():
    path = BASE / "preparation.json"
    for name, expected in read(path)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P225 sabit dosya değişti: " + name)
    return digest(path)


def verify():
    from experiments.p185_plural_owner.run import OUTPUTS as required, verify as verify_p185
    verify_lock()
    verified(P185 / "receipt.json", verify_p185(), required)
    return verify_package()


def predictions(runtime, name, panel, path, tick):
    with path.open("w", encoding="utf8") as out:
        for i, doc in enumerate(panel, 1):
            text = doc["text"]
            result = runtime.analyze_sentence(text)
            if result["raw"] != text or runtime.decode(result["input_ids"]) != text:
                raise ValueError("Metin geri dönüşü: "+doc["sentence"])
            spans, end = [], 0
            for s in result["spans"]:
                if s["start"] != end or text[s["start"]:s["end"]] != s["raw"]:
                    raise ValueError("Metin sınırı: "+doc["sentence"])
                end = s["end"]
                item = {k:s[k] for k in ("start","end","route")}
                if s["route"] == "MORPH":
                    item.update(ids=s["input_ids"], key=json.loads(s["accepted_path"]["key"]))
                elif s["route"] != "BPE":
                    raise ValueError("Bilinmeyen yol")
                spans.append(item)
            if end != len(text):
                raise ValueError("Eksik cümle sonu")
            print(json.dumps(dict(sentence=doc["sentence"],spans=spans),ensure_ascii=False),file=out)
            if i % 64 == 0:
                tick(f"{name} ham metin {i}/{len(panel)}")


def execute(out, tick):
    from turktokenizer import load_selected
    from experiments.p185_plural_owner.model import tokenizer
    panel = read(BASE/"panel.json")
    ids = {d["sentence"] for d in panel}
    if len(panel) != SIZE or len(ids) != SIZE or len({d["document"] for d in panel}) != SIZE:
        raise ValueError("Belge sayısı veya tekilliği farklı")
    prep = digest(BASE/"preparation.json")
    files = [out/"P21.jsonl",out/"P185.jsonl"]
    marker = out/"predictions-receipt.json"
    if marker.exists():
        verified(marker,prep,[p.name for p in files])
    else:
        for name, factory, path in zip(("P21","P185"),(load_selected,tokenizer),files):
            tick(f"{name} sabit model ve ham metin")
            runtime = factory()
            if name == "P185":
                identity = dict(a1=runtime.a1_contract_id,a3=runtime.scorer.model_id,gate=runtime.gate.model_id)
                if identity != read(BASE/"preparation.json")["p185_components"]:
                    raise ValueError("P185 kimliği farklı")
            predictions(runtime, name, panel, path, tick)
            del runtime
        store_marker(marker,prep,files)
    tick("İki tahmin makbuzundan sonra dondurulmuş referansla karşılaştırma")
    arms = []
    for path in files:
        with path.open(encoding="utf8") as f:
            rows = list(map(json.loads,f))
        arm = {r["sentence"]:r["spans"] for r in rows}
        if len(rows) != SIZE or arm.keys() != ids:
            raise ValueError("Tahmin paneli uyuşmuyor")
        arms.append(arm)
    reference = read(BASE/"reference.json")
    if reference.keys() != ids:
        raise ValueError("Referans paneli uyuşmuyor")
    totals, details = compare(panel,reference,*arms)
    with (out/"pairs.jsonl").open("w",encoding="utf8") as stream:
        for row in details:
            print(json.dumps(row,ensure_ascii=False),file=stream)
    return dict(documents=SIZE,metrics=totals,preparation=prep)
