"""Kapanışın girdileri ve sabit deney kimlikleri."""
from pathlib import Path
from experiments.p599_hakkinda_iyelik_ilgec import hazirla as prev
from experiments.p599_hakkinda_iyelik_ilgec.hazirla import (
    ROOT, C, RUN, POOL, FLAGS, now, read, digest, save, atomic, rows, stream, require
)

HERE = Path(__file__).resolve().parent
CHECK = prev.HERE / "runs/20261224T153853784437Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "89ef143c2caa41f380d0f75fd6e1cd2888e965352ec60d25656917e676b8982e"
SOURCES = dict(P571=C, P578=POOL, P597=RUN, P599=CHECK)
PINS = dict(P571="2c79e9fb7d8e64149ea76d43df064335bb70aed23024e0f55b1a92783cb60eee",
            P578="aaa851940547a87f541899cdf46fb9ea80a467f3131a0cdeb94398ffeaf1d64d",
            P597="f695867b863da862523f1b154f164bc2f28376dd75120c17bf9ad47d35be0da3",
            P599="9a4debe373cdbbef6d99f36822d8170d16c93868f9258f8d200eecf44438898a")
BEFORE = dict(correct=22021, wrong=388, unknown=1297, bpe=4634, split=110)
AFTER = dict(correct=22259, wrong=150, unknown=1297, bpe=4634, split=110)
GROUPS = dict(gains=238, gaps=98, suspect=41, pending=6, multiple=5)
SCOPE = dict(sentences=2497, slots=28065, accepted=23708, candidates=73014, ambiguous=16392,
             positions=28450, aligned=23706, unaligned=2, token_total=21781, token_ok=21680)
PROTECT = dict(original=22021, blocks=27, history=489, prior4=4, correct=22259, token=21680)
PACKAGE = ("__init__.py","hazirla.py","izler.py","olcum.py","kontrol.py","rapor.py",
           "run.py","BASLAT.cmd","README.md")
TABLES = dict(all_positions="kararlar.tsv.gz", original_wrong="p571_yanlis_388.tsv",
              gains="kazanim_238.tsv", remaining="kalan_150.tsv", gaps="a1_eksik_98.tsv",
              present="aday_var_52.tsv", suspect="kaynak_suphesi_41.tsv", pending="acik_6.tsv",
              multiple="coklu_yol_5.tsv", blocks="engel_27.tsv", history="tarihsel_489.tsv",
              prior4="p597_4.tsv", changes="degisimler.tsv", outside="eski_yanlis_disinda.tsv",
              losses="kayiplar.tsv", token_losses="dizi_kayiplari.tsv", token_gains="dizi_kazanimlari.tsv",
              token_unscored="tekil_dizisi_olmayanlar.tsv", rejected="dogru_oneri_bpe.tsv")
FILES = (*TABLES.values(), "izler.jsonl.gz","iz_makbuzu.json","hizasiz_2.tsv",
         "olcumler.tsv","korumalar.tsv","adres_farklari.tsv","sonuclar.json","SONUC.md")


def verify(tag):
    require(digest(HERE/"preparation.json")==tag and digest(REVIEW)==STAMP,"P600 hazırlığı ve P599 incelemesi")
    cfg = read(HERE/"preparation.json")
    expected = dict(phase="P600", base="genis", source_run=RUN.name, comparison_run=C.name,
                    pool_run=POOL.name, check_run=CHECK.name, review=STAMP, receipts=PINS,
                    scope=SCOPE, groups=GROUPS, before=BEFORE, after=AFTER, protections=PROTECT,
                    package={k:digest(HERE/k) for k in PACKAGE}, **FLAGS)
    for k,v in expected.items():
        require(cfg.get(k)==v, "P600 hazırlığı · "+k)
    review = read(REVIEW)
    require(review["run"]==CHECK.name and review["source_run"]==RUN.name and not review["rerun"]
            and review["receipt_sha256"]==PINS["P599"], "P599 koşu bağı")
    for k,v in review["outputs"].items():
        require(digest(ROOT/k)==v, k)
    parent = prev.verify(review["preparation_sha256"])
    for k,source in SOURCES.items():
        require(digest(source/"receipt.json")==PINS[k],k+" koşu makbuzu")
        rec = read(source/"receipt.json")
        require(rec["phase"]==k and rec["preparation"]==digest(source.parent.parent/"preparation.json"),
                k+" paket bağı")
        for name,value in rec["outputs"].items():
            require(digest(source/name)==value,k+" · "+name)
    for field in ("a1_contract_id","models"):
        require(cfg[field]==parent[field]==read(C/"receipt.json")[field],field)
    require(read(CHECK/"iz_makbuzu.json")==dict(phase="P599",preparation=review["preparation_sha256"],
            source=digest(RUN/"izler.jsonl.gz"),loss=digest(prev.LOSS/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"),hash=digest(CHECK/"izler.jsonl.gz"),
            sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014),"P599 iz bağı")
    return cfg
