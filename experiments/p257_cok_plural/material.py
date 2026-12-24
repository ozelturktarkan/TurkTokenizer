"""Join the frozen TRAIN archives. Keep labels and scores outside model requests."""
from collections import defaultdict
from pathlib import Path

from context_p21 import MORPH_KINDS, signature, source_view
from experiments.p198_input_lm.data import TRAIN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p254_cok_crossfit.material import training_rows
from experiments.p255_cok_right_pos import pilot as previous
from experiments.p255_cok_right_pos.material import P254
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P255 = previous.BASE / "runs/20261215T055734197874Z-report1"


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P257 girdisi değişti " + name)
    old = previous.verify_inputs()
    verified(P255 / "receipt.json", old, previous.OUTPUTS)
    verified(P255 / "fit-receipt.json", old, previous.FIT_FILES)
    run = read(P255 / "run.json")
    gate = read(P255 / "gate.json")
    original = read(P254 / "gate.json")
    if (not run["report_only"] or run["measurement_preparation"] != gate["preparation"]
            or run["source_hashes"]["train.json"] != digest(P255 / "train.json")
            or gate["train"] != digest(P255 / "train.json")
            or gate["p254_gate"] != digest(P254 / "gate.json")
            or any(gate[k] != original[k] for k in ("layers", "thresholds", "key"))
            or any(gate["veto"].values())
            or gate["layers"]["a1"] != read(ROOT / "releases/p21-stable/lock.json")["a1_contract_id"]):
        raise ValueError("P255 rapor onarımı veya model kimliği farklı")
    return digest(prep)


def index(rows):
    result = {(r["id"], r["unit"]): r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Yinelenen TRAIN konumu")
    return result


def band(score, threshold):
    if threshold is None:
        return "no_threshold"
    return "pass" if score >= threshold else "below"


def joined():
    source = index(training_rows())
    scores = read(P254 / "crossfit.json")
    gate = read(P254 / "gate.json")
    train = read(P255 / "train.json")
    prior = index(train["rows"])
    linked = defaultdict(list)
    if (len(prior) != 674 or train["crossfit"] != gate["crossfit"]
            or gate["crossfit"] != digest(P254 / "crossfit.json")
            or index(scores["rows"]).keys() != source.keys()):
        raise ValueError("P254 ve P255 TRAIN kapsamları farklı")
    for r in scores["rows"]:
        loc = r["id"], r["unit"]
        ref = source[loc]
        if (any(ref[k] != r[k] for k in ("document","signature","family","gold_key","status"))
                or r["fold"] != scores["assignment"][r["document"]] or not 0 <= r["score"] <= 1):
            raise ValueError("TRAIN puanı veya belge grubu farklı " + r["id"])
        limit = gate["thresholds"][r["family"]]
        row = dict(r, threshold=limit, **{k:ref[k] for k in ("raw","start","end","right","token")})
        saved = prior.pop(loc, None)
        group = band(r["score"], limit)
        if ((saved is not None) != (group == "pass")
                or saved is not None and any(saved[k] != v for k,v in row.items())):
            raise ValueError("P255 puan süzgeci eşleşmedi " + r["id"])
        linked[r["id"]].append(dict(row, band=group, saved=saved))
    if prior or len(linked) != 1322:
        raise ValueError("Eksik TRAIN metni")
    return linked


def request(row):
    return {k:row[k] for k in ("unit","start","end","raw","family","right")}


def observation(row):
    return {k:row[k] for k in ("neighbor","shared_pair")}


def check_observation(r, obs):
    n = obs["neighbor"]
    if (not isinstance(obs["shared_pair"], bool) or n["right_unit"] != r["right_unit"]
            or n["right_start"] != r["right_start"] or n["state"] not in ("agree","disagree","missing")):
        raise ValueError("Sağ komşu konumu veya ortak öneri bozuk " + r["id"])


def plan():
    linked = joined()
    rows, known, todo = [], {}, defaultdict(dict)
    for sent in records(TRAIN):
        sid = sent["id"]
        if sid not in linked:
            continue
        ctx, bounds, units = source_view(sent["tokens"])
        sig = signature(ctx)
        for r in linked.pop(sid):
            i = r["unit"]
            j = i + 1
            if j < len(ctx.units) and ctx.units[j].kind == "LAYOUT":
                j += 1
            u = ctx.units[j]
            if (sig != r["signature"] or sent["document"] != r["document"]
                    or bounds[r["token"]] != (r["start"],r["end"],i) or units.get(i) != r["token"]
                    or ctx.text[r["start"]:r["end"]] != r["raw"] or u.group != ctx.units[i].group
                    or u.kind not in MORPH_KINDS or ctx.text[u.start:u.end] != r["right"]):
                raise ValueError("TRAIN metni veya komşu sınırı farklı " + sid)
            saved = r.pop("saved")
            r.update(text=ctx.text, right_start=u.start, right_unit=j,
                     right_aligned=j in units, right_source=sent["tokens"][units[j]]["gold"] if j in units else None,
                     from_p255=saved is not None)
            rows.append(r)
            if saved is not None:
                obs = observation(saved)
                check_observation(r, obs)
                if known.setdefault((ctx.text,i), obs) != obs:
                    raise ValueError("Aynı metin ve birimde farklı P255 kaydı")
    if linked or len(rows) != 1385 or sum(r["from_p255"] for r in rows) != 674:
        raise ValueError("TRAIN kayıtları eksik")
    for r in rows:
        text,i = r["text"],r["unit"]
        if (text,i) not in known:
            req = request(r)
            if todo[text].setdefault(i,req) != req:
                raise ValueError("Aynı metin ve birimde farklı TRAIN girdisi")
    items = [dict(text=text, rows=list(group.values())) for text, group in todo.items()]
    return rows, known, items
