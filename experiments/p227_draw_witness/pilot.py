"""Calibrate on archived CALIB, then inspect two frozen arms on the TRAIN panel."""
from collections import Counter
from functools import lru_cache
import json

from candidates_p21 import encodable
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read, records
from experiments.p225_blind_paths.pilot import verify as verify_parent
from experiments.p226_campaign_labels.pilot import inspect_case
from stable_p21 import ROOT, digest
from training_controls.architecture_p21.gate_train import fit
from .model import BASE, FOLLOWING, MARK, bind, overlay, witness

CALIB = ROOT/"results_architecture_p21/calib-aligned-units.jsonl.gz"
PLAN = ROOT/"results_architecture_p25/document-plan.json"
TRAIN_PLAN = ROOT/"results_architecture_p21/document-plan.json"
FREQ = ROOT/"results_architecture_p21/full-frequencies.json"
PARENT = ROOT/"experiments/p225_blind_paths/preparation.json"
OUTPUTS = ("run.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    verify_parent()
    for name, sha in read(BASE/"preparation.json")["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P227 girdisi değişti: " + name)
    return digest(BASE/"preparation.json")


def material():
    panel = read(BASE/"panel.json")
    if (Counter(c["role"] for c in panel) != {"target":5, "control":2} or
            len({c["document"] for c in panel}) != len(panel)):
        raise ValueError("P227 paneli veya belge tekilliği farklı")
    for c in panel:
        ctx = prepare_text(c["text"])
        u, = (u for u in ctx.units if c["text"][u.start:u.end] == c["raw"])
        root, pos, events, final = json.loads(c["gold"])
        if c["role"] == "target":
            if (root, pos, final, c["ids"][0]) != ("çekiliş", "NOUN", "NOUN", 140315):
                raise ValueError("P227 hedef kökü veya ID farklı")
        elif (c["gold"], c["ids"]) != (c["baseline"]["key"], c["baseline"]["ids"]):
            raise ValueError("P227 kontrol yolu farklı")
        assert u.index is not None and c["source"]
    return panel


def next_text(doc, sid, texts):
    prefix, number = sid.rsplit(".", 1)
    if prefix != doc or not number.isdecimal():
        raise ValueError("CALIB belge/cümle kimliği farklı: " + sid)
    return texts.get((doc, prefix + "." + str(int(number)+1)), "")


def calib_contexts(panel):
    plan = read(PLAN)
    fit_docs, cut_docs = set(plan["fit_documents"]), set(plan["threshold_documents"])
    calibration_docs = fit_docs | cut_docs
    if (fit_docs & cut_docs or calibration_docs & set(read(TRAIN_PLAN)["documents"]) or
            calibration_docs & {c["document"] for c in panel} or any(plan["overlap_signatures"].values())):
        raise ValueError("Belge ayrımı bozuldu")
    reserved = {signature(prepare_text(t)) for c in panel for t in (c["text"], c["following"]) if t}
    texts = {}
    for r in records(CALIB):
        doc, sid, text = r["document"], r["id"], r["text"]
        if (doc, sid) in texts:
            if text != texts[doc, sid]:
                raise ValueError("Tek cümle kimliğinde farklı metin")
            continue
        sig = signature(prepare_text(text))
        if doc not in calibration_docs or sig != plan["context_by_id"][sid] or sig in reserved:
            raise ValueError("CALIB bağlamı veya panel ayrımı bozuldu")
        texts[doc, sid] = text
    if {doc for doc, _ in texts} != calibration_docs:
        raise ValueError("Eksik CALIB belgesi")
    return fit_docs, texts


def calibrate(child, parent, panel, out, tick):
    fit_docs, texts = calib_contexts(panel)
    train_rows, threshold_rows = [], []
    counts = {"fit":Counter(), "threshold":Counter()}
    native_for = lru_cache(maxsize=1024)(child.analyzer.candidates)
    context_for = lru_cache(maxsize=64)(prepare_text)
    for i, r in enumerate(records(CALIB), 1):
        doc, sid, raw = r["document"], r["id"], r["raw"]
        ctx = context_for(r["text"])
        u = ctx.units[r["unit"]]
        assert (u.start,u.end,ctx.text[u.start:u.end]) == (r["start"],r["end"],raw)
        native = native_for(raw)
        following = next_text(doc, sid, texts)
        token = FOLLOWING.set(following)
        try:
            d = child.ranker.choose(ctx.words(u), u.index, native["paths"], child.codec)
        finally:
            FOLLOWING.reset(token)
        r.update(decision=d, encodable=bool(d and encodable(d["path"], child.codec)),
                 search_complete=native["search_complete"], correct=bool(d and d["path"]["key"] == r["gold_key"]))
        stats = counts["fit" if doc in fit_docs else "threshold"]
        stats["rows"] += 1
        if d and MARK in d:
            stats["changed"] += 1
            stats["changed_resolved"] += int(r["source_label_resolved"])
            stats["changed_correct"] += int(r["source_label_resolved"] and r["correct"])
        # The global learner needs only the selected proposal and its risk features.
        if d:
            r["decision"] = {k:v for k,v in d.items() if k != "p181_support_decisions"}
        (train_rows if doc in fit_docs else threshold_rows).append(r)
        if i % 5000 == 0:
            tick(f"CALIB · {i} konum")
    freq = read(FREQ)
    cfg = fit(train_rows, threshold_rows, freq, "evidence", 0.001)
    cfg.update(a1=child.a1_contract_id, a3=child.scorer.model_id, parent_gate=parent.gate.model_id,
               scope="P227_changed_paths_only", calibration=digest(CALIB), plan=digest(PLAN),
               panel=digest(BASE/"panel.json"), preparation=digest(BASE/"preparation.json"), support=counts)
    atomic_json(out/"gate.json", cfg)
    bind(child, parent, cfg, freq, out/"gate.json")
    return cfg


def execute(out, tick):
    panel = material()
    parent = tokenizer()
    if dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, gate=parent.gate.model_id) != read(PARENT)["p185_components"]:
        raise ValueError("P185 kimliği farklı")
    child = overlay(parent)
    tick("P227 A3 kararlarıyla ayrı CALIB belgelerinde A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    rows = []
    for c in panel:
        tick(c["name"] + " · " + c["raw"])
        before = inspect_case(parent, c)
        if any(before[k] != v for k,v in c["baseline"].items()):
            raise ValueError("Dondurulmuş P185 kararı farklı: " + c["name"])
        ctx = prepare_text(c["text"])
        u, = (u for u in ctx.units if c["text"][u.start:u.end] == c["raw"])
        token = FOLLOWING.set(c["following"])
        try:
            after = inspect_case(child, c)
            evidence = witness(ctx.words(u), u.index, c["following"])
        finally:
            FOLLOWING.reset(token)
        same = all(before[k] == after[k] for k in ("key","ids","route","emitted","admission"))
        accepted = after["correct"] and after["route"] == "MORPH" and after["emitted"] == c["ids"]
        rows.append(dict(c, P185=before, P227=after, witness=evidence, preserved=same, accepted=accepted))
    targets = [r for r in rows if r["role"] == "target"]
    controls = [r for r in rows if r["role"] == "control"]
    atomic_json(out/"decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                a3_exact=sum(r["P227"]["correct"] for r in targets), accepted=sum(r["accepted"] for r in targets),
                wrong_accept=sum(not r["accepted"] and r["P227"]["route"]=="MORPH" for r in targets),
                bpe=sum(r["P227"]["route"]=="BPE" for r in targets),
                controls=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_docs=len(cfg["fit_documents"]),
                cut_docs=len(cfg["threshold_documents"]), support=cfg["support"], rows=rows)


def render(result):
    lines = ["# P227 · Çekilişte ödül ve kazanan bağı", "",
             f"Beş TRAIN hedefinde A3 tam yolu {result['a3_exact']}/5 seçti. "
             f"A2 {result['accepted']}/5 beklenen yolu kabul etti. "
             f"Beklenmeyen kabul {result['wrong_accept']}, BPE {result['bpe']}.",
             f"İki kontrolde P185 kararı ve fiziksel çıktı {result['controls']}/2 korundu.", "",
             "| Belge | Tanık | A3 önerisi (fiziksel ID) | P185 → P227 | Yayımlanan ID | A2 gerekçesi |",
             "|---|---|---|---|---|---|"]
    for r in result["rows"]:
        a,b = r["P185"],r["P227"]
        root,pos,ev,_ = json.loads(b["key"])
        path = " + ".join([root+"/"+pos]+[m for m,_ in ev])
        lines.append(f"| {r['name']} | {r['witness'] or 'yok'} | {path} · {b['ids']} | "
                     f"{a['route']} → {b['route']} | {b['emitted']} | {b['reason']} |")
    lines += ["", f"A2 uyumunda {result['fit_docs']}, eşik seçiminde {result['cut_docs']} ayrı CALIB belgesi kullanıldı. "
              f"Eşik {result['threshold'] if result['threshold'] is not None else 'bulunamadı'}.",
              "", "CALIB içinde A3 müdahalesi görülen konumlar:"]
    for group,label in (("fit","Uyum"),("threshold","Eşik")):
        d = result["support"][group]
        lines.append(f"- {label}: {d.get('changed',0)} değişim, {d.get('changed_resolved',0)} çözümlü referans, "
                     f"{d.get('changed_correct',0)} referansla eşleşme.")
    if not all(result["support"][p].get("changed_resolved",0) for p in ("fit","threshold")):
        lines += ["", "En az bir CALIB bölümünde yeni yol için etiketli tanık yok. Bu yolun A2 puanı genel CALIB örneklerinden aktarılmıştır."]
    lines += ["", "Panel geliştirme sırasında görülen TRAIN cümleleridir. Beklenen yollar bağlam incelemesiyle işaretlendi.",
              "Aday puanları, kapı puanları, kaynak konumları ve iki kolun ID dizileri decisions.json dosyasındadır."]
    return "\n".join(lines)+"\n"
