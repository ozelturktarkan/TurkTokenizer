from collections import Counter
from functools import lru_cache

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit.model import target_id
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context, label
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p186_plural_selector import model
from experiments.p186_plural_selector.calibration import calibrate
from stable_p21 import digest


def span_state(span, codec):
    d = span["proposal"]
    changed = d.get(model.MARK) if d else None
    key = d["path"]["key"] if d else None
    suffix = target_id(d["path"], codec, span["raw"]) if key and model.parse(key)[2] else None
    return dict(key=key, route=span["route"], reason=span["reason"], ids=span["input_ids"],
                selected_suffix=suffix, score=d["score"] if d else None, margin=d["margin"] if d else None, witness=changed)


def outcome(row, states):
    status = row["runtime_status"]
    if status == "SPLIT_SOURCE_TOKEN":
        return "split", int(any(states[j]["route"] == "MORPH" for j in row["overlapping_units"]))
    if status == "EXACT_MORPH":
        span = states[row["unit"]]
        if span["route"] == "MORPH":
            return label(span["key"] == row["gold_key"], row["source_label_resolved"]), 0
    return "bpe", 0


def evaluate(parent, child, plan, out):
    archive = read(model.PARENT/"decisions.json")
    baseline = read(model.PARENT/"result.json")
    tracked = {(r["id"],r["unit"]):r for r in archive["dev"]}
    review = {(r["id"],r["unit"]):r for r in read(model.p185.PARENT/"inceleme-214.json")}
    if len(tracked) != 4 or len(review) != 214 or not baseline["pilot_criterion_met"]:
        raise ValueError("P185 başlangıç kayıtları uyuşmuyor")

    @lru_cache(maxsize=8)
    def compare(text):
        old = parent.analyze_sentence(text)
        new = child.analyze_sentence(text)
        if any(parent.decode(doc["input_ids"]) != text for doc in (old,new)):
            raise ValueError("Canlı geri çözüm uyuşmuyor")
        left, right = [], []
        for a,b in zip(old["spans"], new["spans"], strict=True):
            if (a["raw"],a["start"],a["end"]) != (b["raw"],b["start"],b["end"]):
                raise ValueError("P21 sınırları değişti")
            was, now = span_state(a, parent.codec), span_state(b, parent.codec)
            if now["witness"]:
                w = now["witness"]
                if (was["key"] != w["key"] or now["key"] != w["rival"] or now["selected_suffix"] != w["plural_id"] or
                        (now["route"] == "MORPH" and now["ids"][-1] != w["plural_id"])):
                    raise ValueError("Canlı A3 seçimi veya yayımlanan ek ID uyuşmuyor")
            elif a["proposal"] != b["proposal"] or a["admission"] != b["admission"] or was != now:
                raise ValueError("Kapsam dışında P185 yolu, puanı veya yayımı değişti")
            left.append(was)
            right.append(now)
        return left, right

    cal_controls = {(r["id"],r["unit"]):r for r in archive["calib"]}
    cal = []
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        k = r["id"],r["unit"]
        if k not in cal_controls:
            continue
        old, new = compare(r["text"])
        a,b = old[k[1]],new[k[1]]
        if a["route"] != "MORPH" or a["key"] != r["gold_key"] or a["reason"] != cal_controls[k]["reason"]:
            raise ValueError("P185 CALIB kontrolü yeniden üretilemedi")
        cal.append(dict(id=k[0], unit=k[1], word=r["raw"], kept=a == b))
    if len(cal) != len(cal_controls) or len(cal) != 4:
        raise ValueError("CALIB kontrolleri eksik")

    # The same necessary condition is part of BOTH score() and choose(). Scan
    # every DEV unit, then execute both full tokenizers on all affected sentences.
    inspected, focus, switches = {}, {}, []
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        sid, j = r["id"],r["unit"]
        if r["document"] not in plan["dev_documents"] or sig(r["text"]) != plan["context_by_id"][sid]:
            raise ValueError("DEV belge veya metin imzası değişti")
        ctx = context(r["text"])
        u = ctx.units[j]
        if (sid,j) in tracked or (u.index is not None and model.in_window(ctx.words(u), u.index)):
            if sid not in inspected:
                inspected[sid] = compare(r["text"])
            a,b = (spans[j] for spans in inspected[sid])
            if b["witness"] or (sid,j) in tracked:
                item = dict(id=sid, unit=j, token=r["token"], word=r["raw"], text=r["text"], reference=r["gold_key"],
                            P185=a, P186=b, selected_id=b["selected_suffix"],
                            emitted_id=b["ids"][-1] if b["route"] == "MORPH" else None)
                if b["witness"]:
                    switches.append(item)
                if (sid,j) in tracked:
                    prev = tracked[sid,j]
                    if a["ids"] != prev["P185_ids"] or a["key"] != prev["key"] or a["reason"] != prev["P185_reason"]:
                        raise ValueError("P185 fiziksel kontrolü arşivle uyuşmuyor")
                    focus[sid,j] = item
    if set(focus) != set(tracked):
        raise ValueError("Dört DEV kontrolü eşlenemedi")

    totals = Counter(baseline["source"]["P185"])
    movements, affected, n = Counter(), [], 0
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        n += 1
        if r["id"] not in inspected:
            continue
        (old,op),(new,np) = [outcome(r, states) for states in inspected[r["id"]]]
        totals["partial_morph"] += np-op
        if (old,op) != (new,np):
            totals[old] -= 1
            totals[new] += 1
            movements[old+"->"+new] += 1
            affected.append(dict(id=r["id"], token=r["token"], word=r["raw"], before=old, after=new,
                                 partial_before=op, partial_after=np))
    if n != totals["words"]:
        raise ValueError("DEV kaynak sözcüğü sayısı uyuşmuyor")
    target, = [focus[k] for k,v in tracked.items() if v["veto"]]
    expected = next(v["witness"]["plural_id"] for v in tracked.values() if v["veto"])
    if expected != 224134:
        raise ValueError("Hedef referans ID değişti")
    selected = target["P186"]["key"] == target["reference"] and target["selected_id"] == expected
    emitted = selected and target["emitted_id"] == expected
    kept = sum(focus[k]["P186"] == focus[k]["P185"] for k,v in tracked.items() if not v["veto"])
    risk = Counter()
    for (sid,j),r in review.items():
        accepted = r["accepted"]
        if sid in inspected:
            a,b = (states[j] for states in inspected[sid])
            if (a["route"] == "MORPH") != accepted:
                raise ValueError("P183 kontrolünün P185 durumu uyuşmuyor")
            accepted = b["route"] == "MORPH"
        risk[r["cohort"]] += accepted
    bad = sum(c for k,c in movements.items() if k.split("->")[1] in ("wrong","unknown") or k.startswith("correct->"))
    # An accepted wrong path can also change to another wrong path.
    wrong_replacements = sum(r["P185"]["route"] == r["P186"]["route"] == "MORPH" and
                             r["P186"]["key"] != r["reference"] for r in switches)
    passed = bool(emitted and kept == 3 and all(r["kept"] for r in cal) and
                  not (bad or wrong_replacements or risk["suspect"] or risk["open_reading"])
                  and totals["partial_morph"] == baseline["source"]["P185"]["partial_morph"])
    atomic_json(out/"decisions.json", dict(focus=list(focus.values()), switches=switches, source_changes=affected,
                                          calib_controls=cal))
    return dict(source={"P185":baseline["source"]["P185"], "P186":totals}, target=target,
                target_selected=selected, target_emitted=emitted, three_kept=kept, calib_kept=sum(r["kept"] for r in cal),
                review_accepts=risk, changes=movements, switch_count=len(switches), live_dev_sentences=len(inspected),
                pilot_criterion_met=passed)


