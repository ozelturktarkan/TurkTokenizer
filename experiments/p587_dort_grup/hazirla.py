"""P586 bağlam tabanı, kayıtlı puanlar ve hazırlık makbuzları."""
from pathlib import Path
from experiments.p586_ne_ve_kalip import hazirla as prev
from experiments.p586_ne_ve_kalip.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T063944695607Z"
TIES = prev.TIES
POOL = prev.POOL
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "4b1fa9ac97c9f75b072a0458e7c745d9d7a427998bba3a61e4242ae3751d3ab2"
GROUPS = dict(tied=94,behind=44,same_ids=2,prior=7)
PHYSICAL = dict(distinct=126,shared=12,multiple=9)
PROTECT = dict(correct=22164,blocks=27,history=489,last5=5,prior19=19,prior143=143,
               ne_correct=76,ne_unknown=5,gaps=98,repeats=10)
TABLES = dict(correct="koruma_22164.tsv.gz",blocks="engel_27.tsv",history="tarihsel_489.tsv",
              last5="p586_5.tsv",prior19="p585_19.tsv",prior143="onceki_143.tsv",
              ne_correct="ne_dogru_76.tsv",ne_unknown="ne_belirsiz_5.tsv",gaps="a1_eksik_98.tsv",
              repeats="ikileme_10.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_147.tsv","adaylar_949.tsv",
         "ne_alaka.tsv","tek_farkli_126.tsv","ortak_dizi_12.tsv","coklu_yol_9.tsv",
         "kaynak_inceleme.tsv","gruplar.tsv","degisimler.tsv","kayiplar.tsv","hizasiz_2.tsv",
         "sonuclar.json","SONUC.md",*TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP,"P586 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P586" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name and r["tie_run"]==TIES.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"),"P586 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P586" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P586 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P586",preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,focus=82,focus_sentences=74,candidates=507),"P586 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P587 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P587" and cfg["base"]=="baglam" and cfg["arms"]==["yerel","ipucu"]
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["tie_run"]==TIES.name and cfg["pool_run"]==POOL.name
            and cfg["groups"]==GROUPS and cfg["physical"]==PHYSICAL and cfg["review"]==STAMP and cfg["protections"]==PROTECT,
            "P587 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha,name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
