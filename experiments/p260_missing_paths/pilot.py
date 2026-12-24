"""Keep the stable analyzer read-only. No scorer or confidence model is loaded."""
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.run import store_marker, verified
from stable_p21 import verify_lock
from typed_candidates_p21 import Analyzer
from .material import (BASE, DELTA, LOCK, RUN, attach_source, inventory,
                       positions, read, require, verify_inputs)
from .audit import Lexicon, candidates, classify, link_names, summarize
from .report import detail

DATA = ("cases.json","inventory.json")
OUTPUTS = ("run.json",*DATA,"archive-receipt.json","KAYITLAR.md","result.json","SONUC.md")


def verify():
    verify_lock()
    return verify_inputs()


def extract(out, tick):
    tick("P260 · 767 konumun P259 ve P15 kaynakları eşleştiriliyor")
    rows = positions()
    attach_source(rows)
    tick("P260 · P21 sözlüğü ve ek okumalar yükleniyor")
    analyzer = Analyzer()
    require(analyzer.manifest() == read(DELTA)["native_manifest"], "A1 arşiv sürümü uyuşmuyor")
    lex = Lexicon(analyzer, {r["root"] for r in rows})
    cache, origins = inventory({r["raw"] for r in rows}, analyzer, tick)
    groups = {raw:candidates(raw,cache[raw],origins[raw]) for raw in sorted(cache)}
    cases = []
    for i,r in enumerate(rows,1):
        cases.append(classify(r,groups[r["raw"]],lex.evidence(r)))
        if i % 200 == 0 or i == len(rows):
            tick(f"P260 · {i}/{len(rows)} konum için sözlük ve bütün adaylar karşılaştırıldı")
    link_names(cases)
    atomic_json(out / "cases.json", cases)
    atomic_json(out / "inventory.json", groups)
    return cases, groups


def execute(out, tick):
    prep = verify_inputs()
    receipt = out / "archive-receipt.json"
    if receipt.exists():
        verified(receipt, prep, DATA)
        tick("P260 · Doğrulanmış kayıtlar yeniden kullanılıyor")
        rows, groups = [read(out / name) for name in DATA]
    else:
        rows, groups = extract(out, tick)
        require(verify_inputs() == prep, "Karşılaştırma sırasında girdiler değişti")
        store_marker(receipt, prep, [out / name for name in DATA])
    summary = summarize(rows, groups)
    require(summary["total"]["positions"] == 767 and summary["total"]["empty"] == 392
            and summary["total"]["raws"] == len(groups) == 601 and summary["total"]["forms"] == 582
            and [sum(c.values()) for c in summary["by_training"].values()] == [585,14,168],
            "P259 paydaları farklı")
    tick("P260 · Bağlam kayıtları ve sonuçlar yazılıyor")
    (out / "KAYITLAR.md").write_text(detail(rows),encoding="utf8")
    return dict(**summary, phase="P260", p259=RUN.name, a1=read(LOCK)["a1_contract_id"],
                development_only=True, sealed_test_used=False, production_changed=False,
                label_changes=0, model_training=False, a3_rescored=False, a2_applied=False)
