"""P494 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p494_ken_son_etiket.dosya import save

PREV = HERE.parent / "p493_ortak_karar"
RUN = PREV / "runs/20261220T211656205848Z"
PIN = "76d05d87e9585fff0085c1ae41fc53f9bc1948e7d042d2129f29f9c9563185ae"
SPLIT = "P494 · Geniş zaman ve -ken son etiketi · TRAIN"
PARENT = ROOT / "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA = ROOT / "results_architecture_p21/candidate-delta.jsonl.gz"
RAW = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
EDGES = ROOT / "experiments/p424_train_kapsam/runs/20261217T231946693232Z/tarama.jsonl"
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
         "kontrol.py", "ek.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P493" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 56
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P493 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P493 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, RUN / "inceleme.tsv", PREV / "hedefler.json", RUN / "result.json", PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "ken_adresleri.tsv", PREV / "kalan_5.tsv", PREV / "coklu_adresler.tsv", PREV / "izler.py", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    for n, folder in BANK.items():
        for f in ("birimler.jsonl","izler.jsonl","result.json"):
            require(rel(folder/f) in sources,rel(folder/f))
    data = read(ROOT/"experiments/p424_train_kapsam/preparation.json")["sources"]
    meta = RAW.with_name("repaired-train-manifest.json")
    for f in (RAW,meta):
        pin(f,data[rel(f)])
    require(rel(EDGES) in sources and read(meta)["export_sha256"]==sources[rel(RAW)],"TRAIN kayıtları")
    for f in ("experiments/p424_train_kapsam/tarama.py","experiments/p418_tamlayan_tamlanan/onbellek.json",
              "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz",
              "results_architecture_p21/candidate-delta.jsonl.gz"):
        require(f in sources,f)
    for name,h in read(lock)["files_sha256"].items():
        if name.startswith("morphology_p") or name in ("training_controls/architecture_p12/lexical-review.json","bootstrap.py"):
            pin(ROOT/name,h)
    require(all(f in sources for f in ("morphology_p21.py","morphology_p11.py","training_controls/architecture_p12/lexical-review.json")),"Kaynak izdüşümü")
    return sources


def inputs():
    goal=read(PREV/"hedefler.json")
    results=read(RUN/"result.json")
    prior={(r["package"],r["position"]):r for r in results["rows"]}
    require(len(prior)==len(goal["questions"])==389 and goal["phase"]=="P493","P493 soruları")
    for q in goal["questions"]:
        r=prior[q["package"],q["position"]]
        require(r["full"]==q["baseline"] and all(r[f]==v for f,v in q.items()),q["position"])
        q["previous"]=r["test"]["both"]
    main=[q for q in goal["questions"] if q["cohort"]=="ana"]
    held=[q for q in goal["questions"] if q["cohort"]=="kaynakla uyum"]
    require(len({q["position"] for q in main})==177 and len(held)==122 and
            Counter(q["previous"]["state"] for q in main)=={"P484":193,"ikisi":5}
            and Counter(q["previous"]["state"] for q in held)=={"ertele":111,"ikisi":11}
            and len(results["comparison"]["extra"])==66,"P493 dağılımı")
    require(len(goal["excluded"])==55 and not set(goal["excluded"])&{q["position"]for q in goal["questions"]},
            "Ayrı kontroller")
    others=[q for q in goal["questions"] if q["cohort"]=="diğer fark"]
    require(len(others)==20 and len({q["position"]for q in main+others})==197 and
            Counter(q["previous"]["state"] for q in others)=={"P484":19,"ikisi":1},"218 soru")
    prior=results["comparison"]["targets"]
    require(len(prior)==len({r["position"] for r in prior})==60 and
            Counter(r["final"]["kind"] for r in prior)=={"varlık":53,"hareket":2,"ertele":5}
            and sum(r["origin"]=="ek" and bool(r["past"]) for r in prior)==13,"P493")
    require(len(results["comparison"]["paired"])==24 and len(results["comparison"]["rivals"])==7,"Rakipler")
    require(not {r["position"] for r in prior} & (set(goal["excluded"])|{q["position"]for q in goal["questions"]}),
            "Ayrı paneller")
    require(results["totals"]["changes"]==0 and results["totals"]["conflicts"]==0 and
            len([r for r in main if r["previous"]["paths"]])==198,"P493 kararları")
    goal.update(phase="P494",previous_run=RUN.name)
    return goal


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P494.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(source_records=5913, source_traces=6834, contexts=503, traces=6887,
               targets=389, addresses=365, multiple=6, multiple_addresses=6, protected=351,
               side=5, supported=357, focus=198, focus_addresses=177, combined=218,
               var_addresses=60, proposals=293, multi_addresses=211, ken_pairs=146, mixed=1, state=5, source_checks=122, gaps=6,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P494", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P494", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P494 hazır. BASLAT.cmd ile başlatılır."))
    print("P494", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
