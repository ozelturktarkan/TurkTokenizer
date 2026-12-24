from datetime import datetime,timezone
from pathlib import Path
import csv,gzip
from experiments.p543_kontrollu_a3.dosya import read,save,atomic,digest,require,stream

HERE=Path(__file__).resolve().parent
EXP=HERE.parent
ROOT=EXP.parent
A=EXP/"p567_dort_grup_kabul/runs/20261223T224504190559Z"
B=EXP/"p570_iyelik_ve_belirtme/runs/20261224T000601079683Z"
C=EXP/"p571_ortak_motor/runs/20261224T015500786974Z"
D=EXP/"p573_github_yayini"
FLAGS=dict(training_applied=False,calibration_applied=False,production_changed=False,
           labels_changed=False,sealed_test_used=False,independent_result=False,shadow_only=True)
FILES=("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_388.tsv","degisimler.tsv",
       "alternatif_42.tsv","aday_eksik_98.tsv","sonuclar.json","SONUC.md")
def now():
    return datetime.now(timezone.utc).isoformat()

def rows(f):
    with (gzip.open if f.suffix==".gz" else open)(f,"rt",encoding="utf-8-sig",newline="") as source:
        return list(csv.DictReader(source,delimiter="\t"))

def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P574 hazırlığı")
    cfg=read(HERE/"preparation.json")
    require(cfg["phase"]=="P574" and cfg["source_run"]==C.name,"P571 koşusu")
    for rel,h in cfg["sources"].items():
        f=(ROOT/rel).resolve()
        require(f.is_relative_to(ROOT) and digest(f)==h,rel)
    for folder in (A,B):
        require(digest(folder/"izler.jsonl.gz")==read(folder/"iz_makbuzu.json")["hash"],folder.name)
    require(read(C/"sonuclar.json")["evaluation"]["exact"] and
            read(D/"receipt.json")["release"]["tag"]=="v0.2.0-rc.1","P571 ve P573")
    return cfg
