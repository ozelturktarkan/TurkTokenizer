"""Inspect one development example and two frozen controls after disjoint A2 calibration."""
from collections import Counter
from functools import lru_cache
import json

from candidates_p21 import encodable
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read, records
from experiments.p225_blind_paths.pilot import verify as verify_parent
from experiments.p226_campaign_labels.pilot import inspect_case
from experiments.p227_draw_witness.pilot import CALIB, FREQ, PARENT, PLAN, calib_contexts
from stable_p21 import ROOT, digest
from training_controls.architecture_p21.gate_train import eligible, fit
from .model import BASE, MARK, NOUN, VERB, bind, overlay, witness

OUTPUTS = ("run.json", "gate.json", "decisions.json", "result.json", "SONUC.md")
EVIDENCE = ROOT / "research/p227-kalibrasyon-taniklari.json"
CONTROLS = ROOT / "experiments/p227_draw_witness/panel.json"


def verify():
    verify_parent()
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P228 girdisi değişti: " + name)
    return digest(prep)


def material():
    c, = (r for r in read(EVIDENCE)["rows"] if r["name"] == "Ash Ketchum")
    if not (c["in_P177_sample_document"] and c["native_complete"] and c["reference_ids"] == [140315, 223524]
            and c["candidate_key"] == NOUN and c["P185"]["key"] == VERB and c["P185"]["gate_accepted"]
            and c["text"][slice(*c["offset_in_sentence"])] == c["raw"]):
        raise ValueError("Mimey kaynağı veya fiziksel yol farklı")
    baseline = dict(key=c["P185"]["key"], ids=c["P185"]["ids"], emitted=c["P185"]["ids"], route="MORPH")
    target = dict(name="Mimey", role="target", document=c["document"], source=c["source"],
                  article=c["article"], article_raw_start=c["article_raw_start"], text=c["text"], raw=c["raw"],
                  gold=c["candidate_key"], ids=c["reference_ids"], following="", baseline=baseline)
    controls = [r for r in read(CONTROLS) if r["role"] == "control"]
    if {r["name"] for r in controls} != {"Kabardiya", "Kütüphane"} or len(controls) != 2:
        raise ValueError("Kontrol belgeleri farklı")
    panel = [target, *controls]
    if len({r["document"] for r in panel}) != len(panel):
        raise ValueError("Panelde yinelenen belge")
    return panel


def calibrate(child, parent, panel, out, tick):
    fit_docs, _ = calib_contexts(panel)
    groups = {"fit": [], "threshold": []}
    support = {group: Counter() for group in groups}
    native_for = lru_cache(maxsize=1024)(child.analyzer.candidates)
    context_for = lru_cache(maxsize=64)(prepare_text)
    for i, row in enumerate(records(CALIB), 1):
        ctx = context_for(row["text"])
        unit = ctx.units[row["unit"]]
        raw = row["raw"]
        assert (unit.start, unit.end, ctx.text[unit.start:unit.end]) == (row["start"], row["end"], raw)
        native = native_for(raw)
        decision = child.ranker.choose(ctx.words(unit), unit.index, native["paths"], child.codec)
        row.update(decision=decision, search_complete=native["search_complete"],
                   encodable=bool(decision and encodable(decision["path"], child.codec)),
                   correct=bool(decision and decision["path"]["key"] == row["gold_key"]))
        group = "fit" if row["document"] in fit_docs else "threshold"
        counts = support[group]
        counts["rows"] += 1
        if decision and decision.get(MARK):
            counts["changed"] += 1
            if eligible(row) and row["source_label_resolved"]:
                counts["changed_labeled_eligible"] += 1
                counts["changed_correct"] += int(row["correct"])
        if decision:
            row["decision"] = {k: v for k, v in decision.items() if k != "p181_support_decisions"}
        groups[group].append(row)
        if i % 5000 == 0:
            tick(f"CALIB · {i} konum")
    freq = read(FREQ)
    cfg = fit(groups["fit"], groups["threshold"], freq, "evidence", 0.001)
    cfg.update(a1=child.a1_contract_id, a3=child.scorer.model_id, parent_gate=parent.gate.model_id,
               scope="P228_changed_paths_only", calibration=digest(CALIB), plan=digest(PLAN),
               preparation=digest(BASE / "preparation.json"), support=support)
    path = out / "gate.json"
    atomic_json(path, cfg)
    bind(child, parent, cfg, freq, path)
    return cfg


