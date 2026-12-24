"""Freeze A2 before comparing all historical checks and source positions."""
from collections import Counter, defaultdict
import gzip
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p251_scoped_pairs.compare import load_router
from experiments.p251_scoped_pairs.pilot import physical_key
from stable_p21 import digest
from .compare import compare, panel
from .fit import freeze
from experiments.p252_agreement_gate.material import P251, batches
from experiments.p252_agreement_gate.pilot import count_check
from .material import FIT_FILES, P252, previous, verify_inputs
from .model import BASE, ContextTokenizer

OUTPUTS = ("run.json", *FIT_FILES, "fit-receipt.json", "paired.jsonl.gz", "decisions.json",
           "review.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def summarize(records, out, rt):
    totals = {k:Counter(words=0, correct=0, wrong=0, unknown=0, bpe=0, split=0, partial_morph=0)
              for k in ("P185","P249","P251","P253")}
    transitions = {k:Counter() for k in ("P185","P249","P251")}
    cohorts, docs, panels = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    tested, wrong_a1, cache, opened = Counter(), Counter(), Counter(), Counter()
    review, trials, checks = [], [], []
    opportunities, families, sources = Counter(), defaultdict(Counter), set()
    roles = defaultdict(Counter)
    with gzip.open(out / "paired.jsonl.gz", "wt", encoding="utf8", compresslevel=4) as stream:
        for r, line in records:
            stream.write(line)
            cache["cached_texts" if r["cached"] else "live_texts"] += 1
            cache["cached_words" if r["cached"] else "live_words"] += len(r["dev"])
            if r["trials"]:
                trials.append(dict(text=r["text"], trials=r["trials"]))
            for row in r["trials"]:
                for key in ("dev","checks"):
                    if r[key]:
                        cache[key+"_trials"] += 1
                        cache[key+"_physical"] += row["opened"]
            indexed = {x["unit"]:x for x in r["trials"]}
            for w in r["dev"]:
                location = w["id"], w["token"]
                if location in sources:
                    raise ValueError("P253 yinelenen kaynak konumu")
                sources.add(location)
                if w["tested"] and w["runtime_status"] == "EXACT_MORPH":
                    trial = indexed[w["unit"]]
                    kind = w["P249"]["state"]
                    opportunities[kind] += 1
                    fam = families[trial["family"]]
                    fam[kind] += 1
                    role = json.loads(w["gold_key"])[-1] if w["gold_key"] else "unknown"
                    roles[role]["total"] += 1
                    roles[role]["opened"] += trial["opened"]
                    if trial["opened"]:
                        fam["opened_"+kind] += 1
                for k,c in totals.items():
                    c["words"] += 1
                    c[w[k]["state"]] += 1
                    c["partial_morph"] += w[k].get("partial", False)
                a,b,c,d = (w[k]["state"] for k in totals)
                for name in transitions:
                    transitions[name][w[name]["state"]+"->"+d] += 1
                changed = physical_key(w["P251"]) != physical_key(w["P253"])
                if changed:
                    if not w["tested"] or c not in ("bpe","split"):
                        raise ValueError("P253 önceki kabulü değiştirdi")
                    opened[d] += 1
                    if d == "wrong":
                        wrong_a1[w["a1"]] += 1
                doc = docs[w["document"]]
                doc["words"] += 1
                doc["correct_delta"] += int(d == "correct") - int(c == "correct")
                doc["wrong_delta"] += int(d == "wrong") - int(c == "wrong")
                for key, match in (("lost_436", a == "correct" and b != "correct"),
                                   ("new_wrong_53", a != "wrong" and b == "wrong"),
                                   ("gained_194", a != "correct" and b == "correct"),
                                   ("removed_wrong_26", a == "wrong" and b != "wrong")):
                    if match:
                        cohorts[key][d] += 1
                        tested[key] += w["tested"]
                if w["tested"] or a != b or changed or d in ("wrong","unknown"):
                    review.append(dict(text=r["text"], **w))
            for check in r["checks"]:
                checks.append(dict(text=r["text"], **check))
                count_check(panels, check)

    frozen = read(P251 / "result.json")
    for k in transitions:
        if dict(totals[k]) != frozen["counts"][k]:
            raise ValueError("P251 toplamları farklı " + k)
    if (len(checks), len(docs), totals["P253"]["words"]) != (539,36,23478):
        raise ValueError("P253 paneli eksik")
    sizes = {k:sum(c.values()) for k,c in cohorts.items()}
    if sizes != dict(lost_436=436, new_wrong_53=53, gained_194=194, removed_wrong_26=26):
        raise ValueError("P253 karşılaştırma grupları eksik")
    atomic_json(out / "decisions.json", dict(replays=checks, trials=trials))
    atomic_json(out / "review.json", dict(rows=review, new_mismatches=[
        w for w in review if w["P251"]["state"] != "wrong" and w["P253"]["state"] == "wrong"]))
    train = read(out / "train.json")
    calibration = read(out / "calibration.json")
    influence = {k:[d for d,x in docs_changed.items() if x["changed"]]
                 for k,docs_changed in calibration["leave_one_document_out"].items()}
    for name,c in panels.items():
        if c["p251_match"] != frozen["panels"][name]["matched"] or c["total"] != frozen["panels"][name]["total"]:
            raise ValueError("P253 kontrol sayısı farklı " + name)
    if opportunities != {"correct":54,"wrong":10}:
        raise ValueError("P253 çok/ADV kaynak kapsamı farklı")
    return dict(phase="P253", baseline="P251", development_only=True, production_selected=False,
                layers=rt.layers, p251_receipt=digest(P251/"receipt.json"), fit_receipt=digest(out/"fit-receipt.json"),
                train=train["used"], skipped=train["skipped"], thresholds=rt.config["thresholds"], counts=totals,
                calibration={k:calibration[k] for k in ("groups","all","opened")}, influence=influence,
                opportunities=opportunities, families=dict(families), roles=dict(roles),
                p252_receipt=digest(P252/"receipt.json"),
                p252_counts=read(P252/"result.json")["counts"]["P252"],
                transitions=transitions, cohorts=dict(cohorts), tested=tested, panels=dict(panels),
                by_document=dict(docs), new_wrong_a1=wrong_a1, cache=cache, opened=opened)


def execute(out, tick):
    tick("P253 · P185 ve P249 bileşenleri yükleniyor")
    router = load_router()
    freeze(router, out, tick)
    rt = ContextTokenizer(router, out / "gate.json")
    tick("P253 · sabit eşikle DEV ve geçmiş kontroller okunuyor")
    if router.layers != read(P251 / "result.json")["layers"]:
        raise ValueError("P251 kimlikleri farklı")
    def progress(message):
        tick(message.replace("P252","P253"))
    rows = batches(out, progress, "DEV", digest(out / "fit-receipt.json"), panel(), lambda r:compare(rt,r))
    result = summarize(rows, out, rt)
    verified(out / "fit-receipt.json", read(out / "run.json")["preparation"], FIT_FILES)
    return result
