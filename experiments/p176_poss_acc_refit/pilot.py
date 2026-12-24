from collections import Counter
from itertools import groupby

from a23.runtime import Tokenizer, checked_ranker
from candidates_p21 import encodable
from experiments.p148_selector.run import equivalent
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit.data import DATA, REVIEW, context, evaluation, partitions, read, training
from experiments.p176_poss_acc_refit.model import BASE, Scorer, fit, load_gate, parse, reference_id, target_id
from stable_p21 import digest
from training_controls.architecture_p21.data import Provider


def predict(rows, old, scorer):
    ranker = checked_ranker(scorer)
    predictions = []
    for row in rows:
        raw = row["raw"]
        active = scorer.active(raw)
        new, gold_id = row, None
        if active:
            plan,_ = context(row["text"])
            u = plan.units[row["unit"]]
            words = plan.words(u)
            native = scorer.provider.candidates(raw)
            if (words[u.index] != raw or (u.start,u.end) != (row["start"],row["end"]) or
                    not row["search_complete"] or row["reachable"] != any(
                        p["key"] == row["gold_key"] for p in native["paths"])):
                raise ValueError("Değerlendirme adayları uyuşmuyor")
            baseline = old.ranker.choose(words,u.index,native["paths"],old.codec)
            if not equivalent(baseline,row["decision"]):
                raise ValueError("P21 önbellek kararı uyuşmuyor")
            choice = ranker.choose(words,u.index,native["paths"],old.codec)
            new = dict(row,decision=choice,correct=choice["path"]["key"]==row["gold_key"],
                       encodable=encodable(choice["path"],old.codec))
            gold_id = reference_id(native,row["gold_key"],old.codec,raw)
        predictions.append((row,new,active,gold_id))
    return predictions


def decision(row, gate):
    result = gate.decide(row["raw"],row["decision"],row["search_complete"],row["encodable"])
    return bool(result["accepted"] and row["boundary"]["allowed"]), result["risk_score"]


def threshold(items, wrong_budget, unknown_budget):
    # Higher cutoffs win ties. An empty feasible selection is represented by None.
    best, cutoff = (0,0,0), None
    correct = wrong = unknown = 0
    for score, entries in groupby(sorted(items,key=lambda p:-p[0]),key=lambda p:p[0]):
        for _,known,ok in entries:
            correct += ok
            wrong += known and not ok
            unknown += not known
        if wrong > wrong_budget or unknown > unknown_budget:
            break
        quality = (correct,-wrong,-unknown)
        if quality > best:
            best, cutoff = quality, score
    return cutoff


def calibrate(cal, roles, old, scorer):
    from confidence_p21 import Gate
    from training_controls.architecture_p21.calibrate import train_fixed
    scoped = [(a,b) for a,b,active,_ in cal if active]
    _, model = train_fixed([b for _,b in scoped],read(DATA/"full-frequencies.json"),
                           lambda d:"fit" if d in roles["fit"] else "threshold")
    # Use the same score function and inclusive comparison as live admission.
    probe = Gate()
    probe.model = dict(model,threshold=0.)
    items, wrong, unknown = [], 0, 0
    support = Counter()
    for a,b in scoped:
        role = "fit" if a["document"] in roles["fit"] else "threshold"
        support[role+"_units"] += 1
        if role == "fit":
            continue
        accepted,_ = decision(a,old.gate)
        wrong += bool(accepted and a["source_label_resolved"] and not a["correct"])
        unknown += bool(accepted and not a["source_label_resolved"])
        eligible,score = decision(b,probe)
        if eligible:
            items.append((score,b["source_label_resolved"],b["correct"]))
    cutoff = threshold(items,wrong,unknown)
    model.update(version="P176-PAIRED-A2-1",scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                 threshold=cutoff,threshold_policy="max_correct_under_P21_wrong_and_unknown_counts",
                 scope="SAME_ROOT_POSS_ACC_CALIB_ONLY",production_promoted=False)
    return model,dict(support,threshold_eligible=len(items),wrong_budget=wrong,unknown_budget=unknown)


