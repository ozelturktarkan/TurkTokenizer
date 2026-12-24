"""P478 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p478_madan_uzak_bag.dosya import save

PREV = HERE.parent / "p477_ken_yargi_siniri"
RUN = PREV / "runs/20261220T172124321778Z"
PIN = "71fed2f2b6768b9761193a9a9cb2d97479fbb9b06cefa553bbb63fff3ded791b"
SPLIT = "P478 · -madan / -meden · 22 ana, iki kontrol, 13 ek biçim ve altı ayrı aday denetimi · TRAIN"
BANK = {
    467: ROOT / "experiments/p467_kisi_istek_iyelik/runs/20261220T150003524732Z",
    468: ROOT / "experiments/p468_zaman_eylem_zinciri/runs/20261220T151237586602Z",
    469: ROOT / "experiments/p469_madan_zaman_kosul/runs/20261220T152613068888Z",
    470: ROOT / "experiments/p470_kosul_birlesik_yuklem/runs/20261220T153910611118Z",
    471: ROOT / "experiments/p471_derece_kapsam/runs/20261220T155111025627Z",
    472: ROOT / "experiments/p472_yuklem_niteleme/runs/20261220T160323784687Z",
    473: ROOT / "experiments/p473_gecmis_ve_cati/runs/20261220T162951146898Z",
    474: ROOT / "experiments/p474_gonderge_ve_parca/runs/20261220T164330477806Z",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P477" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 52
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P477 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P477 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "acik.tsv", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    for n, folder in BANK.items():
        for f in ("birimler.jsonl","izler.jsonl","result.json"):
            require(rel(folder/f) in sources,rel(folder/f))
    return sources


def documents():
    base = {g["code"]:dict(code=g["code"],units=g["units"],probe=False)
            for g in lines(BANK[469]/"birimler.jsonl")}
    extra = {}
    for folder in BANK.values():
        for doc in lines(folder/"birimler.jsonl"):
            code = doc["code"]
            if code in base or not any(u["raw"].lower().endswith(("madan","meden")) for u in doc["units"]):
                continue
            if code in extra:
                require(extra[code]["units"]==doc["units"],code)
            extra[code] = dict(code=code,units=doc["units"],probe=True)
    require(len(base)==24 and len(extra)==13,"Cümleler")
    return list(base.values())+list(extra.values())


def inputs():
    blocked = {r["position"] for key in ("yazim","aday_eksigi")
               for r in read(P416/("kontrol_"+key+".json"))["rows"]}
    docs = documents()
    units = {u["address"]:u for doc in docs for u in doc["units"]}
    prior = {v["position"]:v for v in lines(BANK[470]/"izler.jsonl") if v.get("control_469")}
    require(len(units)==653 and len(blocked)==55 and not units.keys() & blocked, "Kapsam")
    require(len(prior)==399 and set(prior)=={u["address"] for doc in docs if not doc["probe"]
            for u in doc["units"]},"P470 tabanı")
    for k,v in prior.items():
        require(v["raw"]==units[k]["raw"] and v["kept"]==units[k]["keys"] and not v["applied"],k)
    prev = read(BANK[469]/"result.json")
    review = read(PREV/"kosu_incelemesi.json")
    require(review["open"]["questions"]==7 and review["total"]["questions"]==389,"P477")
    items = {}
    for r in prev["rows"]+prev["controls"]:
        k = r["position"]
        v = prior[k]
        hit = r["branch"]==v["branch"] and v["anchor"]==r["anchor"] and v["event"] in r["events"]
        require(k not in items and r["raw"]==v["raw"],k)
        group = ("korunan" if hit else "açık") if r["group"]=="ana" else "kontrol"
        items[k] = dict(position=k,raw=r["raw"],branch=r["branch"],anchor=r["anchor"],
                        events=r["events"],preferred=r["preferred"],source=r["source"],
                        group=group,old_match=hit,old_branch=v["branch"],old_anchor=v["anchor"])
    require(Counter(r["group"] for r in items.values())=={"korunan":21,"açık":1,"kontrol":2}
            and all(r["old_match"] for r in items.values() if r["group"]=="kontrol"),"P469 ve P470")
    gaps = []
    for r in review["other_open"]:
        k,n = r["adres"],int(r["kaynak"])
        if n==469:
            require(items[k]["group"]=="açık" and items[k]["branch"]=="K13.3",k)
            continue
        require(n in (471,472,473) and k not in blocked,k)
        src = next(z for z in read(BANK[n]/"result.json")["rows"] if z["position"]==k)
        address = r["eksik_dayanak"] or k
        require(address not in blocked and src["branch"]==r["dal"] and src["raw"]==r["yazım"],k)
        gaps.append(dict(position=k,raw=r["yazım"],branch=r["dal"],package=n,address=address,
                         kind="baş" if r["eksik_dayanak"] else "çatı",preferred=src["preferred"]))
    require(Counter(r["kind"] for r in gaps)=={"baş":2,"çatı":4},"Altı ayrı denetim")
    return dict(phase="P478",items=items,gaps=gaps,excluded=sorted(blocked),applied=False,experiment_started=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P478.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=24, targets=22, comparison=2, previous=21, open_count=1, extra_records=13, gaps=6,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P478", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P478", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P478 hazır. BASLAT.cmd ile başlatılır."))
    print("P478", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
