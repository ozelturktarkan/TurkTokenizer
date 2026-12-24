"""P590 geniş kolu ve aynı token dizisiyle tür karşılaştırması."""
from pathlib import Path
from experiments.p590_fiil_ve_token import hazirla as prev
from experiments.p590_fiil_ve_token.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T074319131153Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "62bd2e8475953e2b69828b463f698ca470fa5c38f7e6281ccad0282e8d2faa4a"
ARMS = ("dar","genis")
SYSTEMS = ("p590",*ARMS)
BASE = dict(correct=22226, wrong=183, bpe=4634, unknown=1297, split=110)
GROUPS = dict(PART_DIK=8,PART_FUT=2,WITH=2,absent=2)
PROTECT = dict(correct=22226, gains=2, prior19=19, prior41=41, recovered=1, blocks=27, history=489,
               absent=2, gaps=98, deferred=11, remaining=49, multiple=9, repeats=4)
TABLES = dict(correct="koruma_22226.tsv.gz", gains="p590_2.tsv", prior19="p589_19.tsv",
              prior41="p587_41.tsv", recovered="p588_duzeltme.tsv", blocks="engel_27.tsv",
              history="tarihsel_489.tsv", absent="ayri_kontrol_2.tsv", gaps="a1_eksik_98.tsv",
              deferred="fiil_11.tsv", remaining="diger_49.tsv", multiple="coklu_yol_9.tsv",
              repeats="ikileme_4.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_14.tsv","adaylar_85.tsv",
         "hedef_12.tsv","degisimler.tsv","kayiplar.tsv","hizasiz_2.tsv","olcumler.tsv",
         "yorum_inceleme.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=14,focus_sentences=14,focus_dev=7,focus_p225=7,
             present=12,absent=2,candidates=85,present_candidates=74,absent_candidates=11,
             token_total=21781,token_ok=21663,all_candidates=73014,ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P590 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P590" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P590 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P590" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P590 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P590", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P590 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P591 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P591" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P591 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P591 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
