"""P465 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel, exclusions,
)
from experiments.p465_eylem_adi_tamlama.dosya import save

PREV = HERE.parent / "p464_eylem_adi_yerel_bag"
RUN = PREV / "runs/20261220T141457510903Z"
PIN = "b8e40bd4b3ad2e08f507babf1aef6cc065a4d109ace463afaf705c018d4d3b6a"
P451 = HERE.parent / "p451_eylem_adi_emir"
REF = P451 / "runs/20261218T205334757193Z"
SPLIT = "P465 · K08.2 ile K03.3 · 5 TRAIN hedefi ve 36 karşılaştırma"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md",
         "girdiler.json", "hedefler.json", "plan.py", "dortlu_plan.json", "DORTLU-PLAN.md")


def pinned():
    sources = {}
    def pin(f, h):
        require(f.resolve().is_relative_to(ROOT) and digest(f) == h, rel(f))
        sources[rel(f)] = h
    note = PREV / "kosu_inceleme_makbuzu.json"
    pin(note, PIN)
    proof = read(note)
    pin(RUN / "receipt.json", proof["receipt_sha256"])
    pin(PREV / "preparation.json", proof["preparation_sha256"])
    prep, rc = read(PREV / "preparation.json"), read(RUN / "receipt.json")
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P464" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 50
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P464 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P464 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "ek_oneriler.tsv", RUN / "p451_izler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    for f in (P451/"girdiler.json", P451/"bag.py", REF/"receipt.json", REF/"izler.jsonl", REF/"result.json"):
        require(rel(f) in sources, rel(f))
    require(read(REF/"receipt.json")["a1_contract_id"] == A1, "P451 sözleşmesi")
    return sources


def inputs():
    review = read(PREV/"kosu_incelemesi.json")
    plan = review["next_proposal"]
    require(plan["phase"] == "P465" and plan["branches"] == ["K08.2","K03.3"]
            and not plan["experiment_started"], "P464 önerisi")
    data = read(PREV/"girdiler.json")
    records = {r["sid"]:r["units"] for r in lines(BASE)}
    units = {u["address"]:u for seq in records.values() for u in seq}
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl")}
    require(len(old) == 1220 and len(units) == 1356 and len(records) == len(data) == 84 and
            all(data[s] == " ".join(u["raw"] for u in seq) for s,seq in records.items()) and
            all(v["kept"] == units[k]["keys"] and not v["applied"] for k,v in old.items()), "Sözcükler")
    blocked = exclusions() | {r["position"] for t in ("yazim", "aday_eksigi")
                              for r in read(P416 / ("kontrol_" + t + ".json"))["rows"]}
    targets = {v["position"]:v for v in plan["items"]}
    keep = plan["keep"]
    require(len(targets) == 5 and len(keep) == len(set(keep)) == 36 and not set(targets).intersection(keep)
            and len(plan["rivals"]) == 3 and len(plan["deferred"]) == 2
            and list(targets) == plan["rivals"] + plan["deferred"]
            and set(targets) | set(keep) == set(review["inventory"]["dual_candidates"])
            and len(blocked) == 109, "Beş hedef ve 36 karşılaştırma")
    require(len(set(plan["prior_main"]) & set(targets)) == 1 and
            len(set(plan["prior_extra"]) & set(targets)) == 2 and
            len(plan["source_unavailable"]) == 2 and len(plan["about_controls"]) == 4,
            "Grup kesişimleri")
    require(set(plan["prior_main"] + plan["prior_extra"]) == set(keep + plan["rivals"])
            and set(plan["source_unavailable"]) <= set(keep)
            and set(plan["about_controls"]) <= set(keep), "Eski öneriler")
    def checked(k, source):
        require(k not in blocked and units[k]["complete"] and
                (source in units[k]["keys"]) == (k not in plan["source_unavailable"]), k)
    items, comparison = {}, {}
    for k, v in targets.items():
        seq = v["positions"]
        b = v["anchor"]
        require(k in {z["position"] for z in seq} and b in {z["position"] for z in seq}
                and v["source_available"] and v["raw"]==units[k]["raw"]
                and v["prior_role"] == old[k]["action_name"]["ortak"]["role"]
                and v["prior_supported"] == old[k]["action_name"]["ortak"]["supported"]
                and v["nominal"] and v["imperative"] and bool(v["plain_noun"])==(k in plan["rivals"])
                and set(v["plain_noun"] + v["nominal"] + v["imperative"]) <= set(units[k]["keys"]), k)
        checked(k, v["source"])
        for z in seq:
            checked(z["position"], z["source"])
            require(units[z["position"]]["raw"]==z["raw"] and z["signature"]==v["signature"], k)
        items[k] = dict(v, context=" ".join(z["raw"] for z in seq),
                        anchor_source=next(z["source"] for z in seq if z["position"]==b))
    for k in keep:
        if k in review["position_inventory"]:
            v = review["position_inventory"][k]
            b = v["anchor"]
            head = next(z["source"] for z in v["positions"] if z["position"]==b)
            group = "P464 ana"
        else:
            v = review["other_review"][k]
            b, head = v["anchor"]["position"], v["anchor"]["source"]
            group = "P464 ek"
        checked(k, v["source"])
        checked(b, head)
        require(v["raw"] == units[k]["raw"] and old[k]["action_name"]["ortak"]["role"] in ("K08.1","K08.2"), k)
        comparison[k] = dict(position=k, raw=v["raw"], context=v["context"], group=group,
                             anchor=b, anchor_raw=units[b]["raw"], source=v["source"],
                             source_available=v["source_available"], anchor_source=head)
    require(sum(z["source_available"] for z in comparison.values())==34 and
            Counter(v["raw"] for v in items.values())==plan["forms"], "Kaynak kapsamı")
    require(len(plan["keep_shared"])==7 and len(plan["keep_local"])==5 and
            len(plan["prior_negative_items"])==6 and plan["prior_special"]["resolved"],"Yerel bağlar")
    require(digest(REF/"receipt.json")==plan["prior_451"]["receipt_sha256"] and
            len(list(lines(RUN/"p451_izler.jsonl")))==59, "P451")
    return data, dict(plan, items=items, comparison=comparison, agent_draft=True, applied=False)


def build():
    from experiments.p465_eylem_adi_tamlama.plan import prepare
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    prepare(started)
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P465.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), traces=1220, targets=len(notes["items"]), exact_source=len(notes["exact_source"]),
               unavailable=len(notes["unavailable"]), forms=notes["forms"], sentences=len(notes["sentence_ids"]),
               comparison=36, comparison_eligible=34, rivals=3, deferred=2, pending_branches=36, packets=9,
               prior_shared=7, prior_local=5, negative_paths=6, prior_451=33, designs=16, docs_451=59,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P465", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P465", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P465", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
