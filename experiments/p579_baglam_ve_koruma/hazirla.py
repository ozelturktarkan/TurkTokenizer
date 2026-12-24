"""P578 karar izlerini, P577 tabanını ve model kimliklerini sabitle."""
from pathlib import Path
from experiments.p578_tum_adaylar import hazirla as prev
from experiments.p578_tum_adaylar.hazirla import (
    ROOT, C, FLAGS, PROTECT, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T042554030031Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "8454fc2e234f2f80607f40358a65bc699fd05697469dfc7d95370c7295774c4f"
GROUPS = {"only_gains": 11, "mixed": 8, "only_losses": 4}
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_23.tsv",
         "kazanim_14.tsv", "kayip_9.tsv", "secenek_sorulari.tsv", "gruplar.tsv",
         "degisimler.tsv", "kayiplar.tsv", "koruma_22056.tsv.gz", "engel_27.tsv",
         "tarihsel_489.tsv", "onceki_35.tsv", "aday_eksik_98.tsv", "sik_sik_10.tsv",
         "kalan_7.tsv", "sonuclar.json", "SONUC.md")


def parent():
    require(digest(REVIEW) == STAMP, "P578 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"] == "P578" and r["run"] == RUN.name and not r["rerun"]
            and r["receipt_sha256"] == digest(RUN / "receipt.json"), "P578 koşusu")
    for name, sha in r["outputs"].items():
        require(digest(ROOT / name) == sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    receipt = read(RUN / "receipt.json")
    require(receipt["preparation"] == r["preparation_sha256"] and receipt["source_run"] == prev.RUN.name
            and receipt["outputs"] == {name: digest(RUN / name) for name in prev.FILES}, "P578 çıktıları")
    require(read(RUN / "iz_makbuzu.json") == dict(phase="P578", preparation=receipt["preparation"],
            hash=digest(RUN / "izler.jsonl.gz"), source=digest(prev.RUN / "izler.jsonl.gz"),
            sentences=2497, slots=28065), "P578 iz makbuzu")
    return cfg


def verify(tag):
    require(digest(HERE / "preparation.json") == tag, "P579 hazırlığı")
    cfg = read(HERE / "preparation.json")
    require(cfg["phase"] == "P579" and cfg["base"] == "ek" and cfg["arms"] == ["baglam","soru"]
            and cfg["source_run"] == RUN.name and cfg["base_run"] == prev.RUN.name
            and cfg["review"] == STAMP and cfg["protections"] == PROTECT
            and cfg["groups"] == GROUPS, "P579 deney planı")
    for name, sha in cfg["package"].items():
        require(digest(HERE / name) == sha, name)
    prior = parent()
    require(cfg["a1_contract_id"] == prior["a1_contract_id"] and cfg["models"] == prior["models"],
            "P21 ve P571 bağı")
    return cfg
