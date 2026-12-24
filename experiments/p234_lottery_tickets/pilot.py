"""Evaluate one lottery draw against the retreat reading and the frozen P233 panel."""
import json

from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p226_campaign_labels.pilot import inspect_case
from experiments.p227_draw_witness.pilot import FREQ, PARENT
from experiments.p229_draw_amount.pilot import same
from experiments.p232_draw_groups_formed.pilot import P231_RUN
from experiments.p233_semifinal_draw import model as p233_model
from experiments.p233_semifinal_draw import pilot as previous
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, preceding_sentence, witness

OUTPUTS = previous.OUTPUTS
P233_RUN = previous.BASE / "runs/20261210T232213234357Z"
EVIDENCE = ROOT / "research/p185-piyango-inziva-cekilisten.json"
INDEX = ROOT / "research/p229-nebraska-disi-taniklar.json"
CONTEXT = ROOT / "research/p233-hedef-disi-taniklar.json"


def verify():
    verified(P233_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P234 girdisi değişti: " + filename)
    return digest(prep)


def compact(path):
    return json.dumps(path, ensure_ascii=False, separators=(",", ":"))


def material():
    evidence = {r["label"]: r for r in read(EVIDENCE)["rows"]}
    locations = read(INDEX)["occurrences"]
    contexts = read(CONTEXT)["reviewed"]
    panel = []
    for label, name, key in (("piyango", "Millî Piyango biletleri", NOUN),
                             ("inziva", "İnzivaya çekiliş", VERB)):
        row = evidence[label]
        entry, = (r for r in locations if row["source"] in r["source_locations"])
        pair, = (r for r in contexts if r["source"] == row["source"])
        if not (entry["text"] == pair["current"] == row["text"] and compact(row["comparison_key"]) == key
                and compact(row["selected"]) == VERB and row["route"] == "MORPH"):
            raise ValueError("Donmuş P185 verisi farklı: " + name)
        baseline = dict(key=VERB, ids=row["ids"], admission=row["gate"], emitted=row["emitted"], route=row["route"])
        panel.append(dict(name=name, role="target" if label == "piyango" else "control", document=entry["document"],
                          text=row["text"], raw="çekilişten", preceding=pair["previous"], following="",
                          source=row["source"], source_annotation=row["source_annotation"], gold=key,
                          ids=row["comparison_ids"], stored_p185=baseline))
    for case in previous.material():
        panel.append(dict(case, role="control"))
    if len(panel) != 10 or len({c["document"] for c in panel}) != 10:
        raise ValueError("On ayrı TRAIN belgesi bekleniyor")
    return panel


def ticket_variants(target):
    text = target["text"]
    return [
        ("Alım tanığı kaldırıldı", dict(target, preceding="")),
        ("Taranan bilet sayısı farklı", dict(target, text=text.replace("5 bin bilet taranmış", "4 bin bilet taranmış"))),
        ("İkramiye başka çekilişte", dict(target, text=text.replace("son 3 rakamına", "başka bir çekilişte son 3 rakamına"))),
        ("Ödeme bilet yerine personele", dict(target, text=text.replace("son 3 rakamına ikramiye çıkan bilet bile yok",
                                                                         "personele ikramiye ödenmiş"))),
    ]


def frozen_parent(p185, frequencies):
    runtime = p185
    for model, run in ((previous.p228_model, previous.P228_RUN), (previous.p229_model, previous.P229_RUN),
                       (previous.p230_model, previous.P230_RUN), (previous.p231_model, P231_RUN),
                       (previous.p232_model, previous.P232_RUN), (p233_model, P233_RUN)):
        child = model.overlay(runtime)
        path = run / "gate.json"
        model.bind(child, runtime, read(path), frequencies, path)
        runtime = child
    return runtime


def observed(case):
    ctx = prepare_text(case["text"])
    unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
    return witness(ctx.words(unit), unit.index)


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("P185 bileşenleri farklı")
    parent = frozen_parent(p185, read(FREQ))
    child = overlay(parent)
    tick("P234 önerileriyle ayrı CALIB belgelerinde A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    archive = {r["name"]: r for r in read(P233_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"])
        with preceding_sentence(case.get("preceding", "")):
            old, prior, after = (inspect_case(runtime, case) for runtime in (p185, parent, child))
            hit = observed(case)
        if "stored_p185" in case:
            arm, ref = "P185", case["stored_p185"]
            if not same(old, ref) or not same(prior, ref):
                raise ValueError("Arşivdeki P185 seçimi yeniden üretilemedi: " + case["name"])
        else:
            record = archive[case["name"]]
            if not same(old, record["P185"]) or not same(prior, record["P233"]):
                raise ValueError("Arşivdeki kontrol yeniden üretilemedi: " + case["name"])
            arm = "P233" if record["role"] == "target" else record["comparison"]
            ref = record["P233"] if arm == "P233" else record["reference"]
        rows.append(dict(case, P185=old, P233=prior, P234=after, witness=hit, comparison=arm,
                         reference=ref, preserved=same(after, ref), changed=prior["key"] != after["key"]))
    target, *controls = rows
    variants = []
    for label, case in ticket_variants(target):
        with preceding_sentence(case["preceding"]):
            before, after = (inspect_case(runtime, case) for runtime in (parent, child))
            hit = observed(case)
        variants.append(dict(label=label, text=case["text"], preceding=case["preceding"], witness=hit,
                             P233=before, P234=after, preserved=same(after, before)))
    # The three P233 masks were compared on the same original semifinal sentence.
    semifinal = next(c for c in controls if c["comparison"] == "P233")
    masks = []
    for old_mask in read(P233_RUN / "result.json")["ablations"]:
        with preceding_sentence(old_mask["preceding"]):
            replay = inspect_case(child, semifinal)
            hit = observed(semifinal)
        masks.append(dict(label=old_mask["label"], witness=hit, decision=replay,
                          preserved=same(replay, old_mask["decision"])))
    choice = target["P234"]
    accepted = choice["correct"] and choice["route"] == "MORPH" and choice["emitted"] == target["ids"]
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p233_gate=parent.gate.model_id, a3_exact=choice["correct"], a2_exact_accept=accepted,
                wrong_accept=choice["route"] == "MORPH" and not accepted,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]), support=cfg["support"],
                variants=variants, p233_masks=masks, rows=rows)


