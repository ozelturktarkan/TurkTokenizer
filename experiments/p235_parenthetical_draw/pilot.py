"""Compare the parenthetical draw reading with the archived P234 chain."""
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p226_campaign_labels.pilot import inspect_case
from experiments.p227_draw_witness.pilot import FREQ, PARENT
from experiments.p229_draw_amount.pilot import same
from experiments.p234_lottery_tickets import model as p234
from experiments.p234_lottery_tickets import pilot as previous
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, witness

P234_RUN = previous.BASE / "runs/20261211T004053995802Z"
OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p185-kura-parantez-yalin-cekilis.json"
FRAME = "kura ( çekiliş ) ile"


def verify():
    verified(P234_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P235 girdisi değişti: " + filename)
    return digest(prep)


def material():
    row = read(EVIDENCE)
    label = row["source_annotation"]
    if not (row["model"] == "P185" and row["text"].count(FRAME) == 1
            and label["lemma"] == "çekiliş" and label["upos"] == "NOUN"
            and "Case=Nom" in label["features"].split("|")
            and previous.compact(row["reference_path"]) == NOUN and row["reference_ids"] == [140315]
            and previous.compact(row["A3_path"]) == VERB):
        raise ValueError("Hedefin donmuş kaynak kaydı değişti")
    target = dict(name="Kura (çekiliş) ile", role="target", document=row["document"], text=row["text"],
                  source=row["source"], source_annotation=label, raw="çekiliş", preceding="", following="",
                  gold=NOUN, ids=row["reference_ids"],
                  baseline=dict(key=VERB, ids=row["A3_ids"], admission=row["A2"],
                                route=row["route"], emitted=row["emitted"]))
    panel = [target, *(dict(c, role="control") for c in previous.material())]
    if len(panel) != 11 or len({c["document"] for c in panel}) != 11:
        raise ValueError("On bir ayrı TRAIN belgesi bekleniyor")
    return panel


def variants(target):
    for label, replacement in (
            ("Kura yerine işlem", "işlem ( çekiliş ) ile"),
            ("Parantezler kaldırıldı", "kura çekiliş ile"),
            ("İle yerine sonrası", "kura ( çekiliş ) sonrası")):
        yield label, dict(target, text=target["text"].replace(FRAME, replacement))


def observed(case):
    ctx = prepare_text(case["text"])
    unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
    return witness(ctx.words(unit), unit.index)


def inspect(runtime, case):
    with p234.preceding_sentence(case.get("preceding", "")):
        return inspect_case(runtime, case)


def archived_masks(controls):
    saved = read(P234_RUN / "result.json")
    by_name = {c["name"]: c for c in controls}
    ticket = by_name["Millî Piyango biletleri"]
    for r in saved["variants"]:
        yield r["label"], dict(ticket, text=r["text"], preceding=r["preceding"]), r["P234"]
    semifinal = by_name["38 ülkenin yarı final kurası"]
    contexts = {r["label"]: r["preceding"] for r in read(previous.P233_RUN / "result.json")["ablations"]}
    for r in saved["p233_masks"]:
        yield r["label"], dict(semifinal, preceding=contexts[r["label"]]), r["decision"]


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("Donmuş P185 bileşenleri farklı")
    frequencies = read(FREQ)
    p233 = previous.frozen_parent(p185, frequencies)
    parent = p234.overlay(p233)
    gate = P234_RUN / "gate.json"
    p234.bind(parent, p233, read(gate), frequencies, gate)
    child = overlay(parent)
    tick("Ayrı CALIB belgelerinde P235 için A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    archived = {r["name"]: r for r in read(P234_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"])
        old, prior, after = (inspect(runtime, case) for runtime in (p185, parent, child))
        if case["role"] == "target":
            p185_ref = parent_ref = case["baseline"]
        else:
            r = archived[case["name"]]
            p185_ref, parent_ref = r["P185"], r["P234"]
        if not same(old, p185_ref) or not same(prior, parent_ref):
            raise ValueError("Arşiv kararı yeniden üretilemedi: " + case["name"])
        rows.append(dict(case, P185=old, P234=prior, P235=after, witness=observed(case),
                         preserved=same(after, parent_ref)))
    target, *controls = rows
    masks = []
    for label, case in variants(target):
        before, after = (inspect(runtime, case) for runtime in (parent, child))
        masks.append(dict(label=label, text=case["text"], comparison="P234", reference=before, decision=after,
                          witness=observed(case), preserved=same(after, before)))
    for label, case, ref in archived_masks(controls):
        after = inspect(child, case)
        masks.append(dict(label=label, text=case["text"], preceding=case["preceding"], comparison="P234 arşivi",
                          reference=ref, decision=after, witness=observed(case), preserved=same(after, ref)))
    d = target["P235"]
    accepted = bool(d["correct"] and d["admission"]["accepted"] and d["route"] == "MORPH"
                    and d["emitted"] == [140315])
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p234_gate=parent.gate.model_id, a3_exact=d["correct"], a2_exact_accept=accepted,
                wrong_accept=d["route"] == "MORPH" and not accepted, rows=rows, masks=masks,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                masks_preserved=sum(r["preserved"] and not r["witness"] for r in masks),
                support=cfg["support"], threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]))


def render(result):
    target = result["rows"][0]
    lines = ["# P235 · Kura (çekiliş) ile", "",
             f"Yalın `çekiliş/NOUN` ve `[140315]` için A3 seçimi {int(result['a3_exact'])}/1, "
             f"A2 doğru kabulü {int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1.",
             "", f"Arşivle aynı kalan özgün kontrol {result['controls_preserved']}/10. "
             f"P235 kuralının çekimser kalıp kararı koruduğu bağlam kontrolü {result['masks_preserved']}/10.",
             "", target["text"], "",
             "| Örnek | Sürüm | A3 öneri ID’leri | A2 puanı | A2 gerekçesi | Çıkış | Yayımlanan ID’ler |",
             "|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm in ("P234", "P235"):
            d = row[arm]
            score = d["admission"]["risk_score"]
            shown = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {d['ids']} | {shown} | {d['admission']['reason']} "
                         f"| {d['route']} | {d['emitted']} |")
    lines += ["", "## Bağlam kontrolleri", "",
              "| Değişiklik | Karşılaştırma | P235 tetiklendi | Karar ve ID’ler korundu |",
              "|---|---|---|---|"]
    for r in result["masks"]:
        lines.append(f"| {r['label']} | {r['comparison']} | {'evet' if r['witness'] else 'hayır'} "
                     f"| {'evet' if r['preserved'] else 'hayır'} |")
    lines += ["", f"A2 eşiği {result['threshold']}.", ""]
    for group, count, title in (("fit", "fit_documents", "Uyum"), ("threshold", "threshold_documents", "Eşik")):
        s = result["support"][group]
        lines.append(f"- {title} bölümünde {result[count]} belge, {s.get('changed', 0)} P235 müdahalesi, "
                     f"{s.get('changed_labeled_eligible', 0)} kullanılabilir etiketli tanık ve "
                     f"{s.get('changed_correct', 0)} doğru etiketli müdahale var.")
    lines += ["", "Tek özgün hedef kural tasarlanırken görüldü. Sonuç bu TRAIN kaydına aittir."]
    return "\n".join(lines) + "\n"
