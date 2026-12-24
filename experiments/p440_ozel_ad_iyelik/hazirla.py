"""P440 hazırlığı. Yalnız önceki dosyalar, sözdizimi ve girdi yapıları."""
from collections import Counter
from pathlib import Path
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent/"p439_iyelik_kisi"
RUN = PREV/"runs/20261218T160529126873Z"
LEDGER = HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
PIN = "1b91d5a93870f27981be06dcfd42367d92f2d474437a6db7d289705302074f6d"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P439 kayıtlı TRAIN ve tasarımlar · P440 kontrollü öbekler"
FILES = ("__init__.py","BASLAT.cmd","run.py","hazirla.py","ozel.py","izler.py","olcum.py",
         "kontrol.py","kosu_denetimi.py","rapor.py","metinler.json","beklentiler.json",
         "README.md","YONTEM.md")
FOCUS = (("1.2.401/8","1.2.401/9"), ("3.8.27/4","3.8.27/5"), ("3.274.1/1","3.274.1/3"),
         ("3.109.41/7","3.109.41/8"), ("2.1.3042/4","2.1.3042/5"))


def require(ok, label):
    if not ok:
        raise ValueError(str(label))


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def rel(p):
    return p.relative_to(ROOT).as_posix()


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def lines(p):
    opener = gzip.open if p.suffix==".gz" else open
    with opener(p,"rt",encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def build():
    sources={}
    def pin(p, expected):
        require(digest(p)==expected, rel(p))
        sources[rel(p)]=expected
    note=PREV/"kosu_inceleme_makbuzu.json"
    pin(note,PIN)
    proof=read(note)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    rc=read(RUN/"receipt.json")
    prep=read(PREV/"preparation.json")
    require(read(PREV/"status.json")["state"]=="COMPLETE" and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["phase"]=="P439"
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1 and
            not any(rc[k] for k in ("training_applied","calibration_applied","sealed_test_used",
                                      "applied","production_changed")), "P439")
    for base,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),(PREV,proof["outputs"])):
        for name,expected in table.items():
            pin(base/name,expected)
    lock=read(ROOT/"releases/p21-stable/lock.json")
    require(lock["a1_contract_id"]==A1 and lock["vocabulary_size"]==345127 and
            rel(LEDGER) in sources and rel(ROOT/"releases/p21-stable/lock.json") in sources, "P21")
    reviewed=read(PREV/"kosu_incelemesi.json")["proper_noun_controls"]
    require(len(reviewed)==5 and {tuple(x["addresses"]) for x in reviewed}==set(FOCUS), "Beş adres")
    texts,specs=read(HERE/"metinler.json"),read(HERE/"beklentiler.json")
    require(list(texts)==[b["id"] for b in specs] and len(specs)==len(set(map(tuple,texts.values())))==65,
            "Tasarım kimliği")
    require(all(len(t)==2 and all(w and not any(c.isspace() for c in w) for w in t)
                for t in texts.values()),"İki sözcük")
    groups=Counter(s["kind"] for s in specs)
    require(groups=={"matrix":50,"curly":5,"transfer":5,"outer":5} and
            sum(s["positive"] for s in specs)==25, "Tasarım grupları")
    for name in ("Zina","Nadya"):
        subset=[b for b in specs if b["kind"]=="matrix" and b["lemma"]==name.lower()]
        require(len({(b["pronoun"],b["events"][0]) for b in subset})==25 and
                sum(b["positive"] for b in subset)==5,name)
    # Eski kayıt satırlarında bulunduğu varsayılan alanlar. Yeni kural çağrılmaz.
    states=Counter()
    active=0
    for row in lines(RUN/"train.jsonl"):
        t=row["trial"]
        states[t["state"]]+=1
        active+=t["active"]
        require(len(row["addresses"])==len(row["raw"])==2 and
                all(k in t for k in ("new","pairs","signals","applied")) and
                (not t["active"] or "before_person" in t), "P439 iz şeması")
    require(states==prep["inventory"]["states"] and active==rc["split_counts"]["active"], "TRAIN")
    inv=dict(states=states,active=active,cache=prep["inventory"]["cache"],controls=5,
             design=groups,previous_design=len(read(RUN/"result.json")["design"]))
    files=[HERE/f for f in FILES]+[ROOT/"DEVAM-NOKTASI-P440.md"]
    for p in files:
        if p.suffix==".py":
            compile(p.read_text(encoding="utf-8-sig"),rel(p),"exec")
    manifest=dict(phase="P440",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
                  sources=sources,package={rel(p):digest(p) for p in files},agent_draft=True,
                  model_training=False,training_applied=False,calibration_applied=False,
                  production_changed=False,sealed_test_used=False,applied=False)
    target=HERE/"preparation.json"
    if (HERE/"LATEST_RUN.txt").exists():
        require(read(target)==manifest,"Koşu başladı. Hazırlık korunuyor.")
    else:
        target.write_bytes((json.dumps(manifest,ensure_ascii=False,indent=2)+"\n").encode())
        ready=dict(phase="P440",state="READY",run=None,experiment_started=False,
                   message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak.",preparation=digest(target))
        (HERE/"status.json").write_bytes((json.dumps(ready,ensure_ascii=False,indent=2)+"\n").encode())
    print("P440",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
