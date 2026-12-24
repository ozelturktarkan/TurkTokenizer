"""P591 geniş kolu, koruma listeleri ve dört inceleme grubu."""
from pathlib import Path
from experiments.p591_sabit_dizi_tur import hazirla as prev
from experiments.p591_sabit_dizi_tur.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T081308755101Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "b73836776eb90cd76c08643045b4debb7fd6ac3c170ee5538b7e7fd04966b864"
ARMS = ("dar","genis")
SYSTEMS = ("p591",*ARMS)
BASE = dict(correct=22238,wrong=171,bpe=4634,unknown=1297,split=110)
GROUPS = dict(root=22,pos=14,suffix=24,repeats=4)
PROTECT = dict(correct=22238,token=21663,gains=12,flagged=7,prior2=2,prior19=19,prior41=41,
               recovered=1,blocks=27,history=489,gaps=98,multiple=9)
TABLES = dict(correct="koruma_22238.tsv.gz",token="dizi_21663.tsv.gz",gains="p591_12.tsv",
              flagged="p591_yorum_7.tsv",prior2="p590_2.tsv",prior19="p589_19.tsv",
              prior41="p587_41.tsv",recovered="p588_duzeltme.tsv",blocks="engel_27.tsv",
              history="tarihsel_489.tsv",gaps="a1_eksik_98.tsv",multiple="coklu_yol_9.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_64.tsv","adaylar_393.tsv",
         "kaynak_suphesi.tsv","kaynak_ayrimi.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py","kaynak.json",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=64,focus_sentences=61,focus_dev=43,focus_p225=21,
             candidates=393,by_group=dict(root=85,pos=75,suffix=222,repeats=11),
             token_total=21781,token_ok=21663,all_candidates=73014,ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P591 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P591" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P591 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P591" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P591 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P591", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P591 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P592 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P592" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P592 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P592 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
