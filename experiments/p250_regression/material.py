"""Frozen development corpus and historical comparisons. No training or threshold selection."""
from collections import Counter
from pathlib import Path

from context_p21 import MORPH_KINDS, prepare_text, signature
from experiments.p198_input_lm.data import DEV, P185, read, records
from experiments.p198_input_lm.run import verified
from experiments.p247_vocal_yap.material import ARCHIVE, PLAN
from experiments.p249_vocal_noun import pilot as parent
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P249 = parent.BASE / "runs/20261214T210344406294Z"
RUNS = {
    "P185": P185,
    "P241": ROOT / "experiments/p241_right_aorist/runs/20261212T001544889920Z",
    "P243": ROOT / "experiments/p243_dative_witnesses/runs/20261212T102522287264Z",
    "P244": ROOT / "experiments/p244_comma_boundary/runs/20261212T104741643777Z",
    "P249": P249,
}

# Drafts for branch coverage, never mixed with source-labelled data.
POSITIVE = (
    "Dün akşam iki şarkıda geri vokal yaptım.",
    "Bu parçada kim geri vokal yapacak?",
    "O da bize geri vokal yapmıştı.",
    "Kardeşim geri vokal yapmayı çok seviyor.",
    "Birkaç konserde geri vokal yapabiliriz.",
    "Sahnede geri vokal yaparken mikrofonu kapandı.",
    "İki sanatçı da geri vokal yapıyor.",
    "Albümde geri vokal yapan öğrenciler sahneye çıktı.",
)
NEGATIVE = (
    "Parçanın geri vokal yapısı değişti.",
    "Bu bölümde geri vokal yapımını üstlendi.",
    "Şarkıya geri vokal yaptırdı.",
    "Kayıtta geri vokal, yapım ve miks görevlerini paylaştılar.",
    "İlk görevim geri vokal. Yapacak çok iş vardı.",
    "Görev listesi şöyleydi.\nGitar ve geri vokal\nYapım ve düzenleme",
    "İki parçada geri vokalleri ben yaptım.",
    "Sahneye geri dönüp vokal yaptı.",
    "Gitar ve geri vokal için iki kişi arıyoruz.",
    "Bir süre geri vokal olarak çalıştı.",
    "Bu akşam geri vokal de yapacak.",
    "Grup geri vokal ve gitar kayıtlarını tamamladı.",
)


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P250 girdisi değişti " + name)
    for tag, run in RUNS.items():
        receipt = run / "receipt.json"
        names = read(receipt)["outputs"]
        if not {"result.json", "decisions.json"} <= set(names):
            raise ValueError("Eksik arşiv " + tag)
        verified(receipt, digest(run.parents[1] / "preparation.json"), names)
    return digest(prep)


def decisions(name):
    return read(RUNS[name] / "decisions.json")


def slot(offset, record):
    return dict(start=offset, key=record["key"], route=record["route"], ids=record["emitted"])


def dev_rows():
    seen = set()
    for row in records(DEV):
        key = row["id"], row["token"]
        if key in seen or row["text"][row["start"]:row["end"]] != row["raw"]:
            raise ValueError("DEV konumu uyuşmuyor " + str(key))
        seen.add(key)
        fields = ("id", "document", "token", "unit", "raw", "start", "end", "runtime_status",
                  "overlapping_units", "gold_key", "source_label_resolved", "reachable")
        yield row["text"], {key:row[key] for key in fields}


