"""P507 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, read, require, digest, rel,
)
from experiments.p507_lik_yumusamasi.dosya import save


PREV = HERE.parent / "p506_kok_turetme_siniri"
RUN = PREV / "runs/20261221T011742309680Z"
PIN = "20fc774f3861d7b71ab899b33575ce99fe804e20e298c234f58c8203eb9b8063"
REGISTRY = ROOT / "registry/s05-v0.3.1.json"
SPLIT = "P507 · İç geliştirme, -lIk ve -lIğ kayıt çiftleri, 7 + 84"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P506" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 55
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P506 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P506 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("registry/s05-v0.3.1.json","surface_search_p9.py","projection_p11.py","projection_paths_p21.py","morphology_p11.py",
                 "typed_candidates_p21.py","surface_candidates_p21.py","upstream/base/src/r5/lexicon.py",
                 "pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,REGISTRY,PREV/"bag.py",PREV/"kosu_incelemesi.json",PREV/"hedefler.json",
              RUN/"konumlar_91.tsv",RUN/"kontroller.json",RUN/"girdiler.json",RUN/"adaylar.tsv",
              HERE.parent/"p504_tdk_on_sozluk_istem/bag.py",ROOT/"surface_search_p9.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def rows():
    import csv
    with (RUN/"konumlar_91.tsv").open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def focus():
    return set(read(PREV/"kosu_incelemesi.json")["unanswered_boundary"])


def inputs():
    from collections import Counter
    records=rows()
    samples=read(PREV/"hedefler.json")["samples"]
    main=focus()
    remaining=set(samples)-main
    ctrl=read(RUN/"kontroller.json")
    cached=read(RUN/"girdiler.json")
    require(len(records)==len(samples)==91 and {v["address"]:v["raw"] for v in records}==samples
            and len(set(samples.values()))==71 and set(samples.values())==set(cached["forms"])
            and len({v["document"] for v in records})==30 and len({v["root"] for v in records})==53,
            "P506 konumları")
    require(len(main)==7 and len(remaining)==84 and len({samples[a] for a in main})==6
            and main=={v["address"] for v in records if v["group"]=="sinir" and
                v["aligned"]=="False" and v["other_only"]=="False"},"Hedefler")
    require(Counter(v["group"] for v in records if v["address"] in remaining)==
            dict(sinir=45,uyusmazlik=6,tur=12,bos=21),"Kontrol grupları")
    require(sum(v["aligned"]=="True" for v in records)==43 and
            sum(v["other_only"]=="True" for v in records)==7 and
            all(v["valid"]=="True" and v["original_exact"]=="False" for v in records),"P506 durumu")
    require(not any(set(samples).intersection(ctrl[k]) for k in ("typed","contrast","excluded"))
            and not ctrl["unstable"] and not ctrl["guards"] and cached["queries"]==423,"Önceki kontroller")
    return dict(phase="P507",previous_run=RUN.name,applied=False,samples=samples,
                expected=dict(positions=91,forms=71,roots=53,documents=30,queries=423,focus=7,
                              controls=84,old_aligned=43,old_other=7,registry_pairs=8))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P507.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P507", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P507", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P507 hazır. BASLAT.cmd ile başlatılır."))
    print("P507", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
