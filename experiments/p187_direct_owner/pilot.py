from collections import Counter
from functools import lru_cache

from context_p21 import MORPH_KINDS
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p186_plural_selector import model as prior
from experiments.p186_plural_selector.pilot import outcome
from experiments.p187_direct_owner import model
from experiments.p187_direct_owner.calibration import calibrate
from stable_p21 import ROOT, digest

AUDIT = prior.BASE/"BASKA-TRAIN-COGUL-SAHIP-INCELEMESI.json"


def targets():
    rows = read(AUDIT)["matches"]
    lookup = {(r["file"], r["id"], r["token"]): r for r in rows}
    if len(lookup) != 18 or len(rows) != 18 or sum(r["P185_accepted"] for r in rows) != 13:
        raise ValueError("18 TRAIN hedefi veya 13 yanlış kabul paydası uyuşmuyor")
    for filename in sorted({r["file"] for r in rows}):
        for doc, meta, tokens in blocks(ROOT/filename):
            for t in tokens:
                r = lookup.pop((filename, meta["sent_id"], t[0]), None)
                if r is None:
                    continue
                text = meta["text"]
                offsets = aligned(text, tokens)
                expected = {"Case=Nom", "Number=Plur", "Number[psor]=Plur", "Person[psor]=3"}
                if (text != r["text"] or r["document"] != r["source"]+":"+(doc or "all") or
                        offsets.get(t[0]) != (r["start"], r["end"]) or t[3] != "NOUN" or
                        not expected <= set(t[5].split("|")) or
                        model.p185.parse(r["reference"])[0] != model.form(t[2]) or
                        model.p185.plural_alternative(r["selected"]) != r["reference"]):
                    raise ValueError("TRAIN kök, tam yol veya sözcük aralığı uyuşmuyor")
                owners = {o["token"] for o in r["owners"]}
                arcs = [o for o in tokens if o[0] in owners and o[6:8] == [t[0], "nmod:poss"]
                        and {"Case=Gen", "Number=Plur"} <= set(o[5].split("|"))]
                if not owners or len(arcs) != len(owners):
                    raise ValueError("TRAIN doğrudan çoğul tamlayan bağı uyuşmuyor")
                r["owner_offsets"] = [offsets[o[0]] for o in arcs]
    if lookup:
        raise ValueError("TRAIN kaynak satırları eksik")
    return rows


def state(span, codec):
    d = span["proposal"]
    key = d["path"]["key"] if d else None
    physical = None
    if key and model.p185.parse(key)[2]:
        physical = model.p185.target_id(d["path"], codec, span["raw"])
    return dict(key=key, route=span["route"], ids=span["input_ids"], selected_id=physical,
                reason=span["reason"], witness=d.get(model.MARK) if d else None)


def comparator(parent, child):
    @lru_cache(maxsize=8)
    def compare(text):
        left, right = [], []
        a, b = (engine.analyze_sentence(text) for engine in (parent, child))
        if any(parent.decode(doc["input_ids"]) != text for doc in (a, b)):
            raise ValueError("Geri çözüm metni değişti")
        for old, new in zip(a["spans"], b["spans"], strict=True):
            if any(old[k] != new[k] for k in ("raw", "start", "end", "boundary")):
                raise ValueError("P21 sınırları değişti")
            was, now = state(old, parent.codec), state(new, parent.codec)
            w = now["witness"]
            if w:
                if (was["key"] != w["key"] or was["selected_id"] != w["singular_id"] or
                        now["key"] != w["rival"] or now["selected_id"] != w["plural_id"] or
                        (now["route"] == "MORPH" and now["ids"][-1] != w["plural_id"])):
                    raise ValueError("Yayımlanan veya seçilen fiziksel yol uyuşmuyor")
            elif was != now or old["proposal"] != new["proposal"] or old["admission"] != new["admission"]:
                raise ValueError("Kapsam dışı P185 kararı değişti")
            left.append(was)
            right.append(now)
        return left, right
    return compare


