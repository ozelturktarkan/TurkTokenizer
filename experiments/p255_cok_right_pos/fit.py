"""Learn document-supported vetoes from P254 out-of-fold survivors, protect shared CALIB."""
from collections import Counter, defaultdict
import json
import math

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified, store_marker
from experiments.p252_agreement_gate.material import batches
from stable_p21 import digest
from .material import FIT_FILES, P254, calibration_items, train_items
from .model import BASE, Context, original_vote, prepare, shared, witness


def collect(rt,context,gate,item,stage):
    # The router and the extraction of the right path see only unlabelled text.
    text = item["text"]
    ctx,base,rows,owners,blocked,before,peer = prepare(rt,text)
    results = []
    for r in item["rows"]:
        i = r["unit"]
        u = ctx.units[i]
        obs = context.observe(ctx,i)
        if ((u.start,u.end,text[u.start:u.end]) != (r["start"],r["end"],r["raw"])
                or obs["family"] != r["family"] or obs["right"] != r["right"]):
            raise ValueError("P255 komşu veya konum farklı " + r["id"])
        info = witness(ctx,i,base,rows)
        matched = shared(rt,i,base,rows,owners,blocked,before,peer)
        if stage != "TRAIN":
            vote = original_vote(gate,obs)
            if not vote["opened"] or vote["score"] != r["score"] or matched != (stage == "CALIB"):
                raise ValueError("P254 CALIB kararı farklı " + r["id"])
        results.append(dict(r,neighbor=info,shared_pair=matched))
    return dict(id=item["id"],text=text,rows=results)


def extract(out,tick,stage,items,router,gate):
    context = Context(router.analyzer)
    data = []
    def progress(msg):
        tick(msg.replace("P252","P255"))
    bind = digest(P254/"gate.json") if stage != "EK" else digest(out/"fit-receipt.json")
    for result,_ in batches(out,progress,stage,bind,items,lambda x:collect(router,context,gate,x,stage)):
        data.extend(result["rows"])
    if len(data) != sum(len(s["rows"]) for s in items):
        raise ValueError("P255 eksik ara kayıt")
    return data


def describe(rows):
    return dict(rows=len(rows),docs=len({r["document"] for r in rows}),
                correct=sum(r["status"]=="correct" for r in rows),
                wrong=sum(r["status"]=="wrong" for r in rows),
                correct_docs=len({r["document"] for r in rows if r["status"]=="correct"}),
                wrong_docs=len({r["document"] for r in rows if r["status"]=="wrong"}))


def key(r):
    n = r["neighbor"]
    return r["family"]+"/"+(n["pos"] or "-"+n["state"])


def breakdown(rows):
    cells = defaultdict(list)
    for r in rows:
        cells[key(r)].append(r)
    return {k:describe(v) for k,v in sorted(cells.items())}


def gap(rows,pos):
    # P(right POS | wrong) minus P(right POS | correct), with equal mass per document per class.
    rates = {}
    for label in ("correct","wrong"):
        group = [r for r in rows if r["status"] == label]
        docs = Counter(r["document"] for r in group)
        if not docs:
            return None
        hits = Counter(r["document"] for r in group if r["neighbor"]["pos"] == pos)
        rates[label] = math.fsum(hits[d]/n for d,n in docs.items())/len(docs)
    return rates["wrong"]-rates["correct"]


