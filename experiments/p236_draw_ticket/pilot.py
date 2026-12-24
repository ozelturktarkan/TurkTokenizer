"""Evaluate the Nebraska draw-ticket compound against the archived P235 panel."""
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p227_draw_witness.pilot import FREQ, PARENT
from experiments.p229_draw_amount.pilot import same
from experiments.p234_lottery_tickets import model as p234
from experiments.p234_lottery_tickets.pilot import compact, frozen_parent
from experiments.p235_parenthetical_draw import model as p235
from experiments.p235_parenthetical_draw import pilot as previous
from experiments.p235_parenthetical_draw.pilot import inspect
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, VERB, overlay, witness

P235_RUN = previous.BASE / "runs/20261211T094821931851Z"
OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p185-nebraska-cekilis-biletini.json"
FRAME = "çekiliş biletini"


def verify():
    verified(P235_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P236 girdisi değişti: " + filename)
    return digest(prep)


def material():
    row = read(EVIDENCE)
    label = row["source_annotation"]
    if not (row["model"] == "P185" and row["text"].count(FRAME) == 1
            and label["lemma"] == "çekiliş" and label["upos"] == "NOUN"
            and "Case=Nom" in label["features"].split("|")
            and compact(row["reference_path"]) == NOUN and row["reference_ids"] == [140315]
            and compact(row["A3_path"]) == VERB):
        raise ValueError("Hedefin donmuş kaynak kaydı değişti")
    target = dict(name="Çekiliş biletini", role="target", document=row["document"], text=row["text"],
                  source=row["source"], source_annotation=label, raw="çekiliş", preceding="", following="",
                  gold=NOUN, ids=row["reference_ids"],
                  baseline=dict(key=VERB, ids=row["A3_ids"], admission=row["A2"],
                                route=row["route"], emitted=row["emitted"]))
    panel = [target, *(dict(c, role="control") for c in previous.material())]
    nebraska, = (c for c in panel if c["name"] == "Nebraska (film)")
    if (len(panel) != 12 or len({c["document"] for c in panel}) != 11
            or len({(c["document"], c["text"]) for c in panel}) != 12
            or nebraska["document"] != target["document"]):
        raise ValueError("Panelde 11 belgeden 12 farklı özgün cümle bekleniyor")
    return panel


def variants(target):
    for label, replacement in (
            ("Tamlama başı değişti", "çekiliş kuponunu"),
            ("Bilet başka tamlamaya bağlandı", "çekiliş için ayrılan konser biletini"),
            ("Bağlaç araya girdi", "çekiliş ve konser biletini")):
        yield label, dict(target, text=target["text"].replace(FRAME, replacement))


def observed(case):
    ctx = prepare_text(case["text"])
    unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
    return witness(ctx.words(unit), unit.index)


def archived_masks(controls):
    gloss, = (c for c in controls if c["name"] == "Kura (çekiliş) ile")
    cases = dict(previous.variants(gloss))
    cases.update((label, case) for label, case, _ in previous.archived_masks(controls))
    masks = read(P235_RUN / "result.json")["masks"]
    if len(cases) != 10 or set(cases) != {r["label"] for r in masks} or len(masks) != 10:
        raise ValueError("P235 bağlam paneli değişti")
    for r in masks:
        case = cases[r["label"]]
        if (case["text"], case.get("preceding", "")) != (r["text"], r.get("preceding", "")):
            raise ValueError("Arşiv bağlamı değişti: " + r["label"])
        yield r["label"], case, r["decision"]


def execute(out, tick):
    panel = material()
    p185 = tokenizer()
    components = dict(a1=p185.a1_contract_id, a3=p185.scorer.model_id, gate=p185.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("Donmuş P185 bileşenleri farklı")
    frequencies = read(FREQ)
    parent = frozen_parent(p185, frequencies)
    for model, run in ((p234, previous.P234_RUN), (p235, P235_RUN)):
        runtime = model.overlay(parent)
        gate = run / "gate.json"
        model.bind(runtime, parent, read(gate), frequencies, gate)
        parent = runtime
    child = overlay(parent)
    tick("Ayrı CALIB belgelerinde P236 için A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    archived = {r["name"]: r for r in read(P235_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"])
        old, prior, after = (inspect(runtime, case) for runtime in (p185, parent, child))
        if case["role"] == "target":
            p185_ref = parent_ref = case["baseline"]
        else:
            r = archived[case["name"]]
            p185_ref, parent_ref = r["P185"], r["P235"]
        if not same(old, p185_ref) or not same(prior, parent_ref):
            raise ValueError("Arşiv kararı yeniden üretilemedi: " + case["name"])
        rows.append(dict(case, P185=old, P235=prior, P236=after, witness=observed(case),
                         preserved=same(after, parent_ref)))
    target, *controls = rows
    masks = []
    for label, case in variants(target):
        before, after = (inspect(runtime, case) for runtime in (parent, child))
        masks.append(dict(label=label, text=case["text"], comparison="P235", reference=before, decision=after,
                          witness=observed(case), preserved=same(after, before)))
    for label, case, ref in archived_masks(controls):
        after = inspect(child, case)
        masks.append(dict(label=label, text=case["text"], preceding=case["preceding"], comparison="P235 arşivi",
                          reference=ref, decision=after, witness=observed(case), preserved=same(after, ref)))
    d = target["P236"]
    accepted = bool(d["correct"] and d["admission"]["accepted"] and d["route"] == "MORPH"
                    and d["emitted"] == [140315])
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p235_gate=parent.gate.model_id, a3_exact=d["correct"], a2_exact_accept=accepted,
                wrong_accept=d["route"] == "MORPH" and not accepted, rows=rows, masks=masks,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                masks_preserved=sum(r["preserved"] and not r["witness"] for r in masks),
                support=cfg["support"], threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]))


