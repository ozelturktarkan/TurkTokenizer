"""P579 ana kolunu ve P578'in tam aday izlerini doğrula."""
from pathlib import Path
from experiments.p579_baglam_ve_koruma import hazirla as prev
from experiments.p579_baglam_ve_koruma.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T045134600059Z"
POOL = prev.RUN
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "a9dbc2a91d5ef337a574eff10efe9884c742a53d30ec1105d7b6863e6acf5be4"
PROTECT = dict(correct=22070, blocks=27, history=489, prior49=49, last14=14,
               spared9=9, repeats=10, comparison=224, remaining7=7, gaps=98, same2=2)
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_10.tsv",
         "farkli_8.tsv", "ayni_kimlik_2.tsv", "karsilastirma_224.tsv", "zayif_liderler.tsv.gz",
         "degisimler.tsv", "kayiplar.tsv", "koruma_22070.tsv.gz", "engel_27.tsv",
         "tarihsel_489.tsv", "onceki_49.tsv", "son_14.tsv", "onlenen_9.tsv",
         "kalan_7.tsv", "aday_eksik_98.tsv", "sik_sik_10.tsv", "sonuclar.json", "SONUC.md")


def parent():
    require(digest(REVIEW) == STAMP, "P579 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"] == "P579" and r["run"] == RUN.name and not r["rerun"]
            and r["receipt_sha256"] == digest(RUN / "receipt.json"), "P579 koşusu")
    for name, sha in r["outputs"].items():
        require(digest(ROOT / name) == sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    receipt = read(RUN / "receipt.json")
    require(receipt["preparation"] == r["preparation_sha256"] and receipt["source_run"] == POOL.name
            and receipt["outputs"] == {name: digest(RUN / name) for name in prev.FILES}, "P579 çıktıları")
    require(read(RUN / "iz_makbuzu.json") == dict(phase="P579", preparation=receipt["preparation"],
            hash=digest(RUN / "izler.jsonl.gz"), source=digest(POOL / "izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, canonical=73014, proposals=23),
            "P579 karar izi")
    return cfg


def verify(tag):
    require(digest(HERE / "preparation.json") == tag, "P580 hazırlığı")
    cfg = read(HERE / "preparation.json")
    require(cfg["phase"] == "P580" and cfg["base"] == "baglam" and cfg["arms"] == ["dar","genis"]
            and cfg["source_run"] == RUN.name and cfg["pool_run"] == POOL.name
            and cfg["review"] == STAMP and cfg["protections"] == PROTECT, "P580 deney planı")
    for name, sha in cfg["package"].items():
        require(digest(HERE / name) == sha, name)
    prior = parent()
    require(cfg["a1_contract_id"] == prior["a1_contract_id"] and cfg["models"] == prior["models"],
            "P21 ve P571 kimlikleri")
    return cfg
