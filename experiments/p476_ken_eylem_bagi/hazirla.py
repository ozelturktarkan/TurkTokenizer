"""P476 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p476_ken_eylem_bagi.dosya import save

PREV = HERE.parent / "p474_gonderge_ve_parca"
RUN = PREV / "runs/20261220T164330477806Z"
PIN = "dac39c3b53e33ee756efd73a54bfa3776768a1d82c7cd8bf7817995ca39b7d27"
SPLIT = "P476 · -ken · 138 TRAIN, 14 koruma ve bir karşı örnek"
BASE468 = HERE.parent / "p468_zaman_eylem_zinciri"
RUN468 = BASE468 / "runs/20261220T151237586602Z"
RUN470 = HERE.parent / "p470_kosul_birlesik_yuklem/runs/20261220T153910611118Z"
ARCH = HERE.parent / "p475_toplu_dal_denetimi_archive"
FAILED = HERE / "runs/20261220T170220157282Z"
ORIGINAL = HERE / "revisions/solda_aktarim"
OLD_TAG = "84b3a431979dfcc9defa9ba5693bcb8627ca5e9a271d47a59e8e8bba7a8f1106"
FILES = ("ek.json", "__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md",
         "girdiler.json", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P474" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 48
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P474 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P474 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "girdiler.json", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    pin(ARCH/"receipt.json","775052a46de344a5dc603cc1b38cc50d15388ae30cec0d29abd8cbb0792d0022")
    archive = read(ARCH/"receipt.json")
    require(archive["source_run"]==RUN.name and not archive["experiment_started"],"P475")
    for f,h in archive["output_sha256"].items():
        pin(ARCH/f,h)
    for f in (BASE468/"bag.py", BASE468/"girdiler.json",RUN468/"result.json",RUN468/"birimler.jsonl",RUN470/"izler.jsonl"):
        require(rel(f) in sources,rel(f))
    original_sources = sources.copy()
    pin(ORIGINAL/"preparation.json",OLD_TAG)
    previous = read(ORIGINAL/"preparation.json")
    require(previous["sources"]==original_sources,"P476 kaynakları")
    for name in ("bag.py","kontrol.py","hazirla.py","YONTEM.md"):
        pin(ORIGINAL/name,previous["package"][rel(HERE/name)])
    pin(FAILED/"run.json","d5112232dcfa0e3a872c67f6211b5b71e7051d2e1647a4a7228fae851e3f48f2")
    pin(FAILED/"status.json","8f3a560b1190b0221ded48a938ede4fb375dfdda3f6c9036cd32380672849de3")
    pin(FAILED/"run.log","21c959d1ba822a46924250629cf036ad341a930130608b6ebf8b518900aebc98")
    return sources


def inputs():
    data = read(BASE468/"girdiler.json")
    ext = read(HERE/"ek.json")
    require(len(data)==153 and len(ext)==29 and not set(data)&set(ext),"Metin sayıları")
    blocked = {x["position"] for g in ("yazim","aday_eksigi") for x in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(blocked)==55,"Kontroller")
    for code,words in {**data,**ext}.items():
        require(words and all(words) and not blocked.intersection(code+"/"+str(i) for i in range(len(words))),code)
        if code in ext:
            doc,n = code.rsplit(".",1)
            before = doc+"."+str(int(n)-1)
            require(before in data and any(any(c in s for c in ('"','“','”')) for s in data[before]),code)
    old = read(RUN468/"result.json")
    baseline = {v["position"]:v for v in lines(RUN470/"izler.jsonl") if v.get("control_468")}
    summary = read(ARCH/"summary.json")
    require(len(baseline)==2768 and len(old["rows"])==152 and len(old["controls"])==1,"P468")
    require(summary["ken"]["questions"]==71 and summary["through"]=="P474","P475")
    items = {}
    for r in old["rows"]+old["controls"]:
        k=r["position"]
        v=baseline[k]
        require(data[r["code"]][r["index"]]==r["raw"]==v["raw"],k)
        match=bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"])
        kind=("korunan" if match else "açık") if r["branch"]=="K12.1" else "diğer" if r["branch"] else "karşı"
        if r["anchor"]:
            sid,j=r["anchor"].split("/")
            require(sid in data or sid in ext,sid)
            require(int(j)<len((data if sid in data else ext)[sid]),r["anchor"])
        items[k]=dict(position=k,raw=r["raw"],branch=r["branch"],anchor=r["anchor"],preferred=r["preferred"],
                      kind=r["kind"],group=kind,old_match=match,old_branch=v["branch"],old_anchor=v["anchor"])
    require(Counter(r["group"] for r in items.values())=={"korunan":67,"açık":71,"diğer":14,"karşı":1},"P470 tabanı")
    require(all(r["old_match"] for r in items.values() if r["group"]=="diğer"),"Diğer dallar")
    return data,dict(phase="P476",items=items,excluded=sorted(blocked),applied=False,experiment_started=False)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P476.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), targets=138, comparison=14, negative=1, previous=67, open_count=71, extra_records=29,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P476", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    manifest["revision"] = dict(previous_run=FAILED.name,previous_preparation=OLD_TAG,
                                change="Bitişik aktarım fiilinin bağlam kanıtı")
    latest = (HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip() if started else None
    if latest==FAILED.name and digest(tag)==OLD_TAG:
        state = read(FAILED/"status.json")
        require(read(HERE/"status.json")==state and state["state"]=="FAILED"
                and state["message"]=="Solda aktarım" and state["preparation"]==OLD_TAG
                and not (HERE/"LATEST_COMPLETE.txt").exists()
                and not (FAILED/"tarama.json").exists() and not (FAILED/"receipt.json").exists(),
                "İlk koşunun durumu değişti")
        save(tag,manifest)
    elif started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
    if not started or latest==FAILED.name:
        save(HERE / "status.json", dict(phase="P476", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, previous_run=FAILED.name,
             message="Solda aktarım düzeltmesi hazır. BASLAT.cmd yeni koşu dizini açacak."))
    print("P476", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
