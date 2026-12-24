"""Evaluate the UEFA draw and the five archived controls with frozen P185 inputs."""
import json

from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p226_campaign_labels.pilot import inspect_case
from experiments.p227_draw_witness.pilot import FREQ, PARENT, PLAN
from experiments.p228_draw_money import model as p228_model
from experiments.p229_draw_amount import model as p229_model
from experiments.p229_draw_amount.pilot import P228_RUN, same
from experiments.p230_lottery_prize import model as p230_model
from experiments.p230_lottery_prize import pilot as previous
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, witness

OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p230-hedef-disi-taniklar.json"
P230_RUN = previous.BASE / "runs/20261210T200025854674Z"
CONTROL_ARMS = {**previous.CONTROL_ARMS, "Piyango çekilişi": "P230"}


def verify():
    verified(P230_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P231 girdisi değişti: " + filename)
    return digest(prep)


def material():
    evidence = read(EVIDENCE)
    row, = (r for r in evidence["near_examples"] if r["source_sentence"] == "tr-wikipedia-000.conllu.xz:18556044")
    token = row["source_token"].split("\t")
    key = json.dumps(row["canonical_path"], ensure_ascii=False, separators=(",", ":"))
    if (evidence["frozen_run"] != P230_RUN.name or token[1:4] != ["çekilişinden", "çekiliş", "NOUN"]
            or not {"Case=Abl", "Number[psor]=Sing", "Person[psor]=3"} <= set(token[5].split("|"))
            or key != NOUN or row["reference_ids"] != [140315, 224055, 223530]):
        raise ValueError("UEFA kaynak etiketi veya fiziksel yol farklı")
    target = dict(name="UEFA grup kuraları", role="target", document=row["document"], text=row["text"],
                  following="", raw=token[1], gold=key, ids=row["reference_ids"],
                  source=row["source_sentence"], source_token_line=row["source_token_line"], annotation=row["source_token"])
    controls = previous.material()
    if {r["name"] for r in controls} != set(CONTROL_ARMS):
        raise ValueError("P231 kontrol paneli farklı")
    for r in controls:
        r["role"] = "control"
    panel = [target, *controls]
    if len({r["document"] for r in panel}) != 6:
        raise ValueError("Altı ayrı TRAIN belgesi bekleniyor")
    return panel


def archived_reference(record):
    arm = CONTROL_ARMS[record["name"]]
    if arm == "P230":
        return record["P230"]
    if record["comparison"] != arm or not same(record["reference"], record["P230"]):
        raise ValueError("Önceki kontrol ile referans sürümü uyuşmuyor: " + record["name"])
    return record["reference"]


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("P185 bileşenleri farklı")
    frequencies = read(FREQ)
    parent = p185
    for model, run in ((p228_model, P228_RUN), (p229_model, previous.P229_RUN), (p230_model, P230_RUN)):
        runtime = model.overlay(parent)
        path = run / "gate.json"
        model.bind(runtime, parent, read(path), frequencies, path)
        parent = runtime
    child = overlay(parent)
    tick("P231 A3 ile A2 uyumu ve ayrı CALIB belgelerinde eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    archive = {r["name"]: r for r in read(P230_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"] + " · " + case["raw"])
        old = inspect_case(p185, case)
        prior = inspect_case(parent, case)
        if case["role"] == "target":
            if (not same(old, prior) or old["key"] != VERB or old["route"] != "MORPH"
                    or old["emitted"] != [141065, 222991, 223157, 224055, 223530]):
                raise ValueError("P185 UEFA kararı dondurulmuş başlangıçla uyuşmuyor")
            reference = old
        else:
            record = archive[case["name"]]
            if not same(old, record["P185"]) or not same(prior, record["P230"]):
                raise ValueError("Dondurulmuş kontrol yeniden üretilemedi: " + case["name"])
            reference = archived_reference(record)
        after = inspect_case(child, case)
        ctx = prepare_text(case["text"])
        unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
        rows.append(dict(case, P185=old, P230=prior, P231=after, witness=witness(ctx.words(unit), unit.index),
                         comparison=CONTROL_ARMS.get(case["name"], "P185"), reference=reference,
                         preserved=same(after, reference), changed=prior["key"] != after["key"]))
    target, *controls = rows
    proposal = target["P231"]
    exact = proposal["correct"]
    accepted = exact and proposal["route"] == "MORPH" and proposal["emitted"] == target["ids"]
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p230_gate=parent.gate.model_id, a3_exact=exact, a2_exact_accept=accepted,
                wrong_accept=proposal["route"] == "MORPH" and not accepted,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]), support=cfg["support"], rows=rows)


def render(result):
    lines = ["# P231 · Grup kuraları çekilişinden sonra", "",
             f"Hedefte A3 tam yol eşleşmesi {int(result['a3_exact'])}/1, A2 doğru kabulü "
             f"{int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1. "
             f"Korunan kontrol {result['controls_preserved']}/5.", "",
             "| Kayıt | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID | Gerekçe |",
             "|---|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm, d in ((row["comparison"], row["reference"]), ("P231", row["P231"])):
            root, pos, events, _ = json.loads(d["key"])
            path = " + ".join([root + "/" + pos] + [tag for tag, _ in events])
            score = d["admission"]["risk_score"]
            displayed = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {path} | {d['ids']} | {displayed} | "
                         f"{d['route']} | {d['emitted']} | {d['reason']} |")
    lines += ["", f"A2 uyumu {result['fit_documents']} belgede, eşik seçimi {result['threshold_documents']} ayrı belgede yapıldı. "
              f"P231 eşiği {result['threshold'] if result['threshold'] is not None else 'bulunamadı'}.", ""]
    for group, title in (("fit", "Uyum"), ("threshold", "Eşik")):
        counts = result["support"][group]
        lines.append(f"- {title} bölümünde {counts.get('changed', 0)} P231 müdahalesi görüldü. "
                     f"Kullanılabilir etiketli tanık {counts.get('changed_labeled_eligible', 0)}, "
                     f"referansla eşleşen {counts.get('changed_correct', 0)}.")
    if not all(result["support"][g].get("changed_labeled_eligible") for g in ("fit", "threshold")):
        lines += ["", "En az bir CALIB bölümünde yeni yol için kullanılabilir etiketli tanık bulunmadı."]
    lines += ["", "Hedef, kural tasarımında görülen ve CoNLL17 otomatik etiketiyle karşılaştırılan tek TRAIN cümlesidir."]
    return "\n".join(lines) + "\n"
