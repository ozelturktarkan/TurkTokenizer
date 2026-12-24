from collections import Counter, defaultdict

from candidates_p21 import encode_path
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context, label
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p185_plural_owner import model
from experiments.p185_plural_owner.checks import controls


def archived():
    parent = model.PARENT
    base = read(parent/"result.json")
    ledger = read(parent/"dev-acilanlar.json")
    review = read(parent/"inceleme-214.json")
    units = {(r["id"], r["unit"]): r for r in ledger["units"]}
    states = {(r["id"], r["unit"]): r["states"] for r in ledger["source_changes"]}
    if (len(units) != len(ledger["units"]) or len(states) != len(ledger["source_changes"])
            or set(units) != set(states) or len(units) != 4
            or base["source"]["P181D"]["bpe"] - base["source"]["P184"]["bpe"] != len(units)
            or any(r["reason"] != model.ADMISSION or not r["accepted"] for r in units.values())
            or Counter(tuple(s) for s in states.values()) != {("bpe","correct"): 3, ("bpe","wrong"): 1}):
        raise ValueError("P184 tam açılış dökümü uyuşmuyor")
    if (len(review) != 214 or len({(r["id"], r["unit"]) for r in review}) != len(review)
            or {(r["id"], r["unit"]) for r in review if r["accepted"]} !=
               {k for k,s in states.items() if s[1] == "correct"}):
        raise ValueError("P184 incelemesi ile üç kazanım eşleşmedi")
    return base, units, states, review


def calib_audit(parent, child, base):
    # Frozen threshold documents are an audit only. There is no fit or threshold search.
    plan = plan_and_verify()
    docs = set(plan["threshold_documents"])
    engine = parent.ranker.parent.engine
    rows = []
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if r["document"] not in docs:
            continue
        if sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB belge bağlamı uyuşmuyor")
        if not r["boundary"]["allowed"] or not r["search_complete"]:
            continue
        d, can = engine.decisions(r)
        if not d or not can:
            continue
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        words = ctx.words(u)
        d = parent.ranker.evidence.attach(words, u.index, d)
        if model.p184.MARK not in d:
            continue
        old = parent.gate.decide(r["raw"], d, True, can)
        if not old["accepted"] or old["reason"] != model.ADMISSION:
            continue
        overlay = child.ranker.evidence.attach(words, u.index, d)
        new = child.gate.decide(r["raw"], overlay, True, can)
        category = (label(d["path"]["key"] == r["gold_key"], r["source_label_resolved"])
                    if r["source_alignment"] == "EXACT_WORD" else "unaligned")
        rows.append(dict(id=r["id"], unit=r["unit"], word=r["raw"], outcome=category, kept=new == old,
                         reason=new["reason"], witness=overlay.get(model.MARK)))
    if Counter(r["outcome"] for r in rows) != base["calibration"]["P180_BPE/linked_pair"]:
        raise ValueError("P184 CALIB kabul sayımı tekrarlanamadı")
    return rows


def compare_sentences(parent, child, units, states):
    by_text = defaultdict(dict)
    for k, r in units.items():
        by_text[r["text"]][r["unit"]] = k
    results = {}
    for text, positions in by_text.items():
        before = parent.analyze_sentence(text)
        after = child.analyze_sentence(text)
        if any(parent.decode(doc["input_ids"]) != text for doc in (before, after)):
            raise ValueError("Canlı geri çözüm uyuşmuyor")
        for j, (a,b) in enumerate(zip(before["spans"], after["spans"], strict=True)):
            d = b["proposal"]
            w = d.get(model.MARK) if d else None
            proposal = {k:v for k,v in d.items() if k != model.MARK} if d else d
            if proposal != a["proposal"] or (a["start"], a["end"], a["raw"]) != (b["start"], b["end"], b["raw"]):
                raise ValueError("A3 yolu, puanı veya sözcük sınırı değişti")
            if j not in positions:
                if a["reason"] == model.ADMISSION or (a["route"], a["reason"], a["input_ids"]) != (
                        b["route"], b["reason"], b["input_ids"]):
                    raise ValueError("P184 açılışları dışında karar değişti")
                continue
            k = positions[j]
            r = units[k]
            if (a["route"], a["reason"], a["raw"], proposal["path"]["key"], a["input_ids"][-1]) != (
                    "MORPH", model.ADMISSION, r["word"], r["key"], r["emitted_id"]):
                raise ValueError("P184 canlı kabulü arşivle uyuşmuyor")
            if encode_path(proposal["path"], parent.codec, r["word"]) != a["input_ids"]:
                raise ValueError("P184 fiziksel yol uyuşmuyor")
            veto = b["route"] == "BPE"
            if veto:
                if not w or b["reason"] != model.VETO or b["input_ids"] != parent.codec.encode_bytes(r["word"].encode("utf8")):
                    raise ValueError("Çekimserlik veya BPE çıktısı hatalı")
            elif a["input_ids"] != b["input_ids"] or a["admission"] != b["admission"]:
                raise ValueError("Korunan yolun ID dizisi veya kabulü değişti")
            results[k] = dict(id=k[0], unit=j, token=r["token"], word=r["word"], text=text, P184_outcome=states[k][1],
                              key=r["key"], reference=r["reference"], witness=w, veto=veto, P185_reason=b["reason"],
                              P184_ids=a["input_ids"], P185_ids=b["input_ids"],
                              kept_suffix_id=None if veto else b["input_ids"][-1])
    if set(results) != set(units):
        raise ValueError("Dört canlı açılış eşlenemedi")
    return results


