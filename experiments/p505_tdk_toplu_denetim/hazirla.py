"""P505 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel,
)
from experiments.p505_tdk_toplu_denetim.dosya import save


from experiments.p424_train_kapsam.hazirla import TRAIN,PARENT,DELTA

PREV = HERE.parent / "p504_tdk_on_sozluk_istem"
RUN = PREV / "runs/20261221T001750489811Z"
PIN = "08f716fd876b26f951c0394122985046414152b8e00488edf2c28ae202183cb9"
SPLIT = "P505 · İç geliştirme, iki madde ve toplu sözlük denetimi"
FILES = ("__init__.py","BASLAT.cmd","YEREL.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","hedefler.json",
         "inceleme.json","tdk.py","sorgu.py")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P504" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 42
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P504 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P504 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("typed_candidates_p21.py","surface_candidates_p21.py","upstream/base/src/r5/lexicon.py",
                 "pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,TRAIN,PREV/"tdk.json",PREV/"hedefler.json",RUN/"on_sozluk.tsv",
              RUN/"konumlar_635.tsv",RUN/"yol_132.tsv",PREV/"bag.py",RUN/"kontroller.json"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with (RUN/file).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def inputs():
    from collections import Counter
    vocab = table("on_sozluk.tsv")
    rows = table("konumlar_635.tsv")
    typed = table("yol_132.tsv")
    excluded = read(PREV/"hedefler.json")["excluded"]
    draft = read(HERE/"inceleme.json")
    old = {r["query"]:r for r in read(PREV/"tdk.json")["entries"]}
    roots = {"mevlevihane", "melami"}
    require({v["query"] for v in draft["entries"]}==roots and draft["agent_draft"] and not draft["applied"],"TDK")
    for v in draft["entries"]:
        prior = old[v["query"]]
        h, = v["headwords"]
        require(prior["url"]==v["url"] and prior["headwords"]==[{k:h[k] for k in ("headword","tags","id")}]
                and h["ozel_mi"] in ("0","1") and len(v["utf8_sha256"])==64, v["query"])
    focus = [v for v in rows if v["root"] in roots and v["pos"]=="NOUN"]
    contrast = [v for v in rows if v["root"]=="melami" and v["pos"]=="ADJ"]
    bulk = [v for v in vocab if v["state"]=="sorgulanmadı"]
    pairs = {(v["root"],v["pos"]):int(v["count"]) for v in bulk}
    queries = list(dict.fromkeys(v["root"] for v in bulk))
    addrs = {v["address"] for v in rows+typed}
    require(len(rows)==635 and len(typed)==132 and len(addrs)==767 and len(set(excluded))==78
            and not addrs.intersection(excluded),"Ayrılan kontroller")
    require(Counter(v["root"] for v in focus)=={"mevlevihane":17,"melami":1}
            and set(draft["rows"])=={v["address"] for v in focus} and len(contrast)==10
            and all(v["lexicon"]=="other_pos" and v["state"]=="tür destekli" for v in focus)
            and all(v["state"]=="tür farklı" for v in contrast),"18 + 10")
    require(len(vocab)==431 and len(bulk)==len(pairs)==416 and len(queries)==409
            and not set(queries).intersection(roots) and all(0<len(w)<=50 and w.isalnum() for w in queries)
            and sum(pairs.values())==573 and pairs==Counter((v["root"],v["pos"]) for v in rows
                    if v["state"]=="sorgulanmadı"),"Toplu liste")
    return dict(phase="P505",previous_run=RUN.name,excluded=excluded,applied=False,queries=queries,
        focus={v["address"]:v["raw"] for v in focus},contrast={v["address"]:v["raw"] for v in contrast},
        expected=dict(focus=18,contrast=10,positions=573,pairs=416,roots=409,other=34,typed=132,controls=78))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P505.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P505", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P505", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P505 hazır. BASLAT.cmd ile başlatılır."))
    print("P505", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