def rule(train,cal,pos):
    member = [r for r in train if r["neighbor"]["pos"] == pos]
    wrong = [r for r in member if r["status"] == "wrong"]
    lost = [r for r in cal if r["neighbor"]["pos"] == pos and r["status"] == "correct"]
    effects = [gap([r for r in train if r["fold"] != i],pos) for i in range(5)]
    full = gap(train,pos)
    if (len({r["document"] for r in wrong}) < 2 or len({r["fold"] for r in wrong}) < 2
            or len({r["signature"] for r in wrong}) < 2 or describe(train)["correct_docs"] < 2):
        reason = "weak_train"
    elif any(x is None or x <= 1.e-12 for x in [full,*effects]):
        reason = "unstable"
    elif lost:
        reason = "protect_calib"
    elif any(len({r["document"] for r in cal if r["split"]==s and r["status"]=="correct"}) < 2
             for s in ("fit","threshold")):
        reason = "weak_calib"
    else:
        reason = "veto"
    return dict(train=describe(member),train_shared_pair=describe([r for r in member if r["shared_pair"]]),
                wrong_folds=sorted({r["fold"] for r in wrong}),gap=full,leave_one_fold_out=effects,
                protected=describe(lost),reason=reason)


def policy(train,cal):
    selected,details = {},{}
    for family in sorted({r["family"] for r in train}):
        rows = [r for r in train if r["family"] == family]
        support = [r for r in cal if r["family"] == family]
        selected[family] = []
        for pos in sorted({r["neighbor"]["pos"] for r in rows if r["neighbor"]["pos"]}):
            decision = rule(rows,support,pos)
            details[family+"/"+pos] = decision
            if decision["reason"] == "veto":
                selected[family].append(pos)
    return selected,details


def suppressed(r,selected):
    return r["neighbor"]["pos"] in selected.get(r["family"],[])


def summary(rows,selected):
    return dict(all=describe(rows),groups=breakdown(rows),by_document={doc:describe(
        [r for r in rows if r["document"]==doc]) for doc in sorted({r["document"] for r in rows})},
        states=Counter(r["neighbor"]["state"] for r in rows),
        affected=describe([r for r in rows if suppressed(r,selected)]))


def freeze(out,tick,router):
    prep = read(out/"run.json")["preparation"]
    marker = out/"fit-receipt.json"
    if not marker.exists():
        old = read(P254/"gate.json")
        if old["layers"] != router.layers:
            raise ValueError("P255 donmuş bileşenler farklı")
        tick("P255 · 674 TRAIN konumunun sağ komşu önerileri")
        train = extract(out,tick,"TRAIN",train_items(),router,old)
        tick("P255 · 72 ortak CALIB önerisinden P254’ün kabul ettiği 34 konum")
        cal = extract(out,tick,"CALIB",calibration_items(),router,old)
        selected,details = policy(train,cal)
        if any(r["status"] != "correct" or suppressed(r,selected) for r in cal):
            raise ValueError("P255 ortak CALIB kabulü korunmadı")
        atomic_json(out/"train.json",dict(rows=train,summary=summary(train,selected),
                    agreed_targets=describe([r for r in train if r["shared_pair"]]),
                    crossfit=digest(P254/"crossfit.json")))
        atomic_json(out/"calibration.json",dict(total=72,rows=cal,summary=summary(cal,selected),
                    decisions=details,source=digest(P254/"calibration.json")))
        gate = {k:old[k] for k in ("model","thresholds","layers","key","features")}
        gate.update(phase="P255",code=digest(BASE/"model.py"),p254_gate=digest(P254/"gate.json"),
                    preparation=prep,veto=selected,train=digest(out/"train.json"),
                    calibration=digest(out/"calibration.json"),production_selected=False)
        atomic_json(out/"gate.json",gate)
        store_marker(marker,prep,[out/n for n in FIT_FILES])
    verified(marker,prep,FIT_FILES)
    tick("P255 · Komşu türü kararları sabitlendi")


def contrast(out,tick,rt):
    rows = extract(out,tick,"EK",calibration_items(extra=True),rt.router,rt.config)
    selected = rt.config["veto"]
    roles = Counter(json.loads(r["gold_key"])[-1] for r in rows if not suppressed(r,selected))
    return dict(diagnostic_only=True,total=82,rows=rows,summary=summary(rows,selected),
                p254_roles=Counter(json.loads(r["gold_key"])[-1] for r in rows),p255_roles=roles)