def panel():
    items = {}

    def entry(text):
        return items.setdefault(text, dict(text=text, dev=[], checks=[]))

    def add(text, family, sid, group, slots, **extra):
        entry(text)["checks"].append(dict(family=family, sid=sid, group=group, slots=slots, **extra))

    for text, row in dev_rows():
        entry(text)["dev"].append(row)
    for r in decisions("P185")["dev"]:
        source, = (a for a in items[r["text"]]["dev"] if (a["id"], a["token"]) == (r["id"], r["token"]))
        add(r["text"], "P185", r["id"], "veto" if r["veto"] else "gain",
            [dict(start=source["start"], key=r["key"], route="BPE" if r["veto"] else "MORPH", ids=r["P185_ids"])])
    for r in decisions("P241"):
        a, b = r["pair"].split()
        if r["text"].count(r["pair"]) != 1:
            raise ValueError("İkileme konumu belirsiz")
        i = r["text"].index(r["pair"])
        add(r["text"], "P241", r["sid"], r["fold"],
            [slot(i, r["left"]["after"]), slot(i+len(a)+1, r["right"]["after"])], pair=r["pair"])
    for r in decisions("P243"):
        add(r["text"], "P243", r["sid"], r["group"], [slot(r["start"], r["p243"])])
    for r in decisions("P244"):
        add(r["text"], "P244", r["sid"], r["group"], [slot(r["start"], r["p244"])],
            sentence_ids=r["input_ids_p244"])
    previous = decisions("P249")
    corrected = {(r["sid"], r["start"]): slot(r["start"], r["geri"])
                 for r in previous if r["target"]}
    for r in previous:
        slots = [slot(r["start"], r["geri"])]
        if "p249" in r:
            slots.append(slot(r["head_start"], r["p249"]))
        if r["target"]:
            slots.append(slot(r["note"]["link"]["right_start"], r["right"]))
        add(r["text"], "P249", r["sid"], "target" if r["target"] else "control", slots,
            source_pos=r["source_head"][3] if r["target"] else None,
            expected_change=r["head_start"] if r["target"] else None, label=r["label"])
    witness_docs = {v["document"] for v in read(P249 / "witnesses.json")}
    prior_docs = {r["doc"] for r in previous}
    if witness_docs & prior_docs:
        raise ValueError("P249 tanık ve panel belgeleri kesişiyor")
    for r in read(ARCHIVE)["rows"]:
        group = "training_doc" if r["doc"] in witness_docs else "panel_doc" if r["doc"] in prior_docs else "other_doc"
        add(r["text"], "P246", r["sid"], group,
            [dict(start=r["start"], key=r["a3_key"], route=r["status"], ids=r["ids"])],
            doc=r["doc"], head_start=r["head_start"], expected_geri=corrected.get((r["sid"], r["start"])),
            source_pos=r["g"][3] if r["g"] else None,
            source_head=r["h"][3] if r["h"] else None)
    for n, text in enumerate(POSITIVE + NEGATIVE, 1):
        if text in items:
            raise ValueError("Kurmaca cümle arşivle örtüşüyor")
        add(text, "draft", f"draft-{n:02}", "positive" if text in POSITIVE else "negative", [],
            head_start=text.index("vokal") if text in POSITIVE else None)
    return list(items.values())


def validate(items):
    dev = [r for item in items for r in item["dev"]]
    checks = [c for item in items for c in item["checks"]]
    sizes = Counter(c["family"] for c in checks)
    if sizes != dict(P185=4, P241=44, P243=18, P244=16, P246=378, P249=59, draft=20):
        raise ValueError("P250 panel sayıları farklı " + str(sizes))
    if Counter(c["group"] for c in checks if c["family"] == "P246") != dict(
            training_doc=42, panel_doc=40, other_doc=296):
        raise ValueError("P246 belge ayrımı farklı")
    if sum(c.get("expected_geri") is not None for c in checks) != 16:
        raise ValueError("P247 ve P248 kazanımları eşlenemedi")
    if (len(dev), len({r["id"] for r in dev}), len({r["document"] for r in dev})) != (23478, 1985, 36):
        raise ValueError("DEV kapsamı değişti")
    if Counter(r["runtime_status"] for r in dev) != dict(EXACT_MORPH=22918, EXACT_NON_MORPH=450, SPLIT_SOURCE_TOKEN=110):
        raise ValueError("DEV hizalaması değişti")
    plan = read(PLAN)
    if set(plan["dev_documents"]) != {r["document"] for r in dev}:
        raise ValueError("DEV belge planı değişti")
    missing = set()
    for item in items:
        ctx = prepare_text(item["text"])
        offsets = {u.start:u for u in ctx.units}
        for check in item["checks"]:
            if item["dev"] and check["family"] != "P185":
                raise ValueError("Ek panel DEV ile örtüşüyor")
            for s in check["slots"]:
                if s["start"] not in offsets or offsets[s["start"]].kind not in MORPH_KINDS:
                    raise ValueError("Arşiv konumu bulunamadı " + check["sid"])
            if check.get("head_start") is not None and check["head_start"] not in offsets:
                raise ValueError("Vokal konumu bulunamadı " + check["sid"])
        if not item["dev"]:
            continue
        sig = signature(ctx)
        for r in item["dev"]:
            sid = r["id"]
            if sid not in plan["context_by_id"]:
                missing.add(sid)
            elif plan["context_by_id"][sid] != sig:
                raise ValueError("DEV bağlam imzası farklı " + sid)
            indices = [i for i, u in enumerate(ctx.units) if u.start < r["end"] and u.end > r["start"]]
            if indices != r["overlapping_units"]:
                raise ValueError("DEV parça konumu farklı " + sid)
            if r["unit"] is not None:
                u = ctx.units[r["unit"]]
                if (u.start, u.end) != (r["start"], r["end"]):
                    raise ValueError("DEV sözcük sınırı farklı " + sid)
    # Both number-only contexts have no morphology unit in the P25 plan.
    if missing != {"3.139.148", "3.144.61"}:
        raise ValueError("Sayısal cümlelerin kapsamı farklı")
    return sizes
