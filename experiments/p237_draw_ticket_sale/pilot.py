"""Evaluate the plural ticket sale against the archived P236 panel."""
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
from experiments.p236_draw_ticket import model as p236
from experiments.p236_draw_ticket import pilot as previous
from experiments.p235_parenthetical_draw.pilot import P234_RUN, inspect
from stable_p21 import ROOT, digest
from .calibration import calibrate
from .model import BASE, NOUN, SALE, VERB, overlay, witness

P236_RUN = previous.BASE / "runs/20261211T101257436097Z"
OUTPUTS = previous.OUTPUTS
EVIDENCE = ROOT / "research/p236-nebraska-disi-cekilis-biletini.json"
FRAME = " ".join(SALE)


def verify():
    verified(P236_RUN / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for filename, expected in read(prep)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P237 girdisi değişti: " + filename)
    return digest(prep)


def material():
    row = read(EVIDENCE)["near_example"]
    if not (row["source"] == "wiki-1.parquet#3343826" and row["title"] == "By the Way"
            and row["external_train_role"] and row["text"].count(FRAME) == 1
            and row["surface_roundtrip"] == "çekiliş" and compact(row["root_path"]) == NOUN
            and row["encodable_ids"] == [140315] and compact(row["P185_proposal"]) == VERB):
        raise ValueError("Özgün metin veya kayıtlı kök yolu farklı")
    target = dict(name="Çekiliş biletleri de sattılar", role="target", document=row["document"],
                  source=row["source"], text=row["text"], raw="çekiliş", preceding="", following="",
                  reference_basis=row["interpretation"], gold=NOUN, ids=row["encodable_ids"],
                  baseline=dict(key=VERB, ids=row["P185_ids"], route=row["P185_route"],
                                emitted=row["P185_emitted"]))
    controls = previous.material()
    if target["document"] in {c["document"] for c in controls}:
        raise ValueError("Hedef belge önceki panelle örtüşüyor")
    return [target, *(dict(c, role="control") for c in controls)]


def variants(target):
    for label, replacement in (
            ("Biletlerin yerini fişler aldı", "çekiliş fişleri de sattılar"),
            ("De kaldırıldı", "çekiliş biletleri sattılar"),
            ("Biletlerin satış fiili değişti", "çekiliş biletleri de dağıttılar")):
        yield label, dict(target, text=target["text"].replace(FRAME, replacement))


def observed(case):
    ctx = prepare_text(case["text"])
    unit, = (u for u in ctx.units if ctx.text[u.start:u.end] == case["raw"])
    return witness(ctx.words(unit), unit.index)


def archived_masks(controls):
    nebraska, = (c for c in controls if c["name"] == "Çekiliş biletini")
    cases = dict(previous.variants(nebraska))
    cases.update((label, case) for label, case, _ in previous.archived_masks(controls))
    masks = read(P236_RUN / "result.json")["masks"]
    if len(cases) != 13 or set(cases) != {r["label"] for r in masks} or len(masks) != 13:
        raise ValueError("P236 bağlam paneli değişti")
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
    for model, run in ((p234, P234_RUN), (p235, previous.P235_RUN), (p236, P236_RUN)):
        runtime = model.overlay(parent)
        gate = run / "gate.json"
        model.bind(runtime, parent, read(gate), frequencies, gate)
        parent = runtime
    child = overlay(parent)
    tick("Ayrı CALIB belgelerinde P237 için A2 uyumu ve eşik seçimi")
    cfg = calibrate(child, parent, panel, out, tick)
    archived = {r["name"]: r for r in read(P236_RUN / "decisions.json")}
    rows = []
    for case in panel:
        tick(case["name"])
        old, prior, after = (inspect(runtime, case) for runtime in (p185, parent, child))
        if case["role"] == "target":
            if not all(old[k] == v for k, v in case["baseline"].items()):
                raise ValueError("Hedefin kayıtlı P185 kararı farklı")
            parent_ref = old
        else:
            r = archived[case["name"]]
            if not same(old, r["P185"]):
                raise ValueError("P185 kontrolü arşivle uyuşmuyor: " + case["name"])
            parent_ref = r["P236"]
        if not same(prior, parent_ref):
            raise ValueError("P236 kararı yeniden üretilemedi: " + case["name"])
        rows.append(dict(case, P185=old, P236=prior, P237=after, witness=observed(case),
                         preserved=same(after, parent_ref)))
    target, *controls = rows
    masks = []
    for label, case in variants(target):
        before, after = (inspect(runtime, case) for runtime in (parent, child))
        masks.append(dict(label=label, text=case["text"], comparison="P236", reference=before, decision=after,
                          witness=observed(case), preserved=same(after, before)))
    for label, case, ref in archived_masks(controls):
        after = inspect(child, case)
        masks.append(dict(label=label, text=case["text"], preceding=case["preceding"], comparison="P236 arşivi",
                          reference=ref, decision=after, witness=observed(case), preserved=same(after, ref)))
    d = target["P237"]
    accepted = bool(d["correct"] and d["admission"]["accepted"] and d["route"] == "MORPH"
                    and d["emitted"] == [140315])
    atomic_json(out / "decisions.json", rows)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                p185=components, p236_gate=parent.gate.model_id, a3_exact=d["correct"], a2_exact_accept=accepted,
                wrong_accept=d["route"] == "MORPH" and not accepted, rows=rows, masks=masks,
                controls_preserved=sum(r["preserved"] and not r["witness"] for r in controls),
                masks_preserved=sum(r["preserved"] and not r["witness"] for r in masks),
                support=cfg["support"], threshold=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]))


