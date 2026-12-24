"""Document-held-out A2 frequency transfer on the frozen P237 ranker."""
from pathlib import Path

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p177_document_train.sources import sentence_key
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p227_draw_witness.pilot import FREQ, PARENT
from experiments.p229_draw_amount.checks import observed as coordinates
from experiments.p229_draw_amount.pilot import same
from experiments.p235_parenthetical_draw.pilot import inspect
from experiments.p237_draw_ticket_sale import model as p237
from experiments.p237_draw_ticket_sale import pilot as previous
from stable_p21 import ROOT, digest
from .model import IDS, NOUN, RAW, compound, overlay

BASE = Path(__file__).resolve().parent
ARCHIVE = previous.BASE / "runs/20261211T114643464945Z"
OUTPUTS = previous.OUTPUTS
CONCERT = "Bilet başka tamlamaya bağlandı"
SINGULAR = "Çekiliş biletini"
PLURAL = "Çekiliş biletleri de sattılar"


def verify():
    verified(ARCHIVE / "receipt.json", previous.verify(), OUTPUTS)
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P238 girdisi değişti: " + name)
    return digest(prep)


def material():
    cases = {c["name"]: c for c in previous.material()}
    sources = read(previous.EVIDENCE)["coverage"]["documents"]
    train_docs = {d["doc"]: d for d in sources if d["role"] == 1}
    for name in (SINGULAR, PLURAL):
        case = cases[name]
        record = train_docs[case["document"]]
        if sentence_key(record["sentence"]) != sentence_key(case["text"]):
            raise ValueError("Dış TRAIN tanığı kaynak metinle uyuşmuyor: " + name)
    archived = {r["name"]: r["P237"] for r in read(ARCHIVE / "decisions.json")}
    if len(cases) != 13 or set(cases) != set(archived):
        raise ValueError("P237 özgün paneli farklı")
    templates = dict(previous.variants(cases[PLURAL]))
    templates.update((label, case) for label, case, _ in previous.archived_masks(list(cases.values())))
    masks = {}
    for r in read(ARCHIVE / "result.json")["masks"]:
        case = templates[r["label"]]
        if (case["text"], case.get("preceding", "")) != (r["text"], r.get("preceding", "")):
            raise ValueError("P237 kontrol bağlamı farklı")
        masks[r["label"]] = (case, r["decision"])
    if len(masks) != 16 or masks[CONCERT][0]["text"].count("çekiliş için ayrılan konser biletini") != 1:
        raise ValueError("Konser bileti kontrolü veya bağlam paneli eksik")
    return cases, archived, masks


def parent_runtime(frequencies):
    runtime = tokenizer()
    components = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if components != read(PARENT)["p185_components"]:
        raise ValueError("Donmuş P185 bileşenleri farklı")
    runtime = previous.frozen_parent(runtime, frequencies)
    for model, run in ((previous.p234, previous.P234_RUN), (previous.p235, previous.previous.P235_RUN),
                       (previous.p236, previous.P236_RUN), (p237, ARCHIVE)):
        child = model.overlay(runtime)
        path = run / "gate.json"
        model.bind(child, runtime, read(path), frequencies, path)
        runtime = child
    return runtime


def shared_config():
    single = read(previous.P236_RUN / "gate.json")
    plural = read(ARCHIVE / "gate.json")
    keys = ("mode", "keys", "weights", "means", "scales", "threshold", "fit_documents",
            "threshold_documents", "plan", "calibration")
    if any(single[k] != plural[k] for k in keys) or plural["mode"] != "evidence":
        raise ValueError("P236 ve P237 ortak A2 hesabı doğrulanamadı")
    return plural


def local_link(case):
    return case["raw"] == RAW and compound(*coordinates(case["text"], RAW))


def donor_record(case, proposal, config):
    doc = case["document"]
    if (doc in config["fit_documents"] or doc in config["threshold_documents"] or not local_link(case)
            or case["gold"] != NOUN or case["ids"] != IDS or proposal["key"] != NOUN or proposal["ids"] != IDS):
        raise ValueError("Tam yol veya tanık belge uygun değil: " + case["name"])
    return dict(document=doc, source=case["source"], text_signature=sentence_key(case["text"]),
                raw=case["raw"], key=proposal["key"], ids=proposal["ids"],
                reference=case.get("source_annotation") or case["reference_basis"])


def independent(donor, case):
    return (donor["document"] != case["document"]
            and donor["text_signature"] != sentence_key(case["text"]))


def compare(case, archived, off, on, donor):
    if not independent(donor, case):
        raise ValueError("Hedef belge veya metin tanık olamaz")
    before = inspect(off, case)
    if not same(before, archived):
        raise ValueError("Tanıksız karar P237 arşiviyle uyuşmuyor: " + case["name"])
    after = inspect(on, case)
    if any(after[k] != before[k] for k in ("key", "ids", "ranking")):
        raise ValueError("P238 A3 önerisini değiştirdi")
    a = after["admission"]
    used = a.get("donor_document") == donor["document"]
    return dict(document=case["document"], text=case["text"], donor_document=donor["document"],
                local_link=local_link(case), applied=used, baseline=before, with_donor=after,
                preserved=same(before, after),
                exact_accept=after["key"] == NOUN and after["ids"] == IDS and a["accepted"]
                             and after["route"] == "MORPH" and after["emitted"] == IDS)


