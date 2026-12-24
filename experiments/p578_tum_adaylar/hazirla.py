"""P577 ana kolu ve sabit P21 kaynakları."""
from pathlib import Path
from experiments.p577_ek_karar_ve_ikileme import hazirla as prev
from experiments.p577_ek_karar_ve_ikileme.hazirla import (
    ROOT, C, FLAGS, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T040956009675Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "b8581a4390e735c63fc24004d93d81f3f5fbd02b88e83af021ebb66e47613144"
FREQ = ROOT / "results_architecture_p21/full-frequencies.json"
MOTOR = ROOT / "experiments/p571_ortak_motor/motor.json"
GROUPS = {"kök": 70, "kök türü": 98, "son tür": 21, "ek zinciri": 59}
PROTECT = dict(correct=22056, blocks=27, history=489, prior35=35, last7=7,
               repeats=10, remaining7=7, gaps=98, old46=46, recovered42=42)
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_248.tsv",
         "adaylar_248.tsv.gz", "gruplar.tsv", "degisimler.tsv", "kayiplar.tsv",
         "koruma_22056.tsv.gz", "engel_27.tsv", "tarihsel_489.tsv", "onceki_35.tsv",
         "kalan_7.tsv", "aday_eksik_98.tsv", "sik_sik_10.tsv", "sonuclar.json", "SONUC.md")


def parent():
    require(digest(REVIEW) == STAMP, "P577 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"] == "P577" and r["run"] == RUN.name and not r["rerun"]
            and r["receipt_sha256"] == digest(RUN / "receipt.json"), "P577 koşusu")
    for name, value in r["outputs"].items():
        require(digest(ROOT / name) == value, name)
    cfg = prev.verify(r["preparation_sha256"])
    receipt = read(RUN / "receipt.json")
    require(receipt["preparation"] == r["preparation_sha256"] and receipt["source_run"] == prev.RUN.name
            and receipt["outputs"] == {f: digest(RUN / f) for f in prev.FILES}, "P577 çıktıları")
    require(read(RUN / "iz_makbuzu.json") == dict(phase="P577", preparation=receipt["preparation"],
            hash=digest(RUN / "izler.jsonl.gz"), source=digest(prev.RUN / "izler.jsonl.gz"),
            sentences=2497, slots=28065, prior_pairs=411, pending_pairs=405), "P577 kapalı izler")
    require(digest(FREQ) == "b236bd9a176b1958583d410e2d92664f59d78b25b47c6ed49b6f74d516bdcf0e"
            and digest(MOTOR) == "f7caaf5ecaa45e4edff2e1f54da763abe119bff441da0d11adc4d680b86d2eb4",
            "P21 sıklık ve P571 model kimlikleri")
    return cfg


def verify(tag):
    require(digest(HERE / "preparation.json") == tag, "P578 hazırlığı")
    cfg = read(HERE / "preparation.json")
    require(cfg["phase"] == "P578" and cfg["base"] == "ek" and cfg["arms"] == ["dar", "genis"]
            and cfg["source_run"] == RUN.name and cfg["review"] == STAMP
            and cfg["protections"] == PROTECT and cfg["groups"] == GROUPS, "P578 planı")
    for name, value in cfg["package"].items():
        require(digest(HERE / name) == value, name)
    require(parent()["a1_contract_id"] == cfg["a1_contract_id"] and read(MOTOR)["models"] == cfg["models"],
            "P21 ve P571 bağı")
    return cfg