def measure(rows, old, gate):
    arms = {"P21":Counter(),"P176":Counter()}
    paired, details = Counter(), []
    for a,b,active,ref in rows:
        observations = []
        for name,row,g in (("P21",a,old.gate),("P176",b,gate)):
            accepted,score = decision(row,g)
            d = row["decision"]
            chosen = d["path"] if d else None
            key = chosen["key"] if chosen else None
            correct = row["correct"]
            wrong = accepted and row["source_label_resolved"] and not correct
            unknown = accepted and not row["source_label_resolved"]
            c = arms[name]
            c["units"] += 1
            c["selected_correct"] += correct
            c["accepted_correct"] += accepted and correct
            c["wrong"] += wrong
            c["unknown"] += unknown
            emitted = target_id(chosen,old.codec,row["raw"]) if active and accepted else None
            id_ok = ref is not None and emitted == ref
            strict_ok = id_ok and correct
            if active:
                c["scoped"] += 1
                c["scoped_selected_correct"] += correct
                c["scoped_accepted_wrong"] += wrong
                c["ID_resolved"] += ref is not None
                c["ID_unresolved"] += ref is None
                c["accepted_ID_only_correct"] += id_ok
                c["accepted_ID_and_path_correct"] += strict_ok
                c["accepted_ID_mismatch"] += accepted and ref is not None and emitted != ref
                if ref is not None:
                    side = parse(row["gold_key"])[2][-1][0]
                    c[side+"_denominator"] += 1
                    c[side+"_accepted_ID_and_path_correct"] += strict_ok
            observations.append(dict(key=key,accepted=accepted,score=score,emitted_id=emitted,
                                     wrong=wrong,unknown=unknown,strict_id=strict_ok))
        before,after = observations
        if not active and before != after:
            raise ValueError("Kapsam dışında P21 değişti")
        paired["new_wrong"] += after["wrong"] and not before["wrong"]
        paired["removed_wrong"] += before["wrong"] and not after["wrong"]
        paired["IDs_gained"] += after["strict_id"] and not before["strict_id"]
        paired["IDs_lost"] += before["strict_id"] and not after["strict_id"]
        if active:
            details.append(dict(id=a["id"],unit=a["unit"],document=a["document"],raw=a["raw"],
                text=a["text"],gold_key=a["gold_key"],reference_suffix_id=ref,P21=before,P176=after))
    return dict(P21=dict(arms["P21"]),P176=dict(arms["P176"]),paired=dict(paired)),details


def diagnostic(old, live):
    checks = []
    for r in read(REVIEW)["rows"]:
        text = r["text"]
        original = old.analyze_sentence(text)
        pilot = live.analyze_sentence(text)
        if old.decode(original["input_ids"]) != text or live.decode(pilot["input_ids"]) != text:
            raise ValueError("Kayıpsız kodlama bozuldu")
        spans = [(a,b) for a,b in zip(original["spans"],pilot["spans"],strict=True) if a["raw"]==r["word"]]
        (a,b), = spans
        if json_key(a) != r["p21_selected"] or a["route"] != r["route"]:
            raise ValueError("Eski TRAIN kontrolü uyuşmuyor")
        keys = [json_key(s) for s in (a,b)]
        accepted_ids = [s["input_ids"][-1] if s["route"]=="MORPH" and
                        old.codec.entries[s["input_ids"][-1]]["kind"]=="AFFIX" else None for s in (a,b)]
        checks.append(dict(id=r["id"],raw=r["word"],review_class=r["class"],active=live.scorer.active(r["word"]),
            P21=dict(path=keys[0],route=a["route"],last_affix_id=accepted_ids[0]),
            P176=dict(path=keys[1],route=b["route"],last_affix_id=accepted_ids[1])))
    return checks


def json_key(span):
    import json
    return json.loads(span["proposal"]["path"]["key"])


