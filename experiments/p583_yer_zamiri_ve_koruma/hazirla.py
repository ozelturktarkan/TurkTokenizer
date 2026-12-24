"""P582 dar tabanı, geniş öneriler ve makbuzlar."""
from pathlib import Path
from experiments.p582_esit_adaylar import hazirla as prev
from experiments.p582_esit_adaylar.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T054402023572Z"
BASE = prev.RUN
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "e6e7389a47a02f6d28b67eff11f2fef6beef92dbebcbe1d8026ecce6c43b6bfb"
GROUPS = dict(gain_only=10, mixed=13, loss_only=4)
PROTECT = dict(correct=22100, blocks=27, history=489, prior79=79, last22=22,
               outside=28423, rest144=144, behind=46, same2=2, prior=7, gaps=98,
               repeats=10, human_phrase=1)
TABLES = dict(correct="koruma_22100.tsv.gz", blocks="engel_27.tsv", history="tarihsel_489.tsv",
              prior79="onceki_79.tsv", last22="son_22.tsv", rest144="diger_144.tsv",
              behind="geride_46.tsv", same2="eski_ortak_2.tsv", prior="kalan_7.tsv",
              gaps="aday_eksik_98.tsv", repeats="sik_sik_10.tsv", human_phrase="insan_kaynaklari.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_27.tsv",
         "ek_kazanim_12.tsv","eski_kayip_15.tsv","yer_13.tsv","gruplar.tsv",
         "cumleler.tsv","degisimler.tsv","kayiplar.tsv","sonuclar.json","SONUC.md",*TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP,"P582 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P582" and r["run"]==RUN.name and r["source_run"]==BASE.name
            and not r["rerun"] and r["receipt_sha256"]==digest(RUN/"receipt.json"),"P582 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P582" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==BASE.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P582 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P582",preparation=rec["preparation"],
            source=digest(BASE/"izler.jsonl.gz"),pool=digest(prev.POOL/"izler.jsonl.gz"),
            hash=digest(RUN/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
            canonical=73014),"P582 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P583 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P583" and cfg["base"]=="dar" and cfg["arms"]==["ertele","baglam"]
            and cfg["source_run"]==RUN.name and cfg["base_run"]==BASE.name and cfg["groups"]==GROUPS
            and cfg["review"]==STAMP and cfg["protections"]==PROTECT,"P583 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha,name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
