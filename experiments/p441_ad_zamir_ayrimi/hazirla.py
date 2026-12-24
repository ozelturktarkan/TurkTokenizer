"""P441. Yalnız hazırlık, makbuz ve veri yapısı denetimleri."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p440_ozel_ad_iyelik"
RUN=PREV/"runs/20261218T162351519193Z"
OLDER=HERE.parent/"p439_iyelik_kisi"
OLD_RUN=OLDER/"runs/20261218T160529126873Z"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
CACHE=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
REGISTRY=ROOT/"registry/s05-v0.3.1.json"
PIN="f891cee5d654bb59db166f2f9c00d671494845dfbb6b9ac8b1d46bebdb818489"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT="P440 TRAIN · P439 ve P440 tasarımları · geliştirme"
FILES=("__init__.py","hazirla.py","run.py","BASLAT.cmd","ayrim.py","izler.py","olcum.py",
       "kontrol.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md")


def require(ok,msg):
    if not ok:
        raise ValueError(str(msg))


def rel(f):
    return f.relative_to(ROOT).as_posix()


def read(f):
    return json.loads(f.read_text(encoding="utf-8-sig"))


def lines(f):
    opener=gzip.open if f.suffix==".gz" else open
    with opener(f,"rt",encoding="utf8") as stream:
        for line in stream:
            yield json.loads(line)


def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def build():
    sources={}
    def pin(f,sha):
        require(digest(f)==sha,rel(f))
        sources[rel(f)]=sha
    note=PREV/"kosu_inceleme_makbuzu.json"
    pin(note,PIN)
    proof=read(note)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    receipt=read(RUN/"receipt.json")
    prep=read(PREV/"preparation.json")
    require(receipt["phase"]=="P440" and receipt["source_run"]==OLD_RUN.name and
            receipt["preparation"]==proof["preparation_sha256"] and
            receipt["a1_contract_id"]==prep["a1_contract_id"]==A1 and proof["run"]==RUN.name and
            read(PREV/"status.json")["state"]=="COMPLETE" and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name and
            not any(receipt[k] for k in ("training_applied","calibration_applied","production_changed",
                                         "applied","sealed_test_used")),"P440")
    for base,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,receipt["outputs"]),(PREV,proof["outputs"])):
        for k,h in table.items():
            pin(base/k,h)
    lock=read(ROOT/"releases/p21-stable/lock.json")
    require(lock["vocabulary_size"]==345127 and lock["a1_contract_id"]==A1,"P21")
    for f in (REGISTRY,ROOT/"grammar_p9.py"):
        pin(f,lock["files_sha256"][rel(f)])
    for f in (LEDGER,CACHE,DELTA,OLD_RUN/"tasarim.jsonl",OLD_RUN/"result.json",
              OLD_RUN/"karsilastirma.json",OLDER/"beklentiler.json",PREV/"beklentiler.json",
              HERE.parent/"p421_yanlis_askiya_alma/beklentiler.json"):
        require(rel(f) in sources,rel(f))
    focus=read(PREV/"kosu_incelemesi.json")
    group=focus["owner_review"]["rows"]
    designs={**focus["unchanged_risks"],**focus["earlier_risks"]}
    require(len(group)==len({tuple(r["addresses"]) for r in group})==23
            and sum(len(r["noun_pairs"]) for r in group)==56 and len(designs)==9
            and sum(map(len,designs.values()))==12,"Odak kayıtları")
    train={tuple(r["addresses"]):r for r in lines(RUN/"train.jsonl")}
    require(len(train)==18376 and all(train[tuple(r["addresses"])]["after"]==r["pairs"]
            for r in group),"TRAIN")
    states=Counter(r["gate"] for r in train.values())
    require(states==prep["inventory"]["states"],"Bağ durumları")
    old={r["case"]:r for r in lines(OLD_RUN/"tasarim.jsonl")}
    edges=list(lines(RUN/"onceki.jsonl"))
    fresh=list(lines(RUN/"tasarim.jsonl"))
    require(len(old)==len(edges)==44 and {r["case"] for r in edges}==set(old)
            and len(fresh)==65 and all(r["aligned"] and len(r["units"])==2 for r in fresh),"Tasarım")
    require(len(read(OLD_RUN/"result.json")["design"])==45 and len(read(RUN/"result.json")["design"])==65,
            "Beklentiler")
    inv=dict(states=states,focus=23,risks=9,prior_design=45,design=65,cache=prep["inventory"]["cache"])
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P441.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    obj=dict(phase="P441",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,model_training=False,
             training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if (HERE/"LATEST_RUN.txt").exists():
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        tag.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+"\n").encode())
        status=dict(phase="P441",state="READY",experiment_started=False,run=None,preparation=digest(tag),
                    message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak.")
        (HERE/"status.json").write_bytes((json.dumps(status,indent=2,ensure_ascii=False)+"\n").encode())
    print("P441",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