def execute(out, tick):
    panel = material()
    parent = tokenizer()
    component_ids = dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, gate=parent.gate.model_id)
    if component_ids != read(PARENT)["p185_components"]:
        raise ValueError("P185 bileşen kimlikleri farklı")
    child = overlay(parent)
    tick("P228 A3 ile bağımsız CALIB belgelerinde A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    rows = []
    for c in panel:
        tick(c["name"] + " · " + c["raw"])
        before = inspect_case(parent, c)
        if any(before[k] != v for k, v in c["baseline"].items()):
            raise ValueError("P185 başlangıç kararı farklı: " + c["name"])
        after = inspect_case(child, c)
        ctx = prepare_text(c["text"])
        unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == c["raw"])
        same = all(before[k] == after[k] for k in ("key", "ids", "admission", "route", "emitted"))
        rows.append(dict(c, P185=before, P228=after, witness=witness(ctx.words(unit), unit.index),
                         changed=before["key"] != after["key"], preserved=same))
    target, *controls = rows
    result = target["P228"]
    exact = result["key"] == NOUN and result["ids"] == target["ids"]
    accepted = exact and result["route"] == "MORPH" and result["emitted"] == target["ids"]
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                parent=component_ids, a3_exact=exact, a2_exact_accept=accepted,
                wrong_accept=result["route"] == "MORPH" and not accepted,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]), support=cfg["support"], rows=rows)


def render(r):
    lines = ["# P228 · Çekilişten para kazanmak", "",
             f"Mimey için A3 tam yol eşleşmesi {int(r['a3_exact'])}/1, A2 doğru kabulü {int(r['a2_exact_accept'])}/1. "
             f"Yanlış kabul {int(r['wrong_accept'])}/1. P185 ile aynı kalan kontrol {r['controls_preserved']}/2.", "",
             "| Belge | Kol | A3 kök ve ek yolu | Önerilen ID | A2 puanı | Çıktı | Yayımlanan ID | Gerekçe |",
             "|---|---|---|---|---:|---|---|---|"]
    for row in r["rows"]:
        for arm in ("P185", "P228"):
            a = row[arm]
            root, pos, events, _ = json.loads(a["key"])
            path = " + ".join([root + "/" + pos] + [tag for tag, _ in events])
            probability = a["admission"]["risk_score"]
            score = "—" if probability is None else f"{probability:.6f}"
            lines.append(f"| {row['name']} | {arm} | {path} | {a['ids']} | {score} | "
                         f"{a['route']} | {a['emitted']} | {a['reason']} |")
    lines += ["", f"A2 uyumunda {r['fit_documents']}, eşik seçiminde {r['threshold_documents']} ayrı CALIB belgesi kullanıldı. "
              f"P228 eşiği {r['threshold'] if r['threshold'] is not None else 'bulunamadı'}.", ""]
    for key, label in (("fit", "Uyum"), ("threshold", "Eşik")):
        c = r["support"][key]
        lines.append(f"- {label} bölümünde {c.get('changed', 0)} öneri değişti. "
                     f"Bunların {c.get('changed_labeled_eligible', 0)} tanesi etiketli ve kalibrasyona uygundu, "
                     f"{c.get('changed_correct', 0)} yol referansla eşleşti.")
    if not all(r["support"][k].get("changed_labeled_eligible") for k in ("fit", "threshold")):
        lines += ["", "En az bir CALIB bölümünde bu müdahale için kullanılabilir etiketli örnek bulunmadı. "
                  "Oradaki sonuç yeni yolun güvenilirliğini tek başına ölçmez."]
    lines += ["", "Mimey kural tasarımında görülen, beklenen yolu cümle bağlamından incelenmiş tek TRAIN örneğidir. "
              "Kök ve ek ID’leri, aday puanları ve iki kontrolün kabul kararları decisions.json dosyasında yer alır."]
    return "\n".join(lines) + "\n"
