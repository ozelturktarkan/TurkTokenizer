"""P506 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p506_kok_turetme_siniri.dosya import save


from experiments.p424_train_kapsam.hazirla import TRAIN

PREV = HERE.parent / "p505_tdk_toplu_denetim"
RUN = PREV / "runs/20261221T004326130001Z"
PIN = "e1c5eb5ba5eb965075a9be9b18341cab436cf26d9620be4182179deb0e388193"
FIRST = HERE.parent / "p504_tdk_on_sozluk_istem/tdk.json"
SPLIT = "P506 · İç geliştirme, kök ve türetme sınırı, 52 + 6 + 12 + 21"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","hedefler.json","ad.py")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P505" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 49
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P505 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P505 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("projection_p11.py","projection_paths_p21.py","morphology_p11.py",
                 "typed_candidates_p21.py","surface_candidates_p21.py","upstream/base/src/r5/lexicon.py",
                 "pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,TRAIN,PREV/"tur_destegi_91.tsv",PREV/"kosu_incelemesi.json",
              PREV/"inceleme.json",RUN/"tdk.json",RUN/"kontroller.json",FIRST,
              HERE.parent/"p504_tdk_on_sozluk_istem/bag.py",HERE.parent/"p504_tdk_on_sozluk_istem/sozluk.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def rows():
    import csv
    with (PREV/"tur_destegi_91.tsv").open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def group(row):
    return {"Aday yok":"bos","Aynı kök, farklı tür":"tur","Çekim veya yapım farklı":"uyusmazlik",
            "Sonraki ekler aynı":"sinir","Kaynak yalın, sonuç türü aynı":"sinir"}[row["category"]]


def inputs():
    import json
    from collections import Counter
    records=rows()
    sel={v["address"]:v["raw"] for v in records}
    ctrl=read(RUN/"kontroller.json")
    expected=dict(sinir=52,uyusmazlik=6,tur=12,bos=21)
    require(len(records)==len(sel)==91 and Counter(map(group,records))==expected
            and len(set(sel.values()))==71 and len({r["document"] for r in records})==30
            and len({r["root"] for r in records})==53,"P505 konumları")
    require(Counter(v["phase"] for v in records)=={"P504":42,"P505":49}
            and Counter(v["status"] for v in records)=={"empty":21,"root_gap":58,"pos_gap":12},"Köken")
    for r in records:
        require(json.loads(r["target"])[:2]==[r["root"],r["pos"]] and
                (int(r["p21_candidates"])==0)==(not r["previous"])==(group(r)=="bos"),r["address"])
    require(all(len(set(ctrl[k]))==n and not set(ctrl[k]).intersection(sel)
                for k,n in (("typed",132),("contrast",10),("excluded",78))),"Dışarıdaki gruplar")
    a,b=read(FIRST)["entries"],read(RUN/"tdk.json")
    require(len(a)==14 and len(b["answers"])==409 and not b["pending"] and
            len(set(b["answers"])|{r["query"] for r in a})==423,"Yerel madde kayıtları")
    return dict(phase="P506",previous_run=RUN.name,applied=False,samples=sel,
                expected=dict(**expected,positions=91,forms=71,roots=53,documents=30,queries=423))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P506.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P506", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P506", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P506 hazır. BASLAT.cmd ile başlatılır."))
    print("P506", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
