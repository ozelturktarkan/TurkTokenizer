"""P601 çalışma sınırları. Değerlendirme dosyaları yalnız iz makbuzundan sonra okunur."""
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import read, digest, require, save, atomic, stream
from experiments.p600_genel_kapanis import hazirla as prev
from experiments.p600_genel_kapanis.hazirla import ROOT, C, now, rows

HERE = Path(__file__).resolve().parent
RUN = prev.HERE/"runs/20261224T155829976642Z"
REVIEW = prev.HERE/"kosu_inceleme_makbuzu.json"
STAMP = "47df4922d2eeb8f51078cfd3b7406846134794143d6138e3b76bc6f9deb80e75"
REFERENCE = "04420bdef32beef3ee569d4e12fc4a9025b64252e653c93ade9da91d7ec813e6"
FLAGS = dict(prev.FLAGS,live_engine=True,development_only=True)
PACKAGE = ("__init__.py","hazirla.py","motor.py","motor.json","zincir.py","izler.py","olcum.py",
           "kontrol.py","rapor.py","run.py","BASLAT.cmd","README.md")
GOALS = dict(gains=238,correct=22259,token=21680,original=22021,original_token=21458,token_gains=222,
             same_ids=12,prior4=4,blocks=27,history=489,remaining=150,gaps=98,suspect=41,pending=6,multiple=5)
TABLES = dict(all_positions="kararlar.tsv.gz",gains="kazanim_238.tsv",remaining="kalan_150.tsv",
              lost="eski_dogru_kayiplari.tsv",lost_token="dizi_kayiplari.tsv",mismatch="farklar.tsv",
              same_ids="sabit_dizi_12.tsv",prior4="coklu_yol_4.tsv",blocks="engel_27.tsv",
              history="tarihsel_489.tsv",changes="canli_degisimler.tsv",new_wrong="yeni_yanlislar.tsv",
              rejected="dogru_oneri_bpe.tsv",missed_gains="eksik_kazanimlar.tsv")
FILES = (*TABLES.values(),"iz_makbuzu.json","kontroller.json","cumleler.tsv","hizasiz_2.tsv","olcumler.tsv",
         "korumalar.tsv","adres_farklari.tsv","sonuclar.json","SONUC.md")


def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P601 hazırlık kimliği")
    cfg = read(HERE/"preparation.json")
    motor = read(HERE/"motor.json")
    for k,v in dict(phase="P601",source_run=RUN.name,base="P597/genis",review=STAMP,
                    receipt=REFERENCE,goals=GOALS,scope=prev.SCOPE,
                    package={k:digest(HERE/k) for k in PACKAGE},**FLAGS).items():
        require(cfg.get(k)==v,"P601 planı · "+k)
    require(cfg["models"]==motor["models"]==read(C.parent.parent/"motor.json")["models"]
            and cfg["a1_contract_id"]==motor["a1_contract_id"]==motor["models"]["P185"]["a1"]
            and cfg["selector"]==motor["selector"] and cfg["gate"]==motor["gate"],"P601 model bağı")
    for name,value in motor["files"].items():
        require(digest(ROOT/name)==value,name)
    return cfg


def reference(cfg):
    require(digest(REVIEW)==STAMP and digest(RUN/"receipt.json")==REFERENCE,"P600 makbuz kimlikleri")
    record = read(REVIEW)
    require(record["phase"]=="P600" and record["run"]==RUN.name and record["source_run"]==prev.RUN.name
            and record["receipt_sha256"]==REFERENCE and not record["rerun"],"P600 incelemesi")
    for name,value in record["outputs"].items():
        require(digest(ROOT/name)==value,name)
    receipt = read(RUN/"receipt.json")
    parent = prev.verify(record["preparation_sha256"])
    require(receipt["passed"] and receipt["base"]=="genis"
            and receipt["preparation"]==record["preparation_sha256"]
            and receipt["outputs"]=={k:digest(RUN/k) for k in prev.FILES},"P600 çıktıları")
    result = read(RUN/"sonuclar.json")
    require(result["passed"] and not result["errors"] and
            all(result[k]==cfg[k]==parent[k] for k in ("models","a1_contract_id")) and
            read(RUN/"iz_makbuzu.json")["hash"]==digest(RUN/"izler.jsonl.gz"),"P600 izleri")
    return result
