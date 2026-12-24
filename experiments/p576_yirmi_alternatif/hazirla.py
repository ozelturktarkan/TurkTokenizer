"""Kayıtlı girdiler, P575 inceleme makbuzu ve paket bütünlüğü."""
from pathlib import Path
from experiments.p575_iyelik_ve_ek_kararlar import hazirla as prev
from experiments.p575_iyelik_ve_ek_kararlar.hazirla import ROOT,C,FLAGS,now,rows,stream,save,atomic,read,digest,require

HERE=Path(__file__).resolve().parent
RUN=prev.HERE/"runs/20261224T033436020763Z"
REVIEW=prev.HERE/"kosu_inceleme_makbuzu.json"
STAMP="c3e0c2e04c59664009c6cb4cdd1d51438de8cb7363c105ab0852783cee3c0396"
FILES=("izler.jsonl.gz","iz_makbuzu.json","kararlar.tsv.gz","inceleme_20.tsv","ayni_kimlik.tsv",
       "degisimler.tsv","kayiplar.tsv","koruma_22043.tsv.gz","engel_27.tsv","tarihsel_489.tsv",
       "alternatif_42.tsv","sonuclar.json","SONUC.md")

def parent():
    require(digest(REVIEW)==STAMP,"P575 inceleme makbuzu")
    r=read(REVIEW)
    require(r["run"]==RUN.name and r["phase"]=="P575" and not r["rerun"]
            and digest(RUN/"receipt.json")==r["receipt_sha256"],"P575 koşusu")
    for name,hash_ in r["outputs"].items():
        require(digest(ROOT/name)==hash_,name)
    cfg=prev.verify(r["preparation_sha256"])
    old=read(RUN/"receipt.json")
    require(old["source_run"]==prev.RUN.name and old["preparation"]==r["preparation_sha256"]
            and old["outputs"]=={k:digest(RUN/k) for k in prev.FILES},"P575 çıktıları")
    counts=read(RUN/"sonuclar.json")["arms"]["baglam"]
    require(counts["preservation"] and counts["totals"]["correct"]==22043 and
            counts["totals"]["wrong"]==366 and counts["solved"]==22,"P575 ek bağlam")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P575",hash=digest(RUN/"izler.jsonl.gz"),
            preparation=old["preparation"],source=digest(prev.RUN/"izler.jsonl.gz"),
            sentences=2497,slots=28065,extra=12),"P575 izleri")
    return cfg

def verify(tag):
    require(digest(HERE/"preparation.json")==tag,"P576 hazırlığı")
    cfg=read(HERE/"preparation.json")
    require(cfg["phase"]=="P576" and cfg["source_run"]==RUN.name and
            cfg["review"]==STAMP and cfg["base"]=="baglam","P576 kimliği")
    for k,h in cfg["package"].items():
        require(digest(HERE/k)==h,k)
    require(parent()["a1_contract_id"]==cfg["a1_contract_id"],"P21 bağı")
    return cfg