def focus_evaluation(rows, compare, scorer):
    details, counts = [], {"old_wrong_accept": Counter(), "old_bpe": Counter()}
    for r in rows:
        ctx = context(r["text"])
        j = r["unit"]
        u = ctx.units[j]
        old, new = (arm[j] for arm in compare(r["text"]))
        if ((u.start, u.end) != (r["start"], r["end"]) or
                (old["key"], old["selected_id"], old["route"] == "MORPH") !=
                (r["selected"], r["singular_id"], r["P185_accepted"]) or
                (old["route"] == "MORPH" and old["ids"][-1] != r["singular_id"])):
            raise ValueError("P185 arşivi canlı hedef kararıyla uyuşmuyor "+r["id"])
        w = new["witness"]
        proof, explanation = scorer.inspect(ctx.words(u), u.index, old["key"])
        if proof != w:
            raise ValueError("A3 kapsam tanısı canlı kararı yeniden üretmedi")
        linked = False
        if w:
            owner, = [v for v in ctx.units if v.group == u.group and v.index == w["owner_index"]]
            linked = (owner.start, owner.end) in r["owner_offsets"]
        correct = new["key"] == r["reference"] and new["selected_id"] == r["plural_id"]
        status = "bpe" if new["route"] == "BPE" else ("correct_accept" if correct else "wrong_accept")
        group = "old_wrong_accept" if r["P185_accepted"] else "old_bpe"
        c = counts[group]
        c["total"] += 1
        c[status] += 1
        c["a3_correct"] += int(correct)
        c["wrong_link"] += int(bool(w) and not linked)
        details.append(dict(document=r["document"], id=r["id"], unit=j, text=r["text"], word=r["word"],
                            group=group, reference=r["reference"], expected_id=r["plural_id"], P185=old, P187=new,
                            source_owners=r["owners"], owner_verified=linked if w else None, a3_reason=explanation, outcome=status))
    return counts, details


def regression(plan, compare):
    archive = read(prior.PARENT/"decisions.json")
    protected = {(r["id"], r["unit"]): r for r in archive["dev"] if not r["veto"]}
    cal_targets = {(r["id"], r["unit"]): r for r in archive["calib"]}
    kept, cal = [], []
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        item = cal_targets.get((r["id"], r["unit"]))
        if item:
            old, new = (arm[r["unit"]] for arm in compare(r["text"]))
            if old["route"] != "MORPH" or old["key"] != r["gold_key"] or old["reason"] != item["reason"]:
                raise ValueError("P185 CALIB kontrolü uyuşmuyor")
            cal.append(dict(word=r["raw"], kept=old == new))
    baseline = read(prior.PARENT/"result.json")["source"]["P185"]
    totals, affected, changed = Counter(baseline), {}, []
    checked = set()
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        sid, j = r["id"], r["unit"]
        if r["document"] not in plan["dev_documents"] or sig(r["text"]) != plan["context_by_id"][sid]:
            raise ValueError("DEV belgesi veya bağlamı değişti")
        ctx = context(r["text"])
        u = ctx.units[j]
        item = protected.get((sid, j))
        if not item and (u.kind not in MORPH_KINDS or model.owner_position(ctx.words(u), u.index) is None):
            continue
        if sid not in checked:
            checked.add(sid)
            arms = compare(r["text"])
            if any(s["witness"] for s in arms[1]):
                affected[sid] = arms
        old, new = (arm[j] for arm in (affected.get(sid) or compare(r["text"])))
        if item:
            if (old["route"], old["ids"], old["key"]) != ("MORPH", item["P185_ids"], item["reference"]):
                raise ValueError("P185 kazanımının fiziksel ID dizisi arşivle uyuşmuyor")
            kept.append(dict(id=sid, word=r["raw"], P185=old, P187=new, kept=old == new))
        if new["witness"]:
            changed.append(dict(id=sid, unit=j, word=r["raw"], reference=r["gold_key"], P185=old, P187=new))
    if len(kept) != len(protected) or len(kept) != 3 or len(cal) != len(cal_targets) or len(cal) != 4:
        raise ValueError("P185 koruma kayıtları eksik")
    changes = Counter()
    partial_openings = 0
    n = 0
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        n += 1
        if r["id"] not in affected:
            continue
        (a, pa), (b, pb) = [outcome(r, states) for states in affected[r["id"]]]
        totals["partial_morph"] += pb - pa
        partial_openings += int(pb > pa)
        if a != b:
            totals[a] -= 1
            totals[b] += 1
            changes[a+"->"+b] += 1
    if totals["words"] != n:
        raise ValueError("DEV kaynak sözcüğü paydası değişti")
    regressions = sum(v for k, v in changes.items() if k.startswith("correct->") or k.endswith(("->wrong","->unknown")))
    bad_swaps = sum(r["P185"]["route"] == r["P187"]["route"] == "MORPH" and
                    r["P187"]["key"] != r["reference"] for r in changed)
    review = read(prior.p185.PARENT/"inceleme-214.json")
    risk = Counter()
    for r in review:
        if r["cohort"] not in ("suspect", "open_reading"):
            continue
        accepted = r["accepted"]
        if r["id"] in affected:
            old, new = (arm[r["unit"]] for arm in affected[r["id"]])
            if (old["route"] == "MORPH") != accepted:
                raise ValueError("İncelenmiş P185 kontrolü arşivle uyuşmuyor")
            accepted = new["route"] == "MORPH"
        risk[r["cohort"]] += accepted
    return dict(P185=baseline, P187=totals, movements=changes, protected=kept, calib_controls=cal,
                partial_openings=partial_openings, review_accepts=risk,
                dev_path_changes=changed, dev_sentences_checked=len(checked), regressions=regressions,
                wrong_published_replacements=bad_swaps)


