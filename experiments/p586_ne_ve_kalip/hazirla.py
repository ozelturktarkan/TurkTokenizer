"""P585 geniş tabanı, kayıtlı puanlar ve hazırlık makbuzları."""
from pathlib import Path
from experiments.p585_esit_liderler import hazirla as prev
from experiments.p585_esit_liderler.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T062728668084Z"
TIES = prev.TIES
POOL = prev.POOL
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "6706f6eb7fc836d26d7f39dc5a6f4a257e3f14338fb252b2b8297245a0ce1664"
GROUPS = {"ne":67,"Ne":12,"NE":3}
PROTECT = dict(correct=22159,blocks=27,history=489,last19=19,extra10=10,prior140=140,
               conjunction=1,ne_correct=71,unknown=5,contrasts=3,source_review=7,gaps=98)
TABLES = dict(correct="koruma_22159.tsv.gz",blocks="engel_27.tsv",history="tarihsel_489.tsv",
              last19="kazanim_19.tsv",extra10="ek_10.tsv",prior140="onceki_140.tsv",
              conjunction="baglac_1.tsv",ne_correct="ne_dogru_71.tsv",unknown="belirsiz_5.tsv",
              contrasts="karsit_3.tsv",source_review="kaynak_7.tsv",gaps="aday_eksik_98.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_82.tsv","adaylar_507.tsv",
         "p585_degisiklik_21.tsv","geri_alma_2.tsv","diger_yanlis_4.tsv","gruplar.tsv",
         "degisimler.tsv","kayiplar.tsv","sonuclar.json","SONUC.md",*TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP,"P585 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P585" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name and r["tie_run"]==TIES.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"),"P585 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P585" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P585 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P585",preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),ties=digest(TIES/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,all_ties=13374,pairs=6299,leaders=50240),"P585 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P586 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P586" and cfg["base"]=="genis" and cfg["arms"]==["kalip","baglam"]
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["tie_run"]==TIES.name and cfg["pool_run"]==POOL.name
            and cfg["groups"]==GROUPS and cfg["review"]==STAMP and cfg["protections"]==PROTECT,
            "P586 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha,name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
