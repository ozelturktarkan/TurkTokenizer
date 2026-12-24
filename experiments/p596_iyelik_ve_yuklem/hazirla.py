"""P594 geniş kararları, sekiz kayıp ve koruma kümeleri."""
from pathlib import Path
from experiments.p594_karsit_baglam import hazirla as prev
from experiments.p595_ad_ve_sahip_cogulu import hazirla as trial
from experiments.p594_karsit_baglam.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T090719887287Z"
LOSSES = trial.HERE / "runs/20261224T092254817978Z"
REVIEW = trial.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "41e754ed49ad614a466835aaab794fe63a7ab38cdce0049621d10668708f3b99"
ARMS = ("dar","genis")
SYSTEMS = ("p594",*ARMS)
BASE = dict(correct=22255,wrong=154,bpe=4634,unknown=1297,split=110)
GROUPS = dict(shared=6,hint=1,clause=1)
PROTECT = dict(correct=22255,token=21680,gains=2,pending=6,prior6=6,weak5=5,same=41,prior9=9,prior12=12,flagged7=7,prior2=2,prior19=19,prior41=41,
               recovered=1,blocks=27,history=489,suspect=41,gaps=98,multiple=9)
TABLES = dict(correct="koruma_22255.tsv.gz",token="dizi_21680.tsv.gz",gains="p594_2.tsv",pending="acik_6.tsv",prior6="p593_6.tsv",
              weak5="p593_zayif_5.tsv",same="ayni_yazim.tsv",prior9="p592_9.tsv",
              prior12="p591_12.tsv",flagged7="p591_yorum_7.tsv",prior2="p590_2.tsv",prior19="p589_19.tsv",
              prior41="p587_41.tsv",recovered="p588_duzeltme.tsv",blocks="engel_27.tsv",
              history="tarihsel_489.tsv",suspect="kaynak_suphesi_41.tsv",
              gaps="a1_eksik_98.tsv",multiple="coklu_yol_9.tsv")
FILES = ("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_8.tsv","adaylar_103.tsv",
         "karsit_16.tsv","karsit_adaylar_140.tsv","yeniden_secim_2.tsv","karsit_4.tsv",
         "karar_kaniti.tsv","degisimler.tsv","kayiplar.tsv","dizi_kayiplari.tsv",
         "hizasiz_2.tsv","olcumler.tsv","sonuclar.json","SONUC.md",*TABLES.values())
PACKAGE = ("__init__.py","hazirla.py","izler.py","kural.py","kontrol.py","karsit.py",
           "olcum.py","rapor.py","run.py","BASLAT.cmd","README.md")
SCOPE = dict(positions=28450,sentences=2497,slots=28065,accepted=23708,aligned=23706,
             unaligned=2,focus=8,focus_sentences=8,focus_dev=7,focus_p225=1,
             candidates=103,by_group=dict(shared=71,hint=16,clause=16),paths=103,sequences=71,
             contrasts=16,contrast_candidates=140,replay=2,rivals=4,
             token_total=21781,token_ok=21680,all_candidates=73014,ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P595 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P595" and r["run"]==LOSSES.name and r["source_run"]==RUN.name
            and r["reference_run"]==prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(LOSSES/"receipt.json"), "P595 koşu zinciri")
    for name,sha in r["outputs"].items():
        require(digest(ROOT/name)==sha,name)
    cfg = trial.verify(r["preparation_sha256"])
    rec = read(LOSSES/"receipt.json")
    require(RUN==trial.RUN and rec["phase"]=="P595" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==RUN.name and rec["outputs"]=={k:digest(LOSSES/k) for k in trial.FILES},
            "P595 kapalı çıktıları ve P594 tabanı")
    require(read(LOSSES/"iz_makbuzu.json")==dict(phase="P595", preparation=rec["preparation"],
            source=digest(RUN/"izler.jsonl.gz"),reference=digest(prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(LOSSES/"izler.jsonl.gz"),
            sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014),
            "P595 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P596 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P596" and cfg["base"]=="genis" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["loss_run"]==LOSSES.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and all(cfg[k]==v for k,v in FLAGS.items()),
            "P596 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P596 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