def execute(out, tick):
    cases, archived, masks = material()
    config = shared_config()
    frequencies = read(FREQ)
    parent = parent_runtime(frequencies)
    prep = digest(BASE / "preparation.json")
    off = overlay(parent, config, frequencies, None, "P238-off:" + prep)
    a2 = dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, previous_gate=parent.gate.model_id,
              off=off.gate.model_id, threshold=config["threshold"], folds=[])
    targets, controls, context_checks = {}, {}, {}
    for recipient, source in ((SINGULAR, PLURAL), (PLURAL, SINGULAR)):
        tick("Dış belge tanığı · " + source + " → " + recipient)
        case = cases[source]
        proposal = inspect(parent, case)
        if not same(proposal, archived[source]):
            raise ValueError("Tanığın donmuş A3/A2 kararı farklı")
        donor = donor_record(case, proposal, config)
        identity = "P238:" + prep + ":" + donor["document"]
        on = overlay(parent, config, frequencies, donor, identity)
        target = compare(cases[recipient], archived[recipient], off, on, donor)
        if not target["applied"]:
            raise ValueError("Doğrulanmış tanık hedef kapısına ulaşmadı: " + recipient)
        targets[recipient] = target
        updated = on.gate.delegate.frequencies
        a2["folds"].append(dict(target=recipient, document=target["document"], donor=donor, gate=identity,
                                word_path_count_before=frequencies["words"].get(RAW, {}).get(NOUN, 0),
                                word_path_count_after=updated["words"][RAW][NOUN],
                                global_path_count_before=frequencies["paths"].get(NOUN, 0),
                                global_path_count_after=updated["paths"][NOUN]))
        tick("Arşiv ve konser bileti kontrolleri · " + recipient)
        for name, case in cases.items():
            if name not in (SINGULAR, PLURAL) and independent(donor, case):
                controls.setdefault(name, []).append(compare(case, archived[name], off, on, donor))
        for label, (case, reference) in masks.items():
            if independent(donor, case):
                context_checks.setdefault(label, []).append(compare(case, reference, off, on, donor))
    if set(controls) != set(cases) - {SINGULAR, PLURAL} or set(context_checks) != set(masks):
        raise ValueError("Kontrol paneli eksik")
    atomic_json(out / "gate.json", a2)
    decisions = dict(targets=targets, controls=controls, context_checks=context_checks)
    atomic_json(out / "decisions.json", decisions)
    return dict(**decisions, gate=a2, exact_accepts=sum(t["exact_accept"] for t in targets.values()),
                preserved_controls=sum(all(r["preserved"] for r in rows) for rows in controls.values()),
                preserved_masks=sum(all(r["preserved"] for r in rows) for rows in context_checks.values()))


def render(result):
    lines = ["# P238 · Çekiliş bileti için karşılıklı belge tanığı", "",
             f"Tanıkla doğru morfolojik kabul {result['exact_accepts']}/2. "
             f"Sabit A2 eşiği {result['gate']['threshold']:.6f}.", "",
             "| Hedef | Dış tanık | A3 ID | Tanıksız A2 | Tanıklı A2 | Çıkış | Yayımlanan ID |",
             "|---|---|---|---:|---:|---|---|"]
    for name, r in result["targets"].items():
        peer = PLURAL if name == SINGULAR else SINGULAR
        old, new = r["baseline"], r["with_donor"]
        lines.append(f"| {name} | {peer} | {new['ids']} | {old['admission']['risk_score']:.6f} | "
                     f"{new['admission']['risk_score']:.6f} | {new['route']} | {new['emitted']} |")
    lines += ["", "## Konser bileti kontrolü", ""]
    for row in result["context_checks"][CONCERT]:
        new = row["with_donor"]
        lines.append(f"“Çekiliş için ayrılan konser biletini” örneğinde bitişik bağ "
                     f"{'var' if row['local_link'] else 'yok'}. P238 tanığı "
                     f"{'kullanıldı' if row['applied'] else 'kullanılmadı'}. "
                     f"Karar ve ID’ler P237 ile {'eşleşti' if row['preserved'] else 'farklı çıktı'}. "
                     f"Çıkış `{new['route']}` `{new['emitted']}`.")
    lines += ["", f"Korunan özgün kontrol {result['preserved_controls']}/11. "
              f"Korunan bağlam kontrolü {result['preserved_masks']}/16.",
              "", "İki belge tasarım sırasında görüldü. Nebraska referansı otomatik kaynak etiketine, "
              "By the Way referansı ham metnin bağlam incelemesine dayanır. Her yönde tek dış gözlem kullanıldı."]
    return "\n".join(lines) + "\n"
