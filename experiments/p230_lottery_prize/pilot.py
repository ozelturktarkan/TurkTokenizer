"""Compare the P230 proposal and gate with their frozen predecessors on five TRAIN documents."""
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
from experiments.p229_draw_amount import pilot as previous
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, witness

OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p229-nebraska-disi-taniklar.json"
P229_RUN = previous.BASE / "runs/20261210T182505343881Z"
CONTROL_ARMS = {"Nebraska (film)": "P229", "Mimey": "P228", "Kabardiya": "P185", "Kütüphane": "P185"}


def verify():
    verified(P229_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P230 girdisi değişti: " + filename)
    return digest(prep)


def material():
    evidence = read(EVIDENCE)
    row = evidence["close_example"]
    reference = row["expected_path_for_this_surface"]
    token = row["source_token"]
    features = set(token["features"].split("|"))
    if (evidence["frozen_run"] != P229_RUN.name or token["surface"] != "çekilişinden"
            or (token["lemma"], token["upos"]) != ("çekiliş", "NOUN")
            or not {"Case=Abl", "Number[psor]=Sing", "Person[psor]=3"} <= features
            or json.dumps(reference["key"], ensure_ascii=False, separators=(",", ":")) != NOUN
            or reference["ids"] != [140315, 224055, 223530]):
        raise ValueError("P230 kaynak kaydı ile beklenen tam yol farklı")
    target = dict(name="Piyango çekilişi", role="target", document=row["source_document"],
                  text=row["text"], following="", raw=token["surface"], gold=NOUN, ids=reference["ids"],
                  source=row["sentence_location"], source_token=row["token_location"], annotation=token)
    controls = previous.material()
    if {c["name"] for c in controls} != set(CONTROL_ARMS):
        raise ValueError("Kontrol paneli farklı")
    for c in controls:
        c["role"] = "control"
    panel = [target, *controls]
    if len({r["document"] for r in panel}) != 5:
        raise ValueError("Beş ayrı TRAIN belgesi bekleniyor")
    return panel


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("P185 bileşenleri farklı")
    frequencies = read(FREQ)
    p228 = p228_model.overlay(p185)
    gate228 = previous.P228_RUN / "gate.json"
    p228_model.bind(p228, p185, read(gate228), frequencies, gate228)
    p229 = p229_model.overlay(p228)
    gate229 = P229_RUN / "gate.json"
    p229_model.bind(p229, p228, read(gate229), frequencies, gate229)
    child = overlay(p229)
    tick("P230 A3 ile A2 uyumu ve ayrı CALIB belgelerinde eşik seçimi")
    cfg = calibrate(child, p229, panel, out, tick)
    archive = {r["name"]: r for r in read(P229_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"] + " · " + case["raw"])
        old = inspect_case(p185, case)
        parent = inspect_case(p229, case)
        arm = CONTROL_ARMS.get(case["name"], "P185")
        if case["role"] == "target":
            if (not previous.same(old, parent) or old["key"] != VERB or old["route"] != "MORPH"
                    or old["emitted"] != [141065, 222991, 223157, 224055, 223530]):
                raise ValueError("P185 hedef kararı önceki kayıtla uyuşmuyor")
            reference = old
        else:
            record = archive[case["name"]]
            if not previous.same(old, record["P185"]) or not previous.same(parent, record["P229"]):
                raise ValueError("Dondurulmuş kontrol yeniden üretilemedi: " + case["name"])
            reference = record[arm]
        after = inspect_case(child, case)
        ctx = prepare_text(case["text"])
        unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
        evidence = witness(ctx.words(unit), unit.index)
        rows.append(dict(case, P185=old, P229=parent, P230=after, witness=evidence, comparison=arm,
                         reference=reference, preserved=previous.same(after, reference),
                         changed=parent["key"] != after["key"]))
    target, *controls = rows
    proposal = target["P230"]
    exact = proposal["correct"]
    accepted = exact and proposal["route"] == "MORPH" and proposal["emitted"] == target["ids"]
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p229_gate=p229.gate.model_id, a3_exact=exact, a2_exact_accept=accepted,
                wrong_accept=proposal["route"] == "MORPH" and not accepted,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]), support=cfg["support"], rows=rows)


def render(result):
    lines = ["# P230 · Piyango çekilişinden ödül kazanıldığına", "",
             f"Hedefte A3 tam yol eşleşmesi {int(result['a3_exact'])}/1, A2 doğru kabulü "
             f"{int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1. "
             f"Korunan kontrol {result['controls_preserved']}/4.", "",
             "| Kayıt | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID | Gerekçe |",
             "|---|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm, d in ((row["comparison"], row["reference"]), ("P230", row["P230"])):
            root, pos, events, _ = json.loads(d["key"])
            path = " + ".join([root + "/" + pos] + [tag for tag, _ in events])
            score = d["admission"]["risk_score"]
            displayed = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {path} | {d['ids']} | {displayed} | "
                         f"{d['route']} | {d['emitted']} | {d['reason']} |")
    lines += ["", f"A2 uyumu {result['fit_documents']} belgede, eşik seçimi {result['threshold_documents']} ayrı belgede yapıldı. "
              f"P230 eşiği {result['threshold'] if result['threshold'] is not None else 'bulunamadı'}.", ""]
    for group, title in (("fit", "Uyum"), ("threshold", "Eşik")):
        counts = result["support"][group]
        lines.append(f"- {title} bölümünde {counts.get('changed', 0)} P230 müdahalesi görüldü. "
                     f"Kullanılabilir etiketli tanık {counts.get('changed_labeled_eligible', 0)}, "
                     f"referansla eşleşen {counts.get('changed_correct', 0)}.")
    if not all(result["support"][g].get("changed_labeled_eligible") for g in ("fit", "threshold")):
        lines += ["", "En az bir CALIB bölümünde yeni yol için kullanılabilir etiketli tanık bulunmadı."]
    lines += ["", "Hedef, kural tasarımında görülen ve CoNLL17 otomatik etiketiyle karşılaştırılan tek TRAIN cümlesidir."]
    return "\n".join(lines) + "\n"
