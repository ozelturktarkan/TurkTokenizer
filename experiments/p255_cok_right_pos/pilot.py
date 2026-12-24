"""Freeze A2 before comparing all historical checks and source positions."""
from collections import Counter, defaultdict
import gzip
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p251_scoped_pairs.compare import load_router
from experiments.p251_scoped_pairs.pilot import physical_key
from stable_p21 import digest
from .compare import compare, panel
from .fit import freeze, contrast
from experiments.p252_agreement_gate.material import P251, batches
from experiments.p252_agreement_gate.pilot import count_check
from .material import FIT_FILES, P254, previous, verify_inputs
from .model import BASE, ContextTokenizer

OUTPUTS = ("run.json", "contrast.json", "contrast-receipt.json", *FIT_FILES, "fit-receipt.json", "paired.jsonl.gz", "decisions.json",
           "review.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def summarize(records, out, rt):
    totals = {k:Counter(words=0, correct=0, wrong=0, unknown=0, bpe=0, split=0, partial_morph=0)
              for k in ("P185","P249","P251","P253","P254","P255")}
    transitions = {k:Counter() for k in ("P185","P249","P251","P253","P254")}
    cohorts, docs, panels = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    tested, wrong_a1, cache, opened = Counter(), Counter(), Counter(), Counter()
    review, trials, checks = [], [], []
    opportunities, families, sources = Counter(), defaultdict(Counter), set()
    roles, neighbors = defaultdict(Counter), defaultdict(Counter)
    delta = Counter(retained_correct=0,retained_wrong=0,withdrawn_correct=0,prevented_wrong=0)
    distinct = Counter()
    with gzip.open(out / "paired.jsonl.gz", "wt", encoding="utf8", compresslevel=4) as stream:
        for r, line in records:
            stream.write(line)
            cache["cached_texts" if r["cached"] else "live_texts"] += 1
            cache["cached_words" if r["cached"] else "live_words"] += len(r["dev"])
            if r["trials"]:
                trials.append(dict(text=r["text"], trials=r["trials"]))
            for row in r["trials"]:
                if r["dev"]:
                    distinct["inspected"] += 1
                    distinct["opened"] += row["opened"]
                for key in ("dev","checks"):
                    if r[key]:
                        cache[key+"_trials"] += 1
                        cache[key+"_physical"] += row["opened"]
            indexed = {x["unit"]:x for x in r["trials"]}
            for w in r["dev"]:
                location = w["id"], w["token"]
                if location in sources:
                    raise ValueError("P255 yinelenen kaynak konumu")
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
                    was_open = w["P254"]["route"] == "MORPH"
                    if (was_open != trial["p254_opened"] or kind not in ("correct","wrong")
                            or (w["P255"]["route"] == "MORPH") != trial["opened"]):
                        raise ValueError("P255 deneme ve arşiv kabulü uyuşmuyor")
                    roles[role]["p254"] += was_open
                    if was_open:
                        action = ("retained_"+kind if trial["opened"] else
                                  "withdrawn_correct" if kind == "correct" else "prevented_wrong")
                        delta[action] += 1
                        docs[w["document"]][action] += 1
                        fam[action] += 1
                        n = trial["neighbor"]
                        neighbors[n["pos"] or "-"+n["state"]][action] += 1
                        if trial["vetoed"] != (not trial["opened"]):
                            raise ValueError("P255 komşu kanıtı uyuşmuyor")
                    if trial["opened"]:
                        fam["opened_"+kind] += 1
                for k,c in totals.items():
                    c["words"] += 1
                    c[w[k]["state"]] += 1
                    c["partial_morph"] += w[k].get("partial", False)
                a,b,c,old,d = (w[k]["state"] for k in ("P185","P249","P251","P254","P255"))
                if physical_key(w["P254"]) != physical_key(w["P255"]):
                    if (not w["tested"] or physical_key(w["P251"]) != physical_key(w["P255"])
                            or old not in ("correct","wrong","split")):
                        raise ValueError("P255 yalnız önceki ek kabulü geri çekebilir")
                for name in transitions:
                    transitions[name][w[name]["state"]+"->"+d] += 1
                changed = physical_key(w["P251"]) != physical_key(w["P255"])
                if changed:
                    if not w["tested"] or c not in ("bpe","split"):
                        raise ValueError("P255 önceki kabulü değiştirdi")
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
                if check.get("p254_match",check["matched"]) and not check["matched"]:
                    cache["panel_regressed_vs_p254"] += 1
                if check.get("p254_observed",check["observed"]) != check["observed"]:
                    cache["panel_changed_vs_p254"] += 1

    frozen = read(P254 / "result.json")
    for k in transitions:
        if dict(totals[k]) != frozen["counts"][k]:
            raise ValueError("P254 toplamları farklı " + k)
    if (len(checks), len(docs), totals["P255"]["words"]) != (539,36,23478):
        raise ValueError("P255 paneli eksik")
    sizes = {k:sum(c.values()) for k,c in cohorts.items()}
    if sizes != dict(lost_436=436, new_wrong_53=53, gained_194=194, removed_wrong_26=26):
        raise ValueError("P255 karşılaştırma grupları eksik")
    atomic_json(out / "decisions.json", dict(replays=checks, trials=trials))
    atomic_json(out / "review.json", dict(rows=review,
        withdrawn_correct=[w for w in review if w["P254"]["state"]=="correct" and w["P255"]["state"]=="bpe"],
        prevented_wrong=[w for w in review if w["P254"]["state"]=="wrong" and w["P255"]["state"]=="bpe"],
        new_mismatches=[
        w for w in review if w["P251"]["state"] != "wrong" and w["P255"]["state"] == "wrong"]))
    if (opportunities != {"correct":54,"wrong":10}
            or delta["retained_correct"]+delta["withdrawn_correct"] != 41
            or delta["retained_wrong"]+delta["prevented_wrong"] != 3
            or delta["retained_correct"] != opened["correct"] or delta["retained_wrong"] != opened["wrong"]):
        raise ValueError("P255 kaynak karşılaştırması eksik")
    for key,c in panels.items():
        if (c["p251_match"] != frozen["panels"][key]["p251_match"]
                or c["total"] != frozen["panels"][key]["total"]):
            raise ValueError("P255 kontrol kapsamı farklı")
    calib = read(out/"calibration.json")
    comp = read(out/"contrast.json")
    train = read(out/"train.json")
    return dict(phase="P255",baseline="P251",comparison="P254",development_only=True,production_selected=False,
                layers=rt.layers,p254_receipt=digest(P254/"receipt.json"),fit_receipt=digest(out/"fit-receipt.json"),
                train=train["summary"],train_shared_pair=train["agreed_targets"],veto=rt.config["veto"],
                neighbors=dict(neighbors),thresholds=rt.config["thresholds"],
                counts=totals,opportunities=opportunities,delta=delta,distinct=distinct,
                families=dict(families),roles=dict(roles),transitions=transitions,cohorts=dict(cohorts),
                panels=dict(panels),tested=tested,by_document=dict(docs),new_wrong_a1=wrong_a1,
                calibration={k:v for k,v in calib.items() if k!="rows"},
                contrast={k:v for k,v in comp.items() if k!="rows"},cache=cache,opened=opened)


def execute(out,tick):
    prep = read(out/"run.json")["preparation"]
    tick("P255 · P185 ve P249 bileşenleri yükleniyor")
    router = load_router()
    freeze(out,tick,router)
    rt = ContextTokenizer(router,out/"gate.json")
    if router.layers != read(P251/"result.json")["layers"]:
        raise ValueError("P251 kimlikleri farklı")
    receipt = out/"contrast-receipt.json"
    if not receipt.exists():
        tick("P255 · 82 ayrı CALIB kaydında önceki eşiği geçen 22 konum")
        atomic_json(out/"contrast.json",contrast(out,tick,rt))
        store_marker(receipt,prep,[out/"contrast.json"],fit=digest(out/"fit-receipt.json"))
    seal = verified(receipt,prep,["contrast.json"])
    if seal["fit"] != digest(out/"fit-receipt.json"):
        raise ValueError("P255 karşılaştırma kimliği farklı")
    tick("P255 · Sabit eşiklerle DEV ve önceki kontroller")
    def progress(message):
        tick(message.replace("P252","P255"))
    rows = batches(out,progress,"DEV",seal["fit"],panel(),lambda r:compare(rt,r))
    result = summarize(rows,out,rt)
    verified(out/"fit-receipt.json",prep,FIT_FILES)
    verified(receipt,prep,["contrast.json"])
    return result
