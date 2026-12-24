"""P489 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p489_dort_baglam.dosya import save

PREV = HERE.parent / "p488_ken_aktarim"
RUN = PREV / "runs/20261220T201803572380Z"
PHYSICAL = HERE.parent / "p484_alti_cift/runs/20261220T190450116921Z"
PIN = "f14bdf797bf91c4125bda6f178c7aad27212b2107b073d5bfdd8da6e045925d6"
SPLIT = "P489 · Dört grupta 20 kaynak farkı ve 198 koruma · TRAIN"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P488" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 48
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P488 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P488 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PHYSICAL / "izler.jsonl", PREV / "hedefler.json", RUN / "result.json", PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "acik.tsv", PREV / "konumlar.tsv", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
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
    return sources


def inputs():
    goal=read(PREV/"hedefler.json")
    results=read(RUN/"result.json")
    prior={(r["package"],r["position"]):r for r in results["rows"]}
    require(len(prior)==len(goal["questions"])==389 and goal["phase"]=="P488","P488 soruları")
    for q in goal["questions"]:
        r=prior[q["package"],q["position"]]
        require(r["full"]==q["baseline"] and all(r[f]==v for f,v in q.items()),q["position"])
        q["previous"]=r["test"]["both"]
    main=[q for q in goal["questions"] if q["cohort"]=="ana"]
    held=[q for q in goal["questions"] if q["cohort"]=="kaynakla uyum"]
    require(len({q["position"] for q in main})==177 and len(held)==122 and
            Counter(q["previous"]["state"] for q in main)=={"P484":193,"ikisi":5}
            and Counter(q["previous"]["state"] for q in held)=={"ertele":117,"ikisi":5}
            and len(results["comparison"]["extra"])==42,"P488 dağılımı")
    require(len(goal["excluded"])==55 and not set(goal["excluded"])&{q["position"]for q in goal["questions"]},
            "Ayrı kontroller")
    families={"çekim":["K09.3","K09.4"],"kişi adı":["K02.1"],
              "ad ve eylem":["K14.1","K14.2"],"öbek görevi":["K09.2","K16.4","K06.1"]}
    groups={b:g for g,bs in families.items() for b in bs}
    selected=[q for q in goal["questions"] if q["cohort"]=="diğer fark"]
    require(Counter(groups[q["branch"]] for q in selected)=={"çekim":6,"kişi adı":7,"ad ve eylem":4,"öbek görevi":3}
            and len({q["position"]for q in selected})==20 and all(not q["previous"]["paths"] for q in selected),
            "Önceki 20 fark")
    require(results["totals"]["forms"]=={"tek":33,"yalnız son etiket":156,"diğer çoklu":9,"erteleme":0},
            "P488 gösterimleri")
    source=list(lines(BANK[474]/"birimler.jsonl"))
    require(len({v["code"]for v in source})==len(source) and not set(goal["excluded"])&
            {w["address"]for v in source for w in v["units"]},"Gönderge bankası")
    goal.update(phase="P489",previous_run=RUN.name,panels=families)
    return goal


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P489.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=5913, traces=6834, targets=389, addresses=365, multiple=6, multiple_addresses=6, protected=351, side=5, supported=357, focus=198, focus_addresses=177, deferred=20, retained=198, source_checks=122, gaps=6,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P489", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P489", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P489 hazır. BASLAT.cmd ile başlatılır."))
    print("P489", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
