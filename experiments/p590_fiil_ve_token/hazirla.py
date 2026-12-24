"""P589 geniş tabanı ve P590 kapsamı. A1 ve fiziksel yollar sabittir."""
from pathlib import Path
from experiments.p589_dort_grup_baglam import hazirla as prev
from experiments.p589_dort_grup_baglam.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T072836897471Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "34063b35093507f96362d23b9cdfe91998569201b3bed5f745a1606a26427a1d"
ARMS = ("dar", "genis")
SYSTEMS = ("p589", *ARMS)
BASE = dict(correct=22224, wrong=185, bpe=4634, unknown=1297, split=110)
GROUPS = dict(supported=2,deferred=11,comparison=2)
PROTECT = dict(correct=22224, gains=19, prior41=41, recovered=1, blocks=27, history=489,
               comparison=2, remaining=49, gaps=98, shared=12, multiple=9, repeats=4)
TABLES = dict(correct="koruma_22224.tsv.gz", gains="p589_19.tsv", prior41="p587_41.tsv",
              recovered="p588_duzeltme.tsv", blocks="engel_27.tsv", history="tarihsel_489.tsv",
              comparison="karsit_2.tsv", remaining="diger_49.tsv", gaps="a1_eksik_98.tsv",
              shared="ortak_dizi_12.tsv", multiple="coklu_yol_9.tsv", repeats="ikileme_4.tsv")
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_13.tsv", "adaylar_132.tsv",
         "diziler_78.tsv", "karsit_adaylar_6.tsv", "ortak_yol_7.tsv", "destek_2.tsv", "erteleme_11.tsv",
         "degisimler.tsv", "kayiplar.tsv", "hizasiz_2.tsv", "olcumler.tsv", "sonuclar.json",
         "SONUC.md", *TABLES.values())
PACKAGE = ("__init__.py", "hazirla.py", "izler.py", "kural.py", "kontrol.py",
           "olcum.py", "rapor.py", "run.py", "BASLAT.cmd", "README.md")
SCOPE = dict(positions=28450, sentences=2497, slots=28065, accepted=23708, aligned=23706,
             unaligned=2, focus=13, focus_sentences=13, focus_dev=11, focus_p225=2,
             candidates=132, sequences=78, shared_rival=7, comparison=2, comparison_candidates=6,
             all_candidates=73014, ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P589 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P589" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P589 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P589" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P589 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P589", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P589 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P590 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P590" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P590 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P590 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
