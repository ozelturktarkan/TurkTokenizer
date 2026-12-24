"""CPU-only comparison on every DEV source word that frozen P185 sends to BPE."""
from collections import Counter, defaultdict
from functools import lru_cache
import json

from experiments.p185_plural_owner import model as p185
from experiments.p185_plural_owner.run import verify as verify_p185
from experiments.p189_context_gate.pilot import (
    P185_RUN, dev_sentences, emit, plan_and_verify, propose, rejection_kind, source_state,
)
from experiments.p198_input_lm.data import read
from stable_p21 import ROOT, digest
from .measurement import ARMS, BASE, Encoders, common_boundary

P189 = ROOT / "experiments/p189_context_gate/runs/20261204T155931526715Z"
P191 = ROOT / "experiments/p191_person_pair/runs/20261205T042307725221Z"
NAMES = ("Deniz", "Kaya", "İlham")
OUTPUTS = ["run.json", "result.json", "rejects.jsonl", "SONUC.md"]


def verify():
    manifest = BASE/"preparation.json"
    for name, sha in read(manifest)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P205 girdisi değişti " + name)
    parent = read(P185_RUN/"receipt.json")
    if verify_p185() != parent["preparation"]:
        raise ValueError("P185 hazırlık kimliği değişti")
    for directory,files in ((P185_RUN,["result.json"]), (P189,["result.json"]), (P191,["focus.json"])):
        recorded = read(directory/"receipt.json")["outputs"]
        for file in files:
            if digest(directory/file) != recorded[file]:
                raise ValueError("Kaynak çıktı makbuzu değişti " + file)
    return digest(manifest)


def controls(encoders):
    result = []
    for r in read(P191/"focus.json"):
        if r["word"] not in NAMES:
            continue
        if r["text"][r["start"]:r["end"]] != r["word"] or r["P185"]["route"] != "MORPH":
            raise ValueError("P191 yalın ad kontrolünün kapsamı değişti")
        result.append({**{k:r[k] for k in ("word","pos","id","document","text","start","end","expected_id")},
                       "P185":r["P185"],"encodings":encoders.observe(r["word"],None)})
    if Counter((r["word"],r["pos"]) for r in result) != Counter((w,p) for w in NAMES for p in ("NOUN","PROPN")):
        raise ValueError("Altı TRAIN ad kontrolü bulunamadı")
    return result


def tally(totals, row):
    groups = ["all"]
    if row["runtime_status"] == "EXACT_MORPH":
        groups.append("morph")
    if row["consensus"]["boundary"] is not None:
        groups.extend(("eligible","multi" if row["consensus"]["paths"] > 1 else "unique"))
        if any(c in row["word"] for c in "'’"):
            groups.append("apostrophe")
    for group in groups:
        for mode, enc in row["encodings"].items():
            for arm,e in enc.items():
                c = totals[group][mode][arm]
                c.update(rows=1,tokens=len(e["ids"]),single=int(len(e["ids"])==1),
                         assessed=int(e["kept"] is not None),hits=int(e["kept"] is True),intact=int(e["intact"] is True),
                         roundtrip_fail=int(not e["roundtrip"]),alignment_fail=int(not e["aligned"]))


def execute(out, tick):
    import tokenizers
    tick("P185 A1, A3 ve A2 kimlikleri")
    runtime = p185.tokenizer()
    expected = read(P185_RUN/"result.json")
    if (runtime.a1_contract_id,runtime.scorer.model_id,runtime.gate.model_id) != (
            expected["a1"],expected["a3"],expected["gate"]):
        raise ValueError("Yüklenen tokenizer P185 ile eşleşmiyor")
    encoders = Encoders(runtime.codec)
    names = controls(encoders)
    plan = plan_and_verify()
    source_counts, kinds, statuses = Counter(), Counter(), Counter()
    totals = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
    seen = set()

    @lru_cache(maxsize=8192)
    def boundary(word):
        return common_boundary(word, runtime.analyzer.candidates(word))

    tick("DEV kaynak sözcüklerinde P185 kararları ve üç tokenizer")
    with (out/"rejects.jsonl").open("w",encoding="utf8") as log:
        for n,(sid,rows,ctx) in enumerate(dev_sentences(plan),1):
            proposals = propose(ctx,runtime.ranker,runtime.analyzer,runtime.codec)
            _, spans = emit(ctx,proposals,runtime.gate,runtime.codec)
            for r in rows:
                state, partial = source_state(r,spans)
                source_counts.update({state:1,"words":1,"partial_morph":int(partial)})
                if state != "bpe":
                    continue
                key = (sid,r["token"])
                span = spans[r["unit"]]
                word = r["raw"]
                if key in seen or span["route"] != "BPE" or (span["start"],span["end"],span["raw"]) != (
                        r["start"],r["end"],word):
                    raise ValueError("Gerçek BPE konumunda hizalama hatası " + str(key))
                seen.add(key)
                p = proposals.get(r["unit"])
                kind = rejection_kind(r,p)
                if p is None or not p["boundary"]["allowed"]:
                    consensus = dict(status="non_morph" if p is None else "protected",paths=0,ends=[],boundary=None)
                else:
                    consensus = boundary(word)
                enc = encoders.observe(word,consensus["boundary"])
                if enc["word"][ARMS[0]]["ids"] != span["input_ids"]:
                    raise ValueError("P185 BPE karşılaştırması gerçek yayımlanan ID’lerden farklı")
                row = dict(id=sid,token=r["token"],unit=r["unit"],document=r["document"],word=word,
                           text=ctx.text,start=span["start"],end=span["end"],runtime_status=r["runtime_status"],
                           reason=span["reason"],cohort=kind,consensus=consensus,encodings=enc)
                log.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")
                kinds[kind] += 1
                statuses[consensus["status"]] += 1
                tally(totals,row)
            if n%200 == 0:
                tick(f"DEV cümlesi {n} · işlenen BPE dönüşü {len(seen)}")
    if (source_counts != Counter(expected["source"]["P185"])
            or kinds != Counter(read(P189/"result.json")["p185_bpe"]) or len(seen)!=source_counts["bpe"]):
        raise ValueError("P185 kaynak sayımları veya P189 BPE alt grupları uyuşmuyor")
    return dict(source=source_counts,cohorts=kinds,boundary_status=statuses,totals=totals,
                controls=names,tokenizers_version=tokenizers.__version__,P185_gate=runtime.gate.model_id)
