"""P579 bağlam tabanını ve P580'de kaydedilmiş iki kolu doğrula."""
from pathlib import Path
from experiments.p580_zayif_kanit import hazirla as prev
from experiments.p580_zayif_kanit.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T051623183988Z"
BASE = prev.RUN
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "0dde1d6de2bd112847c7d9478df399979e188b34ffe0c80632b2020956f8f77a"
PROTECT = dict(prev.PROTECT, human_phrase=1, outside=28440)
TABLES = dict(correct="koruma_22070.tsv.gz", blocks="engel_27.tsv", history="tarihsel_489.tsv",
              prior49="onceki_49.tsv", last14="son_14.tsv", spared9="onlenen_9.tsv",
              repeats="sik_sik_10.tsv", comparison="karsilastirma_224.tsv",
              remaining7="kalan_7.tsv", gaps="aday_eksik_98.tsv", same2="ayni_kimlik_2.tsv",
              human_phrase="insan_kaynaklari.tsv")
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_10.tsv",
         "kazanim_8.tsv", "kayip_2.tsv", "durum_degisim_3.tsv", "degisimler.tsv",
         "kayiplar.tsv", "sonuclar.json", "SONUC.md", *TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP, "P580 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P580" and r["run"]==RUN.name and r["source_run"]==BASE.name
            and not r["rerun"] and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P580 koşusu")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P580" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==BASE.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P580 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P580", preparation=rec["preparation"],
            source=digest(BASE/"izler.jsonl.gz"), pool=digest(prev.POOL/"izler.jsonl.gz"),
            hash=digest(RUN/"izler.jsonl.gz"), sentences=2497, slots=28065, accepted=23708,
            canonical=73014), "P580 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P581 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P581" and cfg["base"]=="baglam" and cfg["arms"]==["ertele","kosul"]
            and cfg["source_run"]==RUN.name and cfg["base_run"]==BASE.name
            and cfg["review"]==STAMP and cfg["protections"]==PROTECT, "P581 deney planı")
    for name, sha in cfg["package"].items():
        require(digest(HERE/name)==sha, name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
