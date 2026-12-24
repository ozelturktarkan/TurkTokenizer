"""P479 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
import csv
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
from experiments.p479_ortak_fiziksel_yol.dosya import save

PREV = HERE.parent / "p478_madan_uzak_bag"
RUN = PREV / "runs/20261220T175239102083Z"
PIN = "fb47dec6cb2a4739bd65df81e44bd6e37a9a803fc5662cfe08e79db8f8b1b5ee"
SPLIT = "P479 · Ortak fiziksel yol · 24 çift görev ve 29 tek görevli çoklu adres · TRAIN"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P478" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 37
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P478 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P478 durumu")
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
    with (PREV/"konumlar.tsv").open(encoding="utf-8-sig",newline="") as f:
        inventory = list(csv.DictReader(f,delimiter="\t"))
    results = {n:{r["position"]:r for r in read(BANK[n]/"result.json")["rows"]} for n in range(466,475)}
    multiplicity = Counter(z["adres"] for z in inventory)
    require(len(inventory)==389 and len(multiplicity)==365 and not blocked.intersection(multiplicity)
            and len(blocked)==55 and Counter(multiplicity.values())=={1:341,2:24},"Envanter")
    questions = []
    for z in inventory:
        n,k = int(z["kaynak"]),z["adres"]
        r = results[n].pop(k)
        require(r["raw"]==z["yazım"] and r["branch"]==z["dal"],k)
        prefs = r["preferred"]
        if not isinstance(prefs,list):
            prefs = [prefs] if prefs else []
        count = int(z["uyumlu_yol"]) if z["uyumlu_yol"] else None
        group = "çift" if multiplicity[k]==2 else "çoklu" if count and count>1 else "diğer"
        questions.append(dict(package=n,position=k,raw=r["raw"],branch=r["branch"],observed=z["öneri"] or None,
                              status=z["durum"],target=z["hedef"],source=r["source"],preferred=prefs,
                              size=count,group=group,expected_head=z["dayanak"],original_head=z["bulunan"]))
    require(not any(results.values()) and Counter(z["group"] for z in questions)=={"çift":48,"çoklu":29,"diğer":312}
            and sum(z["status"]=="uyum" for z in questions)==383,"Soru grupları")
    require(Counter(z["branch"] for z in questions if z["group"]=="çift")==
            {"K10.2":21,"K12.1":21,"K16.3":3,"K17.2":3},"Çift görevler")
    require(sum((z["size"] or 0)>1 for z in questions)==53 and sum(z["size"]==1 for z in questions)==304,
            "Yol sayıları")
    return dict(phase="P479",questions=questions,excluded=sorted(blocked),applied=False,experiment_started=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P479.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=5913, traces=6834, targets=389, addresses=365, paired=24, comparison=29, gaps=6,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P479", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P479", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P479 hazır. BASLAT.cmd ile başlatılır."))
    print("P479", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
