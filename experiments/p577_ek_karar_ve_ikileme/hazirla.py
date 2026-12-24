"""Kayıtlı deneylerin bütünlüğü. Hedef adresleri karar aşamasına aktarılmaz."""
from pathlib import Path
from experiments.p576_yirmi_alternatif import hazirla as prev
from experiments.p576_yirmi_alternatif.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T034641029021Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "27aa7206d6340242419d4ff05eb6ba77cacfde7f69c7d7da907ccb8733d5243c"
PHRASES = HERE.parent / "p569_kaynak_ve_gorev/runs/20261223T234156162729Z/sik_sik_10.tsv"
PHRASE_HASH = "fbc2131892a1e62544c262490be8cf688a295466ae3412151f8c9f1f9b5baf55"
PROTECT = dict(correct=22049, blocks=27, history=489, prior28=28, prevented5=5,
               other248=248, gaps=98, old46=46, recovered42=42, same_ids=89)
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_11.tsv",
         "yedi_ek.tsv", "ikileme_4.tsv", "sik_sik_10.tsv", "obekler_5.tsv",
         "degisimler.tsv", "kayiplar.tsv", "koruma_22049.tsv.gz", "engel_27.tsv",
         "tarihsel_489.tsv", "alternatif_42.tsv", "sonuclar.json", "SONUC.md")


def parent():
    require(digest(REVIEW) == STAMP, "P576 inceleme makbuzu")
    ref = read(REVIEW)
    require(ref["phase"] == "P576" and ref["run"] == RUN.name and not ref["rerun"]
            and ref["receipt_sha256"] == digest(RUN / "receipt.json"), "P576 koşu kimliği")
    for name, sha in ref["outputs"].items():
        require(digest(ROOT / name) == sha, name)
    cfg = prev.verify(ref["preparation_sha256"])
    receipt = read(RUN / "receipt.json")
    require(receipt["source_run"] == prev.RUN.name and receipt["preparation"] == ref["preparation_sha256"]
            and receipt["outputs"] == {name: digest(RUN / name) for name in prev.FILES}, "P576 çıktıları")
    require(read(RUN / "iz_makbuzu.json") == dict(
        phase="P576", preparation=receipt["preparation"], hash=digest(RUN / "izler.jsonl.gz"),
        source=digest(prev.RUN / "izler.jsonl.gz"), sentences=2497, slots=28065, remaining=411),
        "P576 karar izleri")
    require(digest(PHRASES) == PHRASE_HASH, "P569 ikileme kayıtları")
    return cfg


def verify(tag):
    require(digest(HERE / "preparation.json") == tag, "P577 hazırlığı")
    cfg = read(HERE / "preparation.json")
    require(cfg["phase"] == "P577" and cfg["base"] == "yapisal" and cfg["arms"] == ["ek", "ikileme"]
            and cfg["source_run"] == RUN.name and cfg["review"] == STAMP
            and cfg["protections"] == PROTECT and cfg["p569"] == PHRASE_HASH, "P577 deney planı")
    for name, sha in cfg["package"].items():
        require(digest(HERE / name) == sha, name)
    require(cfg["a1_contract_id"] == parent()["a1_contract_id"], "P21 bağı")
    return cfg