def render(result):
    target = result["rows"][0]
    lines = ["# P237 · Çekiliş biletleri de sattılar", "",
             f"Yalın `çekiliş/NOUN` ve `[140315]` için A3 seçimi {int(result['a3_exact'])}/1, "
             f"A2 doğru kabulü {int(result['a2_exact_accept'])}/1, yanlış kabul {int(result['wrong_accept'])}/1.",
             "", f"Arşivle aynı kalan özgün kontrol {result['controls_preserved']}/12. "
             f"P237 kuralının çekimser kalıp kararı koruduğu bağlam kontrolü {result['masks_preserved']}/16.",
             "", target["text"], "",
             "| Örnek | Sürüm | A3 öneri ID’leri | A2 puanı | A2 gerekçesi | Çıkış | Yayımlanan ID’ler |",
             "|---|---|---|---:|---|---|---|"]
    for row in result["rows"]:
        for arm in ("P236", "P237"):
            d = row[arm]
            score = d["admission"]["risk_score"]
            shown = "—" if score is None else f"{score:.6f}"
            lines.append(f"| {row['name']} | {arm} | {d['ids']} | {shown} | {d['admission']['reason']} "
                         f"| {d['route']} | {d['emitted']} |")
    lines += ["", "## Bağlam kontrolleri", "",
              "| Değişiklik | Karşılaştırma | P237 tetiklendi | Karar ve ID’ler korundu |",
              "|---|---|---|---|"]
    for r in result["masks"]:
        lines.append(f"| {r['label']} | {r['comparison']} | {'evet' if r['witness'] else 'hayır'} "
                     f"| {'evet' if r['preserved'] else 'hayır'} |")
    lines += ["", f"A2 eşiği {result['threshold']}.", ""]
    for group, count, title in (("fit", "fit_documents", "Uyum"), ("threshold", "threshold_documents", "Eşik")):
        s = result["support"][group]
        lines.append(f"- {title} bölümünde {result[count]} belge, {s.get('changed', 0)} P237 müdahalesi, "
                     f"{s.get('changed_labeled_eligible', 0)} kullanılabilir etiketli tanık ve "
                     f"{s.get('changed_correct', 0)} doğru etiketli müdahale var.")
    lines += ["", "Tek hedef, tasarımda görülen By the Way cümlesidir. Yalın isim için referans, ham TRAIN metninin bağlam incelemesine dayanır."]
    return "\n".join(lines) + "\n"