def execute(out, tick):
    rows, plan = targets(), plan_and_verify()
    parent = model.p185.tokenizer()
    scorer = model.Scorer(parent)
    tick("A2 için özgün TRAIN, CALIB-fit ve ayrı CALIB-eşik belgeleri")
    cfg, evidence = calibrate(parent, scorer, plan, rows)
    atomic_json(out/"calib-evidence.json", evidence)
    cfg.update(identity=model.identity(parent, scorer), evidence=digest(out/"calib-evidence.json"))
    gate = out/"gate.json"
    atomic_json(gate, cfg)
    frozen = digest(gate)
    child = model.bind(parent, scorer, gate)
    compare = comparator(parent, child)
    tick("18 TRAIN hedefinde tekil yol, çoğul yol ve A2 yayımı")
    counts, details = focus_evaluation(rows, compare, scorer)
    tick("Üç P185 kazanımı, dört CALIB kontrolü ve DEV değişimleri")
    reg = regression(plan, compare)
    if digest(gate) != frozen:
        raise ValueError("Değerlendirme sırasında A2 değişti")
    atomic_json(out/"decisions.json", dict(targets=details, regression=reg))
    passed = (counts["old_wrong_accept"]["correct_accept"] > 0 and not counts["old_bpe"]["wrong_accept"]
              and not any(c["wrong_link"] for c in counts.values()) and not reg["regressions"]
              and not reg["wrong_published_replacements"] and not reg["partial_openings"] and not any(reg["review_accepts"].values())
              and all(r["kept"] for r in reg["protected"]+reg["calib_controls"]))
    return dict(targets=counts, regression=reg, calibration=cfg, a2=child.gate.model_id, pilot_criterion_met=passed)


def report(result):
    reg = result["regression"]
    lines = ["# P187 · Doğrudan çoğul tamlayan", "",
             "| P185 başlangıcı | Hedef | A3 tam yol doğru | A2 doğru kabul | A2 uyuşmaz kabul | BPE |",
             "|---|---:|---:|---:|---:|---:|"]
    for group, title in (("old_wrong_accept","Yanlış kabul"), ("old_bpe","BPE")):
        c = result["targets"][group]
        lines.append("| "+" | ".join([title]+[str(c.get(k,0)) for k in
                     ("total","a3_correct","correct_accept","wrong_accept","bpe")])+" |")
    c = result["targets"]["old_wrong_accept"]
    lines += ["", f"13 eski yanlış kabulün **{c.get('correct_accept',0)}** tanesi doğru fiziksel ek ID’siyle yayımlandı. "
              f"{c.get('bpe',0)} tanesi BPE’ye döndü. Bunlar doğru kabul sayımının dışında.",
              "", "| A2 kolu | TRAIN doğru / toplam | CALIB-fit | CALIB-eşik | Karar |",
              "|---|---:|---:|---:|---|"]
    cfg = result["calibration"]
    for group, counts in cfg["counts"].items():
        cells = [f"{counts[k].get('correct',0)}/{sum(counts[k].values())}" for k in ("train","fit","threshold")]
        lines.append("| "+" | ".join([group,*cells,cfg["reasons"][group]])+" |")
    kept = sum(r["kept"] for r in reg["protected"])
    cal = sum(r["kept"] for r in reg["calib_controls"])
    links = sum(c["wrong_link"] for c in result["targets"].values())
    verdict = "karşılandı" if result["pilot_criterion_met"] else "karşılanmadı"
    lines += ["", f"Üç kazanımda aynı kabul ve ID dizisi **{kept}/3**, CALIB kontrolleri **{cal}/4**. "
              f"18 hedefte kaynakla uyuşmayan tamlayan bağlantısı **{links}**. "
              f"53 şüpheli yolda {reg['review_accepts']['suspect']}, 25 açık okumada {reg['review_accepts']['open_reading']} kabul.",
              "", "| DEV | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for arm in ("P185","P187"):
        lines.append("| "+" | ".join([arm]+[str(reg[arm][k]) for k in
                     ("correct","wrong","unknown","bpe","split","partial_morph")])+" |")
    lines += ["", f"Pilot ölçütü **{verdict}**. 18 TRAIN hedefi tasarım örneğidir. DEV daha önce incelenmiştir."]
    return "\n".join(lines)+"\n"
