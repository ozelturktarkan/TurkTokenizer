"""P583 bağlam tabanı, kayıtlı puanlar ve hazırlık makbuzları."""
from pathlib import Path
from experiments.p583_yer_zamiri_ve_koruma import hazirla as prev
from experiments.p583_yer_zamiri_ve_koruma.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T055619062847Z"
TIES = prev.RUN
POOL = prev.prev.POOL
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "6b7f7fb70326d5725e4b3b460c1780ce2b49eaf9b3813a3ecd0a67a357546839"
GROUPS = {"kök":23,"kök türü":16,"ek zinciri":12,"son tür":1}
PROTECT = dict(correct=22112,blocks=27,history=489,prior91=91,last12=12,spared15=15,
               comparison=92,locked=2,shared=1,behind=46,same2=2,prior=7,gaps=98,repeats=10)
TABLES = dict(correct="koruma_22112.tsv.gz",blocks="engel_27.tsv",history="tarihsel_489.tsv",
              prior91="onceki_91.tsv",last12="son_12.tsv",spared15="onlenen_15.tsv",
              comparison="kontrol_92.tsv",locked="simdi_2.tsv",shared="ortak_1.tsv",
              behind="geride_46.tsv",same2="eski_ortak_2.tsv",prior="kalan_7.tsv",
              gaps="aday_eksik_98.tsv",repeats="sik_sik_10.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_52.tsv","adaylar_104.tsv",
         "tek_farkli_49.tsv","ikili_6299.tsv.gz","gruplar.tsv","degisimler.tsv","kayiplar.tsv",
         "sonuclar.json","SONUC.md",*TABLES.values())


def parent():
    require(digest(REVIEW)==STAMP,"P583 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P583" and r["run"]==RUN.name and r["source_run"]==TIES.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"),"P583 koşusu")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P583" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==TIES.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P583 sonuçları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P583",preparation=rec["preparation"],
            source=digest(TIES/"izler.jsonl.gz"),base=digest(prev.BASE/"izler.jsonl.gz"),
            hash=digest(RUN/"izler.jsonl.gz"),sentences=2497,slots=28065,ties=13374,
            shared=22,proposals=27,proposal_sentences=21),"P583 izleri")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P584 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P584" and cfg["base"]=="baglam" and cfg["arms"]==["dar","genis"]
            and cfg["source_run"]==RUN.name and cfg["tie_run"]==TIES.name and cfg["pool_run"]==POOL.name
            and cfg["groups"]==GROUPS and cfg["review"]==STAMP and cfg["protections"]==PROTECT,
            "P584 deney planı")
    for name,sha in cfg["package"].items():
        require(digest(HERE/name)==sha,name)
    old = parent()
    require(cfg["a1_contract_id"]==old["a1_contract_id"] and cfg["models"]==old["models"],
            "P21 ve P571 kimlikleri")
    return cfg