def execute(out, tick):
    base, units, states, review = archived()
    tick("Dondurulmuş P184 kapısını ve P185 vetosunu yükle")
    parent = model.p184.tokenizer(model.PARENT)
    child = model.overlay(parent)
    examples = controls(parent.analyzer, parent.codec)
    tick("Ayrı CALIB belgelerinde önceki doğru kabulleri denetle")
    cal = calib_audit(parent, child, base)
    tick("Dört DEV açılışını iki canlı kapı ve sabit A3 ile karşılaştır")
    changes = compare_sentences(parent, child, units, states)
    # Every P185 change requires ADMISSION. P184's receipt exhaustively lists
    # all four such admissions at unit AND source level, including split accounting.
    totals = dict(base["source"]["P184"])
    for row in changes.values():
        if row["veto"]:
            totals[row["P184_outcome"]] -= 1
            totals["bpe"] += 1
    cohorts = {}
    for name, group in base["cohorts"].items():
        matches = [r for r in review if r["cohort"] == name]
        survivors = [r for r in matches if r["accepted"] and not changes[(r["id"], r["unit"])]["veto"]]
        cohorts[name] = dict(total=len(matches), accepted=len(survivors))
        if len(matches) != group["total"]:
            raise ValueError("P183 paydası uyuşmuyor")
    target, = [r for r in changes.values() if r["P184_outcome"] == "wrong"]
    blocked = bool(target["veto"] and target["witness"]["rival"] == target["reference"])
    kept = sum(r["P184_outcome"] == "correct" and not r["veto"] for r in changes.values())
    cal_kept = sum(r["kept"] for r in cal)
    passed = blocked and kept == 3 and cal_kept == len(cal) and cohorts["suspect"]["accepted"] == 0
    atomic_json(out/"decisions.json", dict(dev=list(changes.values()), calib=cal, synthetic_controls=examples))
    return dict(source={**base["source"], "P185":totals}, cohorts=cohorts, target_withheld=blocked,
                gains_retained=kept, calib_retained=cal_kept, calib_total=len(cal), pilot_criterion_met=passed,
                decisions=list(changes.values()), synthetic_count=len(examples), a1=child.a1_contract_id, a3=child.scorer.model_id,
                parent_gate=parent.gate.model_id, gate=child.gate.model_id)


def report(r):
    lines = ["# P185 · Açık çoğul tamlayan ve tekil iyelik", "",
             "Hedefte tekil iyelik BPE’ye döndü." if r["target_withheld"] else "Hedefte beklenen veto görülmedi.",
             f"P184’ün üç doğru kazanımından {r['gains_retained']} tanesi aynı fiziksel ID dizisiyle korundu. "
             f"CALIB’de {r['calib_retained']}/{r['calib_total']} önceki kabul korundu.", "",
             "| DEV sözcüğü | Önceki kabul | P185 | Yayımlanan son ek ID |",
             "|---|---|---|---:|"]
    for d in r["decisions"]:
        lines.append(f"| {d['word']} ({d['id']}) | {d['P184_outcome']} | "
                     f"{'BPE' if d['veto'] else 'Morfoloji'} | {d['kept_suffix_id'] or '—'} |")
    lines += ["", "| 23.478 DEV sözcüğü | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş |",
              "|---|---:|---:|---:|---:|---:|"]
    for arm,c in r["source"].items():
        lines.append(f"| {arm} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | {c['split']} |")
    verdict = "karşılandı" if r["pilot_criterion_met"] else "karşılanmadı"
    lines += ["", f"Pilot ölçütü {verdict}. P183 incelemesindeki 53 şüpheli yolda "
              f"{r['cohorts']['suspect']['accepted']} kabul var. "
              "Dört açılış canlı girişten karşılaştırıldı. Diğer DEV kararları kapsam gereği P184 makbuzundan taşındı. "
              f"Bağ kuralı ayrıca {r['synthetic_count']} kurmaca bağlamda denetlendi. "
              "Bu sonuç daha önce incelenmiş DEV’de ölçüldü. Kararlı sürüm P21."]
    return "\n".join(lines)+"\n"
