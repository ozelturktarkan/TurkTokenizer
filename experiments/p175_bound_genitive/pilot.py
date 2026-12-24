"""Fit only on CALIB. Use saved TRAIN readings after inference and DEV for regression."""
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
import gzip
import json

from a23.runtime import Tokenizer as Runtime
from candidates_p21 import encodable
from context_p21 import prepare_text, signature
from experiments.p148_selector.run import equivalent
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p166_pair_local.run import SPLIT, read
from experiments.p175_bound_genitive.model import (
    ACC, BASE, MODEL_VERSION, POSS, ROOT, Proofs, Scorer, Tokenizer, load_gate, path, ranker, window)
from stable_p21 import digest

DATA = ROOT / "results_architecture_p21"
REVIEW = ROOT / "experiments/p174_parallel_infinitives/reviews/gideni-iyelik-puanlari-train.json"
MANDATORY = {"news_1748", "3.253.28"}
FOCUS = "bio_118"


@lru_cache(maxsize=1024)
def context(text):
    plan = prepare_text(text)
    return plan, signature(plan)


def proposals(split, scorer, proofs, codec, roles, exclusions, tick):
    chooser = ranker(scorer, proofs)
    data, changed_rows, signatures = [], [], {role:set() for role in roles}
    docs = {d:role for role, ds in roles.items() for d in ds}
    with gzip.open(DATA / (split+"-aligned-units.jsonl.gz"), "rt", encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            plan, sig = context(row["text"])
            if sig in exclusions:
                continue
            role = docs[row["document"]]
            if (split == "dev") != (role == "assessment"):
                raise ValueError("Belge rolü uyuşmuyor")
            signatures[role].add(sig)
            u = plan.units[row["unit"]]
            words, i = plan.words(u), u.index
            if (u.start, u.end, words[i]) != (row["start"], row["end"], row["raw"]):
                raise ValueError("Önbellek hedefi uyuşmuyor")
            old = row["decision"]
            if window(words, i) is None:
                new = proofs.unchanged(words, i, row)
                changed = False
            else:
                native = scorer.provider.candidates(row["raw"])
                if native["search_complete"] != row["search_complete"]:
                    raise ValueError("A1 araması uyuşmuyor")
                new = chooser.choose(words, i, native["paths"], codec)
                if not equivalent(chooser.last_old, old):
                    raise ValueError(f"P21 önbellek puanı uyuşmuyor {row['id']} {row['unit']}")
                changed = bool(new and proofs.resolve(row["raw"], new)[0])
                if chooser.last_guard:
                    changed_rows.append(dict(id=row["id"], unit=row["unit"], raw=row["raw"],
                        text=row["text"], role=role, changed=changed, witness=chooser.last_guard))
            correct = bool(new and row["gold_key"] and new["path"]["key"] == row["gold_key"])
            can_encode = bool(encodable(new["path"], codec)) if changed else row["encodable"]
            data.append((row, dict(row, decision=new, correct=correct, encodable=can_encode), changed))
    tick(split + " birimleri hazır", units=len(data), active=len(changed_rows))
    return data, changed_rows, signatures


def compare(data, baseline, gate):
    counts = Counter(units=len(data))
    changes = []
    for old, new, changed in data:
        arms = []
        for name, r, g in (("p21",old,baseline),("p175",new,gate)):
            d = r["decision"]
            answer = g.decide(r["raw"], d, r["search_complete"], r["encodable"])
            accept = bool(r["boundary"]["allowed"] and answer["accepted"])
            key = d["path"]["key"] if d else None
            correct = r["correct"]
            wrong = r["source_label_resolved"] and not correct
            arms.append((key,accept,correct,wrong))
            counts[name+"_selected_correct"] += int(correct)
            counts[name+"_accepted_correct"] += int(accept and correct)
            counts[name+"_accepted_mismatch"] += int(accept and wrong)
            counts[name+"_accepted_unknown"] += int(accept and not r["source_label_resolved"])
        (a, aa, ac, aw), (b, ba, bc, bw) = arms
        if not changed and (a, aa) != (b, ba):
            raise ValueError("Kapsam dışında seçim veya kabul değişti")
        counts["changed_scores"] += int(changed)
        counts["selection_losses"] += int(ac and not bc)
        counts["lost_correct_accepts"] += int(aa and ac and not (ba and bc))
        counts["added_wrong_accepts"] += int(ba and bw and not (aa and aw))
        counts["gained_correct_accepts"] += int(ba and bc and not (aa and ac))
        if (a,aa) != (b,ba):
            changes.append(dict(id=old["id"], unit=old["unit"], text=old["text"], gold=old["gold_key"],
                                old_key=a, new_key=b, old_accepted=aa, new_accepted=ba))
    return dict(counts), changes


def train_cases(review, old, live):
    evidence = []
    for row in review["rows"]:
        text, raw = row["text"], row["word"]
        plan, sig = context(text)
        j, = [n for n,u in enumerate(plan.units) if u.kind == "WORD" and text[u.start:u.end] == raw]
        u = plan.units[j]
        words, i = plan.words(u), u.index
        a = old.analyze_sentence(text)
        b = live.analyze_sentence(text)
        if (old.decode(a["input_ids"]) != text or live.decode(b["input_ids"]) != text or
                [(s["start"],s["end"]) for s in a["spans"]] != [(s["start"],s["end"]) for s in b["spans"]]):
            raise ValueError("Sınır veya geri çözüm değişti")
        left, right = a["spans"][j], b["spans"][j]
        original, proposed = left["proposal"]["path"]["key"], right["proposal"]["path"]["key"]
        if (sig != row["signature"] or json.loads(original) != row["p21_selected"] or
                left["admission"] != row["a2"] or left["route"] != row["route"]):
            raise ValueError("P174 TRAIN kaydı uyuşmuyor "+row["id"])
        keys = tuple(sorted({p["key"] for p in old.analyzer.candidates(raw)["paths"]}))
        baseline = old.scorer.score(words, i, keys)
        after, link = live.scorer.transform(words, i, keys, baseline)
        saved = {json.dumps(s["key"],ensure_ascii=False,separators=(",",":")):s for s in row["scores"]}
        if set(saved) != set(keys) or any(abs(saved[k][f]-getattr(baseline,f)[n]) > 1e-5
                for n,k in enumerate(keys) for f in ("total","local","context")):
            raise ValueError("P21 aday puanları uyuşmuyor "+row["id"])
        if keys[min(range(len(keys)), key=lambda n:(-after.total[n],keys[n]))] != proposed:
            raise ValueError("Canlı A3 ve puan dökümü uyuşmuyor")
        functional = [m for m,_ in path(proposed)[2] if m in (POSS,ACC)]
        unchanged = (after == baseline and left["proposal"]["path"] == right["proposal"]["path"] and
                     left["route"] == right["route"] and left["accepted_path"] == right["accepted_path"] and
                     left["input_ids"] == right["input_ids"] and
                     left["admission"] == {k:v for k,v in right["admission"].items() if k!="p175_branch"})
        evidence.append(dict(id=row["id"], text=text, word=raw, review_class=row["class"],
            baseline_key=original, pilot_key=proposed, functional_suffixes=functional, old_route=left["route"],
            new_route=right["route"], old_admission=left["admission"], new_admission=right["admission"],
            preserved=unchanged, link=link, keys=keys, before=asdict(baseline), after=asdict(after),
            margin=right["proposal"]["margin"]))
    return evidence


def execute(out, tick):
    from training_controls.architecture_p21.calibrate import train_fixed
    from training_controls.architecture_p21.gate_train import eligible
    review, split = read(REVIEW), read(SPLIT)
    roles = {k:set(split["documents"][k]) for k in ("fit","threshold","assessment")}
    def disjoint(sets):
        return sum(map(len, sets)) == len(set().union(*sets))
    if not disjoint(list(roles.values())):
        raise ValueError("Belge örtüşmesi")
    review_sigs = {r["signature"] for r in review["rows"]}
    exclusions = set(split["blocked_contexts"]) | review_sigs
    old = Runtime()
    scorer = Scorer(old.scorer, old.analyzer)
    proofs = Proofs(scorer)
    tick("CALIB · P175 aday puanları")
    cal, cal_links, cs = proposals("calib",scorer,proofs,old.codec,roles,exclusions,tick)
    summaries = {}
    for role in ("fit","threshold"):
        rows = [(r,c) for _,r,c in cal if r["document"] in roles[role]]
        if {r["document"] for r,_ in rows} != roles[role]:
            raise ValueError("Eksik CALIB belgesi")
        summaries[role] = dict(units=len(rows), changed=sum(c for _,c in rows),
            eligible_changed=sum(bool(c and eligible(r) and r["source_label_resolved"]) for r,c in rows))
    if cs["fit"] & cs["threshold"]:
        raise ValueError("CALIB metin örtüşmesi")
    tick("Modele özgü A2 eğitimi ve ayrı belgelerde eşik seçimi")
    _, model = train_fixed([r for _,r,_ in cal], read(DATA/"full-frequencies.json"),
                           lambda d:"fit" if d in roles["fit"] else "threshold")
    model.update(version=MODEL_VERSION, scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                 scope="P175_REUSED_CALIB_DOCUMENT_SPLIT", production_promoted=False)
    atomic_json(out/"admission-model.json", model)
    session = load_gate(scorer, out, proofs)
    calib_counts, calib_changes = compare(cal, old.gate, session.gate)
    del cal
    tick("DEV · seçim ve A2 gerilemeleri")
    dev, dev_links, ds = proposals("dev",scorer,proofs,old.codec,roles,exclusions,tick)
    if ({r["document"] for r,_,_ in dev} != roles["assessment"] or
            not disjoint([cs["fit"],cs["threshold"],ds["assessment"],review_sigs])):
        raise ValueError("Değerlendirme ayrımı bozuldu")
    dev_counts, dev_changes = compare(dev, old.gate, session.gate)
    atomic_json(out/"regressions.json",dict(calib=calib_changes,dev=dev_changes))
    atomic_json(out/"activations.json",dict(calib=cal_links,dev=dev_links))
    tick("TRAIN · gideni ve gerçek iyelikler")
    evidence = train_cases(review, old, Tokenizer(session))
    atomic_json(out/"train-evidence.json", evidence)
    focus, = [r for r in evidence if r["id"] == FOCUS]
    controls = {r["id"]:r["preserved"] and not r["link"] for r in evidence if r["id"] != FOCUS}
    if not MANDATORY <= controls.keys():
        raise ValueError("Zorunlu iyelik kontrolleri eksik")
    return dict(focus_acc=focus["functional_suffixes"] == [ACC], focus_route=focus["new_route"],
                focus_margin=focus["margin"], focus_gate=focus["new_admission"], focus_link=focus["link"],
                all_controls=controls, calib=calib_counts, dev=dev_counts, calibration_support=summaries,
                threshold=model["threshold"], fit_a2_id=session.fit_id, a2_id=session.gate.model_id,
                a3_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                sealed_test_read=False, production_changed=False,
                review_sha256=digest(REVIEW), document_and_exact_context_disjoint=True)
