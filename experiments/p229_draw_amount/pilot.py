"""Measure a new A3 intervention against frozen P185 and P228 on separate TRAIN documents."""
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p226_campaign_labels.pilot import inspect_case
from experiments.p227_draw_witness.pilot import FREQ, PARENT, PLAN
from experiments.p228_draw_money import model as previous_model
from experiments.p228_draw_money import pilot as previous
from context_p21 import prepare_text
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, witness

OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p228-mimey-disi-taniklar.json"
P228_RUN = previous.BASE / "runs/20261210T145835660999Z"
FIELDS = ("key", "ids", "admission", "route", "emitted")


def verify():
    prep228 = previous.verify()
    verified(P228_RUN / "receipt.json", prep228, previous.OUTPUTS)
    path = BASE / "preparation.json"
    for filename, expected in read(path)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P229 girdisi değişti: " + filename)
    return digest(path)


def material():
    evidence = read(EVIDENCE)
    ne = evidence["near_witness"]
    source = ne["source_2023"]
    ann = ne["source_conll17"]
    if (evidence["frozen_run"] != P228_RUN.name or ann["lemma"] != "çekiliş" or ann["upos"] != "NOUN"
            or "Case=Abl" not in ann["features"].split("|") or not ne["lossless"]
            or json.dumps(ne["expected_key"], ensure_ascii=False, separators=(",", ":")) != NOUN
            or ne["unique_encodable_reference_ids"] != [140315, 223524] or ne["p228_witness"]):
        raise ValueError("Nebraska kaynak veya tam yol kaydı farklı")
    target = dict(name=ne["name"], document=ne["document"], role="target", text=source["text"],
                  raw=ann["surface"], gold=NOUN, ids=ne["unique_encodable_reference_ids"],
                  following=source["following"], source=source, annotation=ann)
    controls = previous.material()
    for c in controls:
        c["role"] = "control"
    panel = [target, *controls]
    if len({r["document"] for r in panel}) != 4:
        raise ValueError("Dört ayrı TRAIN belgesi bekleniyor")
    return panel


def same(a, b):
    return all(a[k] == b[k] for k in FIELDS)


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("P185 bileşenleri farklı")
    p228 = previous_model.overlay(p185)
    gate228 = P228_RUN / "gate.json"
    previous_model.bind(p228, p185, read(gate228), read(FREQ), gate228)
    child = overlay(p228)
    tick("P229 A3 önerileriyle A2 uyumu ve ayrı belgelerde eşik seçimi")
    cfg = calibrate(child, p228, panel, out, tick)
    archived = {r["name"]: r for r in read(P228_RUN / "decisions.json")}
    ne = read(EVIDENCE)["near_witness"]["P185_and_P228"]
    rows = []
    for case in panel:
        tick(case["name"] + " · " + case["raw"])
        old, prev = inspect_case(p185, case), inspect_case(p228, case)
        if case["role"] == "target":
            if (not same(old, prev) or old["key"] != VERB or old["route"] != ne["route"]
                    or old["emitted"] != ne["emitted_ids"]
                    or abs(old["admission"]["risk_score"] - ne["risk_score"]) > 1e-12):
                raise ValueError("Nebraska P185/P228 kaydı yeniden üretilemedi")
        else:
            record = archived[case["name"]]
            if not same(record["P185"], old) or not same(record["P228"], prev):
                raise ValueError("Kontrol başlangıç kararları değişti: " + case["name"])
        after = inspect_case(child, case)
        ctx = prepare_text(case["text"])
        unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
        arm = "P228" if case["name"] == "Mimey" else "P185"
        preserved = same(after, prev if arm == "P228" else old)
        rows.append(dict(case, P185=old, P228=prev, P229=after, comparison=arm, preserved=preserved,
                         witness=witness(ctx.words(unit), unit.index), changed=after["key"] != prev["key"]))
    target, *controls = rows
    proposal = target["P229"]
    exact = proposal["correct"]
    accepted = exact and proposal["route"] == "MORPH" and proposal["emitted"] == target["ids"]
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p228_gate=p228.gate.model_id, a3_exact=exact, a2_exact_accept=accepted,
                wrong_accept=proposal["route"] == "MORPH" and not accepted,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]), support=cfg["support"], rows=rows)


def render(result):
    lines = ["# P229 · Nebraska’da parasal ödül", "",
             f"Nebraska’da A3 tam yol eşleşmesi {int(result['a3_exact'])}/1, A2 doğru kabulü "
             f"{int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1. "
             f"Korunan kontrol {result['controls_preserved']}/3.", "",
             "| Belge | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID | Gerekçe |",
             "|---|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm in ("P185", "P228", "P229"):
            d = row[arm]
            root, pos, events, _ = json.loads(d["key"])
            path = " + ".join([root + "/" + pos] + [tag for tag, _ in events])
            score = d["admission"]["risk_score"]
            displayed = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {path} | {d['ids']} | {displayed} | "
                         f"{d['route']} | {d['emitted']} | {d['reason']} |")
    lines += ["", "Mimey P228’e, Kabardiya ve kütüphane P185’e göre denetlendi.",
              f"A2 uyumu {result['fit_documents']} belgede, eşik seçimi {result['threshold_documents']} ayrı belgede yapıldı. "
              f"P229 eşiği {result['threshold'] if result['threshold'] is not None else 'bulunamadı'}.", ""]
    for group, title in (("fit", "Uyum"), ("threshold", "Eşik")):
        counts = result["support"][group]
        lines.append(f"- {title} bölümünde {counts.get('changed', 0)} P229 müdahalesi görüldü. "
                     f"Kullanılabilir etiketli tanık {counts.get('changed_labeled_eligible', 0)}, "
                     f"referansla eşleşen {counts.get('changed_correct', 0)}.")
    if not all(result["support"][g].get("changed_labeled_eligible") for g in ("fit", "threshold")):
        lines += ["", "En az bir CALIB bölümünde bu yeni müdahale için kullanılabilir etiketli tanık bulunmadı."]
    lines += ["", "Nebraska tasarımda görülen bir TRAIN belgesidir. İki kaynak sürümü tek belge sayıldı. "
              "Ölçülen yol, cümlede aktarılan ödül iddiasındaki sözcüğün çözümlemesidir."]
    return "\n".join(lines) + "\n"
