"""P592 geniş kararları, 14 konum ve koruma kümeleri."""
from pathlib import Path
from experiments.p592_dort_grup_kaynak import hazirla as prev
from experiments.p592_dort_grup_kaynak.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T082853058542Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "63851cbd753c165c94faa8d50432af9730a348a456780440bbb59cc540ed2571"
ARMS = ("dar","genis")
SYSTEMS = ("p592",*ARMS)
BASE = dict(correct=22247,wrong=162,bpe=4634,unknown=1297,split=110)
GROUPS = dict(G=3,B=8,I=3)
PROTECT = dict(correct=22247,token=21672,gains=9,prior12=12,flagged7=7,prior2=2,prior19=19,prior41=41,
               recovered=1,blocks=27,history=489,suspect=41,gaps=98,multiple=9)
TABLES = dict(correct="koruma_22247.tsv.gz",token="dizi_21672.tsv.gz",gains="p592_9.tsv",
              prior12="p591_12.tsv",flagged7="p591_yorum_7.tsv",prior2="p590_2.tsv",prior19="p589_19.tsv",
              prior41="p587_41.tsv",recovered="p588_duzeltme.tsv",blocks="engel_27.tsv",
              history="tarihsel_489.tsv",suspect="kaynak_suphesi_41.tsv",
              gaps="a1_eksik_98.tsv",multiple="coklu_yol_9.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_14.tsv","adaylar_129.tsv",
         "ucuncu_okuma_3.tsv","ortak_dizi.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=14,focus_sentences=14,focus_dev=9,focus_p225=5,
             candidates=129,by_group=dict(G=15,B=96,I=18),paths=132,sequences=91,
             token_total=21781,token_ok=21672,all_candidates=73014,ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P592 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P592" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P592 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P592" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P592 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P592", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P592 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P593 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P593" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P593 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P593 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
