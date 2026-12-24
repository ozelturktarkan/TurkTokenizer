"""P588 özel ad kolu, sabit aday havuzu ve ölçüm listeleri."""
from pathlib import Path
from experiments.p588_ile_ve_ozel_ad import hazirla as prev
from experiments.p588_ile_ve_ozel_ad.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T071053730256Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "8e6074a5fa397cf43b2e47bbc6d4613a448dc94388c59796676cb7a6ed43c298"
ARMS = ("dar", "genis")
BASE = dict(correct=22205, wrong=204, bpe=4634, unknown=1297, split=110)
GROUPS = dict(noun=31, verb=13, noun_rival=26, other=11)
CANDIDATES = dict(noun=293, verb=132, noun_rival=111, other=38)
PROTECT = dict(correct=22205, gains=41, recovered=1, blocks=27, history=489,
               gaps=98, shared=12, multiple=9, repeats=4)
TABLES = dict(correct="koruma_22205.tsv.gz", gains="p587_41.tsv", recovered="p588_duzeltme.tsv",
              blocks="engel_27.tsv", history="tarihsel_489.tsv", gaps="a1_eksik_98.tsv",
              shared="ortak_dizi_12.tsv", multiple="coklu_yol_9.tsv", repeats="ikileme_4.tsv")
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_81.tsv",
         "adaylar_574.tsv", "kaynak_inceleme_13.tsv", "yasa_ile.tsv", "degisimler.tsv",
         "kayiplar.tsv", "hizasiz_2.tsv", "gruplar.tsv", "sonuclar.json", "SONUC.md", *TABLES.values())
PACKAGE = ("__init__.py", "hazirla.py", "izler.py", "kural.py", "kontrol.py",
           "olcum.py", "rapor.py", "run.py", "BASLAT.cmd", "README.md")
SCOPE = dict(positions=28450, sentences=2497, slots=28065, accepted=23708, aligned=23706,
             unaligned=2, focus=81, focus_sentences=79, focus_dev=49, focus_p225=32,
             source_review=13, candidates=574, all_candidates=73014, ambiguous=16392)


def parent():
    require(digest(REVIEW)==STAMP, "P588 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P588" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P588 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P588" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P588 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P588", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, focus_accepted=106, candidates=424),
            "P588 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P589 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P589" and cfg["base"]=="ad" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["groups"]==GROUPS
            and cfg["group_candidates"]==CANDIDATES and all(cfg[k]==v for k,v in FLAGS.items()),
            "P589 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P589 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
