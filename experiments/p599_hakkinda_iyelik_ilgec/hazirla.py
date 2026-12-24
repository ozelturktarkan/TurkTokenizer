"""P597 geniş başlangıcı. P598 yalnız kayıp ve kişi kararlarının karşılaştırmasıdır."""
from pathlib import Path
from experiments.p598_kaynak_ve_baglam import hazirla as trial
from experiments.p598_kaynak_ve_baglam.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, ARMS, BASE, RUN, prev, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
LOSS = trial.HERE / "runs/20261224T105327384379Z"
REVIEW = trial.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "e3e58ea2a7644a1d9f5fa2e06abd9bcb0f78c384ec8cb9d27185bb1ab966fa5c"
SYSTEMS = ("p597", *ARMS)
GROUPS = dict(loss=1, other=5, unknown=8)
PROTECT = dict(trial.PROTECT,previous52=52)
TABLES = dict(trial.TABLES,previous52="p598_52.tsv")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=14,focus_sentences=14,focus_dev=6,focus_p225=8,
             candidates=44,paths=44,ref_paths=6,sequences=44,contrasts=10,
             by_group=dict(loss=3,other=15,unknown=26),
             focus_token_total=6,token_total=21781,token_ok=21680,
             all_candidates=73014,ambiguous=16392)
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_14.tsv",
         "adaylar_44.tsv","yollar_44.tsv","kisi_islev_14.tsv","kayip_1.tsv",
         "etiketli_6.tsv","etiketsiz_8.tsv","karsit_10.tsv","kisi_onerileri.tsv",
         "degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv","hizasiz_2.tsv",
         "olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")


def parent():
    require(digest(REVIEW)==STAMP, "P598 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P598" and r["run"]==LOSS.name and r["source_run"]==RUN.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(LOSS/"receipt.json"),"P598 koşu zinciri")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = trial.verify(r["preparation_sha256"])
    rec = read(LOSS/"receipt.json")
    require(rec["phase"]=="P598" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==RUN.name and rec["outputs"]=={k:digest(LOSS/k) for k in trial.FILES},
            "P598 kayıtları")
    require(read(LOSS/"iz_makbuzu.json")==dict(phase="P598", preparation=rec["preparation"],
            source=digest(RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
            hash=digest(LOSS/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
            ambiguous=16392,candidates=73014),"P598 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P599 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P599" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["loss_run"]==LOSS.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()), "P599 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P599 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
