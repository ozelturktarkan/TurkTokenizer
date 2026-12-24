"""P597 geniş kolunu, model sözleşmelerini ve P578 yol havuzunu sabitle."""
from pathlib import Path
from experiments.p597_coklu_fiziksel_yol import hazirla as prev
from experiments.p597_coklu_fiziksel_yol.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, ARMS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T100942000651Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "42d788cf2832a57a288bd4571a30af0da3e8f9011773abc947bea555c0f51b23"
SYSTEMS = ("p597", *ARMS)
BASE = dict(prev.BASE,correct=22259,wrong=150)
GROUPS = dict(suspect=41,pending=6,multiple=5)
LABELS = dict(suspect="Kaynak şüphesi",pending="Önceki altı açık konum",multiple="Çoklu yol")
PROTECT = {k:n for k,n in prev.PROTECT.items() if k not in GROUPS}
PROTECT.update(correct=22259,prior4=4,peers=708)
TABLES = {k:v for k,v in prev.TABLES.items() if k not in GROUPS}
TABLES.update(correct="koruma_22259.tsv.gz",prior4="p597_4.tsv",peers="ayni_yazim_dogru_708.tsv")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=52,focus_sentences=50,focus_dev=41,focus_p225=11,
             candidates=283,paths=293,ref_paths=57,sequences=231,other_same_form=752,
             by_group=dict(suspect=[209,214,41],pending=[53,53,6],multiple=[21,26,10]),
             focus_token_total=47,focus_set_total=5,token_total=21781,token_ok=21680,
             all_candidates=73014,ambiguous=16392)
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_52.tsv",
         "adaylar_283.tsv","yollar_293.tsv","referans_yollari_57.tsv","ayni_yazim_752.tsv",
         "baglam_52.tsv","kaynak_suphesi_41.tsv","acik_6.tsv","coklu_yol_5.tsv",
         "karar_kaniti.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")


def parent():
    require(digest(REVIEW)==STAMP, "P597 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P597" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P597 koşu zinciri")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P597" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name
            and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES}, "P597 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P597", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014),
            "P597 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P598 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P598" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()), "P598 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P598 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