def execute(out, tick):
    plan = plan_and_verify()
    parent = model.p185.tokenizer()
    scorer = model.Scorer(parent)
    tick("Gerçek P186 yol değişimlerinde TRAIN ve belge ayrımlı A2 kalibrasyonu")
    cfg, evidence = calibrate(parent, scorer, plan)
    cfg["identity"] = model.identity(parent, scorer)
    atomic_json(out/"calib-evidence.json", evidence)
    atomic_json(out/"gate.json", cfg)
    gate_hash = digest(out/"gate.json")
    child = model.bind(parent, scorer, out/"gate.json")
    tick("Dört CALIB kabulü, tüm DEV kapsam taraması ve canlı ID karşılaştırması")
    result = evaluate(parent, child, plan, out)
    if digest(out/"gate.json") != gate_hash:
        raise ValueError("DEV sırasında A2 değişti")
    return dict(result, calibration=cfg, gate_id=child.gate.model_id)


def report(r):
    t = r["target"]
    gate = r["calibration"]
    lines = ["# P186 · Çoğul sahip seçimi ve kabulü", "",
             f"“Onların elektronik nüfus cüzdanları var” hedefinde A3’ün seçtiği ek ID’si **{t['selected_id']}**. "
             f"A2 çıktısı **{t['emitted_id'] if t['emitted_id'] is not None else 'BPE'}**. "
             f"Kapı gerekçesi `{t['P186']['reason']}`. Beklenen tam yol ve fiziksel ek ID’si 224134 birlikte denetlendi.",
             "", f"Nüfus cüzdanı, Kuvvet komutanları ve Türk bayrakları kazanımlarının {r['three_kept']}/3’ü "
             f"aynı tam ID dizisiyle korundu. CALIB kontrollerinde {r['calib_kept']}/4 kabul korundu. "
             f"53 şüpheli yolda {r['review_accepts']['suspect']} kabul var.",
             "", "| Tamlayan | TRAIN doğru/toplam | CALIB-fit doğru/toplam | CALIB-eşik doğru/toplam | Yeni A2 |",
             "|---|---:|---:|---:|---|"]
    reasons = dict(NO_FIT_SUPPORT="Eğitimde doğru tanık yok", FIT_CONFLICT="Eğitimde çelişki var",
                   NO_CALIB_SUPPORT="Eşik belgelerinde doğru tanık yok", CALIB_CONFLICT="Eşik belgelerinde çelişki var",
                   ENABLED="Kabul etkin")
    for group in model.GROUPS:
        counts = gate["counts"][group]
        amounts = [f"{counts[s].get('correct',0)}/{sum(counts[s].values())}" for s in ("train","fit","threshold")]
        title = "Zamir" if group == "pronoun" else "İsim"
        lines.append("| "+" | ".join([title,*amounts,reasons[gate["reasons"][group]]])+" |")
    lines += ["", "Payda, bu kolda gerçekten değişen ve fiziksel olarak yayımlanabilir yolları sayar. "
              "0/0 o bölümde tanık bulunmadığını gösterir.", "",
              "| 23.478 DEV sözcüğü | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş |",
              "|---|---:|---:|---:|---:|---:|"]
    for arm,c in r["source"].items():
        lines.append(f"| {arm} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | {c['split']} |")
    verdict = "karşılandı" if r["pilot_criterion_met"] else "karşılanmadı"
    lines += ["", f"Pilot ölçütü {verdict}. Tüm DEV birimleri tarandı. {r['live_dev_sentences']} cümlede iki modelin canlı "
              f"çıktısı karşılaştırıldı. A3 {r['switch_count']} birimde tam yolu değiştirdi. Kapsam dışındaki sayımlar "
              "P185 makbuzundan taşındı. Bu bir geliştirme ölçümüdür. Kararlı sürüm P21."]
    return "\n".join(lines)+"\n"