def render(result):
    lines = ["# P234 · Bilet ve ikramiyenin aynı çekilişe bağlanması", "",
             f"A3 doğru tam yol {int(result['a3_exact'])}/1, A2 doğru kabul {int(result['a2_exact_accept'])}/1, "
             f"yanlış kabul {int(result['wrong_accept'])}/1. Korunan kontrol {result['controls_preserved']}/9.", "",
             "| Örnek | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID |",
             "|---|---|---|---|---:|---|---|"]
    for row in result["rows"]:
        for arm, d in ((row["comparison"], row["reference"]), ("P234", row["P234"])):
            root, pos, events, _ = json.loads(d["key"])
            path = " + ".join([root + "/" + pos] + [tag for tag, _ in events])
            score = d["admission"]["risk_score"]
            score_text = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {path} | {d['ids']} | {score_text} | {d['route']} | {d['emitted']} |")
    lines += ["", "## Bağlam kontrolleri", "",
              "| Değişiklik | P234 tetiklendi | Arşivle veya aynı metindeki P233 ile eşleşti | Yayımlanan ID |",
              "|---|---|---|---|"]
    for row in [*result["variants"], *result["p233_masks"]]:
        d = row["P234"] if "P234" in row else row["decision"]
        lines.append(f"| {row['label']} | {'evet' if row['witness'] else 'hayır'} | "
                     f"{'evet' if row['preserved'] else 'hayır'} | {d['emitted']} |")
    lines += ["", f"A2 eşiği {result['threshold']}.", ""]
    for group, n, title in (("fit", "fit_documents", "Uyum"), ("threshold", "threshold_documents", "Eşik")):
        counts = result["support"][group]
        lines.append(f"- {title} bölümünde {result[n]} belge, {counts.get('changed', 0)} P234 müdahalesi, "
                     f"{counts.get('changed_labeled_eligible', 0)} kullanılabilir etiketli tanık ve "
                     f"{counts.get('changed_correct', 0)} doğru etiketli müdahale var.")
    lines += ["", "Hedef, tasarımda görülen tek ParlaMint TRAIN kaydıdır. Değiştirilmiş bağlamlar denetim amaçlıdır."]
    return "\n".join(lines) + "\n"
