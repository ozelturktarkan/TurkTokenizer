"""P596 geniş kolunu, model sözleşmelerini ve P578 yol havuzunu sabitle."""
from pathlib import Path
from experiments.p596_iyelik_ve_yuklem import hazirla as prev
from experiments.p596_iyelik_ve_yuklem.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, BASE, ARMS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T094433630406Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "e383ebb0b567333add7c3415fc753611f1e27714bb43657413227847e7a2ab82"
SYSTEMS = ("p596", *ARMS)
GROUPS = {"o":5, "Bütün":2, "Açık":1, "Kırmızı":1}
PROTECT = {k:n for k,n in prev.PROTECT.items() if k!="multiple"}
PROTECT.update(avoided=8, same_form_correct=62)
TABLES = {k:v for k,v in prev.TABLES.items() if k!="multiple"}
TABLES.update(avoided="p596_8.tsv",same_form_correct="ayni_yazim_dogru_62.tsv")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=9,focus_sentences=9,focus_dev=9,focus_p225=0,
             candidates=39,paths=49,ref_paths=19,sequences=48,other_same_form=73,
             by_group={"o":[20,25,10],"Bütün":[8,10,4],"Açık":[6,8,3],"Kırmızı":[5,6,2]},
             token_total=21781,token_ok=21680,all_candidates=73014,ambiguous=16392)
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_9.tsv",
         "adaylar_39.tsv","yollar_49.tsv","referans_yollari_19.tsv","ayni_yazim_73.tsv",
         "karar_kaniti.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")


def parent():
    require(digest(REVIEW)==STAMP, "P596 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P596" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P596 koşu zinciri")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P596" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["loss_run"]==prev.LOSSES.name
            and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES}, "P596 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P596", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"),reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014),
            "P596 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P597 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P597" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()), "P597 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P597 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