def execute(out,tick):
    roles, blocked = partitions()
    tick("Özgün TRAIN yolları ve fiziksel ek ID’leri denetleniyor")
    old = Tokenizer()
    provider = Provider({})
    provider.live = old.analyzer
    train, audit = training(provider,old.codec,roles,blocked)
    atomic_json(out/"training.json",dict(audit=audit,rows=train))
    tick("A3 sıfır ağırlıklarla eğitiliyor", examples=len(train))
    model = fit(train)
    model.update(code=digest(BASE/"model.py"),a1_contract_id=old.a1_contract_id,training_sha256=digest(out/"training.json"))
    atomic_json(out/"scorer.json",model)
    scorer = Scorer(old.scorer,provider,out/"scorer.json")
    train_sigs = {r["signature"] for r in train}
    tick("CALIB · yeni A3 önerileri")
    raw,_ = evaluation("calib",roles,blocked,train_sigs)
    cs = {role:{context(r["text"])[1] for r in raw if r["document"] in roles[role]} for role in ("fit","threshold")}
    if cs["fit"] & cs["threshold"]:
        raise ValueError("CALIB bölümlerinde aynı metin")
    cal = predict(raw,old,scorer)
    tick("A2 eğitimi ve ayrı CALIB belgelerinde eşik seçimi")
    admission, support = calibrate(cal,roles,old,scorer)
    atomic_json(out/"admission-model.json",admission)
    gate = load_gate(scorer,out/"admission-model.json")
    cal_results = {}
    for role in ("fit","threshold"):
        cal_results[role],_ = measure([row for row in cal if row[0]["document"] in roles[role]],old,gate)
    measured = cal_results["threshold"]["P176"]
    if (measured.get("scoped_accepted_wrong",0)>support["wrong_budget"] or
            measured["unknown"]>cal_results["threshold"]["P21"]["unknown"]):
        raise ValueError("A2 eşik denetimi başarısız")
    del cal,raw
    tick("Kilitli eşikle DEV · P21 ve P176 ek ID çıktıları")
    raw, ds = evaluation("dev",roles,blocked,train_sigs)
    if ds & (cs["threshold"]|cs["fit"]):
        raise ValueError("CALIB ve DEV metinleri örtüşüyor")
    dev, details = measure(predict(raw,old,scorer),old,gate)
    atomic_json(out/"dev-id-decisions.json",details)
    tick("Canlı TRAIN karşı örnekleri ve çıktı karşılaştırması")
    live = Tokenizer(scorer,gate)
    controls = diagnostic(old,live)
    atomic_json(out/"controls.json",controls)
    # Check actual emitted IDs via the normal entry point on representatives of
    # both routes and of changed outcomes, without choosing a model on DEV.
    tested = set()
    for row in details:
        p = row["P176"]
        category = (p["accepted"],p["strict_id"],p["key"] != row["P21"]["key"])
        if category in tested:
            continue
        result = live.analyze_sentence(row["text"])
        span = result["spans"][row["unit"]]
        if (span["proposal"]["path"]["key"] != p["key"] or (span["route"]=="MORPH") != p["accepted"] or
                (p["emitted_id"] is not None and span["input_ids"][-1] != p["emitted_id"]) or
                live.decode(result["input_ids"]) != row["text"]):
            raise ValueError("Canlı çıktı ölçümle uyuşmuyor")
        tested.add(category)
    before,after = dev["P21"],dev["P176"]
    success = (after.get("accepted_ID_and_path_correct",0)>before.get("accepted_ID_and_path_correct",0)
               and after["wrong"]<=before["wrong"] and after["unknown"]<=before["unknown"]
               and after.get("accepted_ID_mismatch",0)<=before.get("accepted_ID_mismatch",0))
    return dict(dev=dev,calib=cal_results,calibration_support=support,threshold=admission["threshold"],
                train=audit,a1=old.a1_contract_id,a3=scorer.model_id,a2=gate.model_id,
                verdict="ÖLÇÜT KARŞILANDI" if success else "ÖLÇÜT KARŞILANMADI",production_changed=False,
                assessment="reused_DEV_reference_agreement",live_dev_checks=len(tested))
