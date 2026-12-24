"""P574 makbuzu, on iki inceleme konumu ve değişmeyen kaynaklar."""
from pathlib import Path
from experiments.p574_yanlis_kabul import hazirla as prev
from experiments.p574_yanlis_kabul.hazirla import ROOT,C,FLAGS,now,rows,stream,save,atomic,read,digest,require

HERE=Path(__file__).resolve().parent
RUN=prev.HERE/"runs/20261224T032430654959Z"
REVIEW=prev.HERE/"kosu_inceleme_makbuzu.json"
STAMP="95f0e6116e084b9dd223f74dfcde4b3e337bc38ccf2e6a3b372b7ea848918c0a"
FILES=("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_12.tsv","yedi_kazanim.tsv",
       "bes_kayip.tsv","degisimler.tsv","koruma_22036.tsv.gz","engel_27.tsv","tarihsel_489.tsv",
       "alternatif_42.tsv","sonuclar.json","SONUC.md")

def parent():
    require(digest(REVIEW)==STAMP,"P574 inceleme makbuzu")
    r=read(REVIEW)
    require(r["run"]==RUN.name and r["phase"]=="P574" and not r["rerun"]
            and digest(RUN/"receipt.json")==r["receipt_sha256"],"P574 koşusu")
    for name,hash_ in r["outputs"].items():
        require(digest(ROOT/name)==hash_,name)
    cfg=prev.verify(r["preparation_sha256"])
    old=read(RUN/"receipt.json")
    require(old["source_run"]==C.name and old["preparation"]==r["preparation_sha256"]
            and old["outputs"]=={k:digest(RUN/k) for k in prev.FILES},"P574 çıktıları")
    counts=read(RUN/"sonuclar.json")["arms"]
    require(counts["iyelik"]["preservation"] and counts["iyelik"]["totals"]["correct"]==22036 and
            counts["iyelik"]["totals"]["wrong"]==373 and counts["ortak"]["losses"]==5,"P574 tabanı")
    require(read(RUN/"iz_makbuzu.json")==dict(hash=digest(RUN/"izler.jsonl.gz"),
            preparation=old["preparation"],sentences=2497,slots=28065),"P574 izleri")
    return cfg

def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P575 hazırlığı")
    cfg=read(HERE/"preparation.json")
    require(cfg["phase"]=="P575" and cfg["source_run"]==RUN.name and
            cfg["review"]==STAMP and cfg["base"]=="iyelik","P575 kimliği")
    for k,h in cfg["package"].items():
        require(digest(HERE/k)==h,k)
    require(parent()["a1_contract_id"]==cfg["a1_contract_id"],"P21 bağı")
    return cfg