def render(result):
    target = result["rows"][0]
    lines = ["# P236 · Çekiliş biletini", "",
             f"Yalın `çekiliş/NOUN` ve `[140315]` için A3 seçimi {int(result['a3_exact'])}/1, "
             f"A2 doğru kabulü {int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1.",
             "", f"Arşivle aynı kalan özgün kontrol {result['controls_preserved']}/11. "
             f"P236 kuralının çekimser kalıp kararı koruduğu bağlam kontrolü {result['masks_preserved']}/13.",
             "", target["text"], "",
             "| Örnek | Sürüm | A3 öneri ID’leri | A2 puanı | A2 gerekçesi | Çıkış | Yayımlanan ID’ler |",
             "|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm in ("P235", "P236"):
            d = row[arm]
            score = d["admission"]["risk_score"]
            shown = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {d['ids']} | {shown} | {d['admission']['reason']} "
                         f"| {d['route']} | {d['emitted']} |")
    lines += ["", "## Bağlam kontrolleri", "",
              "| Değişiklik | Karşılaştırma | P236 tetiklendi | Karar ve ID’ler korundu |",
              "|---|---|---|---|"]
    for r in result["masks"]:
        lines.append(f"| {r['label']} | {r['comparison']} | {'evet' if r['witness'] else 'hayır'} "
                     f"| {'evet' if r['preserved'] else 'hayır'} |")
    lines += ["", f"A2 eşiği {result['threshold']}.", ""]
    for group, count, title in (("fit", "fit_documents", "Uyum"), ("threshold", "threshold_documents", "Eşik")):
        s = result["support"][group]
        lines.append(f"- {title} bölümünde {result[count]} belge, {s.get('changed', 0)} P236 müdahalesi, "
                     f"{s.get('changed_labeled_eligible', 0)} kullanılabilir etiketli tanık ve "
                     f"{s.get('changed_correct', 0)} doğru etiketli müdahale var.")
    lines += ["", "Tek hedef tasarımda görülen TRAIN cümlesidir. Eski Nebraska kontrolü aynı belgenin farklı bir cümlesidir."]
    return "\n".join(lines) + "\n"
