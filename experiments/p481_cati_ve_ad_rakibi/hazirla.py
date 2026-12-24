"""P481 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p481_cati_ve_ad_rakibi.dosya import save

PREV = HERE.parent / "p480_coklu_yol_kaniti"
RUN = PREV / "runs/20261220T181456999447Z"
PIN = "c3fa43038f7ec1d8e3cc4322fce9820e8301fc6164b94b56c56885d080d12399"
SPLIT = "P481 · Çatı ve ad rakipleri · 17 çoklu soru, 340 tek yol, dokuz yan etki · TRAIN"
BANK = {
    466: ROOT / "experiments/p466_arayuz_baglari/runs/20261220T144738732506Z",
    467: ROOT / "experiments/p467_kisi_istek_iyelik/runs/20261220T150003524732Z",
    468: ROOT / "experiments/p468_zaman_eylem_zinciri/runs/20261220T151237586602Z",
    469: ROOT / "experiments/p469_madan_zaman_kosul/runs/20261220T152613068888Z",
    470: ROOT / "experiments/p470_kosul_birlesik_yuklem/runs/20261220T153910611118Z",
    471: ROOT / "experiments/p471_derece_kapsam/runs/20261220T155111025627Z",
    472: ROOT / "experiments/p472_yuklem_niteleme/runs/20261220T160323784687Z",
    473: ROOT / "experiments/p473_gecmis_ve_cati/runs/20261220T162951146898Z",
    474: ROOT / "experiments/p474_gonderge_ve_parca/runs/20261220T164330477806Z",
    477: ROOT / "experiments/p477_ken_yargi_siniri/runs/20261220T172124321778Z",
}
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P480" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 33
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P480 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P480 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "acik.tsv", PREV / "konumlar.tsv", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    for n, folder in BANK.items():
        for f in ("birimler.jsonl","izler.jsonl","result.json"):
            require(rel(folder/f) in sources,rel(folder/f))
    return sources


def inputs():
    blocked = {r["position"] for key in ("yazim","aday_eksigi")
               for r in read(P416/("kontrol_"+key+".json"))["rows"]}
    results = read(RUN/"result.json")
    report = read(PREV/"kosu_incelemesi.json")
    require(results["totals"]==report["totals"] and report["multiple_addresses"]==16,"P480")
    prior = {(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    entries = {(v["package"],v["position"]):v for r in lines(RUN/"birimler.jsonl") for v in r["entries"]}
    require(len(entries)==6834 and prior.keys()==entries.keys() and len(blocked)==55 and not blocked.intersection(k for n,k in prior),
            "Kapsam")
    questions = []
    for r in results["rows"]:
        k,n = r["position"],r["package"]
        e = entries[n,k]
        paths = prior[n,k]["full"]
        require(r["full"]["paths"]==paths and r["raw"]==e["raw"] and r["observed"]==e["branch"],k)
        q = {f:r[f] for f in ("package","position","raw","branch","observed","status","target","source",
                               "preferred","expected_head","original_head")}
        q["baseline"] = r["full"]
        q["size"] = r["full"]["count"] if r["size"] is not None else None
        q["group"] = "çoklu" if r["full"]["multi"] else "korunan" if r["full"]["one"] else "diğer"
        questions.append(q)
    require(len(questions)==len({(q["package"],q["position"]) for q in questions})==389
            and len({q["position"] for q in questions})==365 and
            Counter(q["group"] for q in questions)=={"çoklu":17,"korunan":340,"diğer":32}
            and len({q["position"] for q in questions if q["group"]=="çoklu"})==16
            and sum(q["status"]=="uyum" for q in questions)==383,"Soru grupları")
    focus = [dict(package=r["paket"],position=r["adres"],raw=r["yazım"],group=r["grup"],
                  review=bool(r["ad_okumasını_incele"])) for r in report["side_review"]]
    require(len(focus)==9 and sum(r["review"] for r in focus)==4 and
            {(x["package"],x["position"]) for x in focus}==
            {(x["package"],x["position"]) for x in results["comparison"]["extra"]},"P480 yan etkileri")
    return dict(phase="P481",questions=questions,focus=focus,excluded=sorted(blocked),applied=False,experiment_started=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P481.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=5913, traces=6834, targets=389, addresses=365, multiple=17, multiple_addresses=16, protected=340, side=9, gaps=6,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P481", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P481", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P481 hazır. BASLAT.cmd ile başlatılır."))
    print("P481", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
