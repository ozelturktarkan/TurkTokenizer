"""P581 ana kolunun ve P578 adaylarının kayıt zinciri."""
from pathlib import Path
from experiments.p581_yuklem_ve_kosul import hazirla as prev
from experiments.p581_yuklem_ve_kosul.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T052931790543Z"
POOL = prev.prev.POOL
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "99de9f72d11b366f2e8086d03760772b3bf0c066bd4052c1b00c5b1580129e96"
GROUPS = {"kök":59, "kök türü":56, "ek zinciri":53, "son tür":10}
PROTECT = dict(correct=22078, blocks=27, history=489, prior57=57, last8=8, spared2=2,
               human_phrase=1, behind=46, same2=2, prior=7, gaps=98, repeats=10, shared=2, multiple=3)
TABLES = dict(correct="koruma_22078.tsv.gz", blocks="engel_27.tsv", history="tarihsel_489.tsv",
              prior57="onceki_57.tsv", last8="son_8.tsv", spared2="onlenen_2.tsv",
              human_phrase="insan_kaynaklari.tsv", behind="geride_46.tsv", same2="eski_ortak_2.tsv",
              prior="kalan_7.tsv", gaps="aday_eksik_98.tsv", repeats="sik_sik_10.tsv",
              shared="ortak_2.tsv", multiple="cok_yollu_3.tsv")
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_178.tsv",
         "adaylar_178.tsv.gz", "tek_farkli_173.tsv", "esitlikler.tsv.gz", "gruplar.tsv",
         "degisimler.tsv", "kayiplar.tsv", "sonuclar.json", "SONUC.md", *TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP, "P581 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P581" and r["run"]==RUN.name and r["pool_run"]==POOL.name
            and not r["rerun"] and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P581 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P581" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P581 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P581", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),base=digest(prev.BASE/"izler.jsonl.gz"),
            hash=digest(RUN/"izler.jsonl.gz"),sentences=2497,slots=28065,leaders=1051,
            narrow=10,wide_only=1), "P581 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P582 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P582" and cfg["base"]=="kosul" and cfg["arms"]==["dar","genis"]
            and cfg["source_run"]==RUN.name and cfg["pool_run"]==POOL.name and cfg["groups"]==GROUPS
            and cfg["review"]==STAMP and cfg["protections"]==PROTECT, "P582 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha, name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
