"""P594 geniş kararları, altı konum ve koruma kümeleri."""
from pathlib import Path
from experiments.p594_karsit_baglam import hazirla as prev
from experiments.p594_karsit_baglam.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T090719887287Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "75e899ddf90d086879c4254f072ee3228b15b7fa109d3b1b1b87782626ec9462"
ARMS = ("dar","genis")
SYSTEMS = ("p594",*ARMS)
BASE = dict(correct=22255,wrong=154,bpe=4634,unknown=1297,split=110)
GROUPS = dict(B=3,I=3)
PROTECT = dict(correct=22255,token=21680,gains=2,prior6=6,weak5=5,same=41,prior9=9,prior12=12,flagged7=7,prior2=2,prior19=19,prior41=41,
               recovered=1,blocks=27,history=489,suspect=41,gaps=98,multiple=9)
TABLES = dict(correct="koruma_22255.tsv.gz",token="dizi_21680.tsv.gz",gains="p594_2.tsv",prior6="p593_6.tsv",
              weak5="p593_zayif_5.tsv",same="ayni_yazim.tsv",prior9="p592_9.tsv",
              prior12="p591_12.tsv",flagged7="p591_yorum_7.tsv",prior2="p590_2.tsv",prior19="p589_19.tsv",
              prior41="p587_41.tsv",recovered="p588_duzeltme.tsv",blocks="engel_27.tsv",
              history="tarihsel_489.tsv",suspect="kaynak_suphesi_41.tsv",
              gaps="a1_eksik_98.tsv",multiple="coklu_yol_9.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_6.tsv","adaylar_53.tsv",
         "karsit_16.tsv","karsit_adaylar_140.tsv","yeniden_secim_2.tsv","sayi_ve_iyelik.tsv",
         "ucuncu_okuma_3.tsv","ortak_dizi.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py","karsit.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=6,focus_sentences=6,focus_dev=5,focus_p225=1,
             candidates=53,by_group=dict(B=35,I=18),paths=53,sequences=36,
             contrasts=16,contrast_candidates=140,replay=2,
             token_total=21781,token_ok=21680,all_candidates=73014,ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P594 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P594" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P594 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P594" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P594 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P594", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P594 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P595 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P595" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P595 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P595 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
