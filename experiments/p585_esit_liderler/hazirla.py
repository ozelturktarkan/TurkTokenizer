"""P584 geniş tabanı, kayıtlı puanlar ve hazırlık makbuzları."""
from pathlib import Path
from experiments.p584_iki_aday import hazirla as prev
from experiments.p584_iki_aday.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T061454558561Z"
TIES = prev.TIES
POOL = prev.POOL
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "dbae0cdf08a1d6897aad79ea804779c8ab84f68bd6adb750bf04df637e81e93c"
GROUPS = {"kök":40,"kök türü":36,"ek zinciri":33,"son tür":5}
PROTECT = dict(correct=22142,blocks=27,history=489,prior121=121,last30=30,extra15=15,
               locked=2,shared=2,multiple=3,source_review=1,behind=46,same2=2,prior=7,gaps=98,repeats=10)
TABLES = dict(correct="koruma_22142.tsv.gz",blocks="engel_27.tsv",history="tarihsel_489.tsv",
              prior121="onceki_121.tsv",last30="son_30.tsv",extra15="ek_15.tsv",locked="ikileme_2.tsv",
              shared="ortak_2.tsv",multiple="coklu_yol_3.tsv",source_review="marka_1.tsv",
              behind="geride_46.tsv",same2="eski_ortak_2.tsv",prior="kalan_7.tsv",
              gaps="aday_eksik_98.tsv",repeats="sik_sik_10.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_114.tsv","adaylar_687.tsv",
         "tek_farkli_107.tsv","esitlikler_13374.tsv.gz","gruplar.tsv","degisimler.tsv","kayiplar.tsv",
         "ikili_22.tsv","coklu_92.tsv","kaynak_inceleme.tsv","sonuclar.json","SONUC.md",*TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP,"P584 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P584" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name and r["tie_run"]==TIES.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"),"P584 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P584" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P584 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P584",preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),ties=digest(TIES/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,all_ties=13374,pairs=6299),"P584 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P585 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P585" and cfg["base"]=="genis" and cfg["arms"]==["dar","genis"]
            and cfg["source_run"]==RUN.name and cfg["tie_run"]==TIES.name and cfg["pool_run"]==POOL.name
            and cfg["groups"]==GROUPS and cfg["review"]==STAMP and cfg["protections"]==PROTECT,
            "P585 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha,name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
