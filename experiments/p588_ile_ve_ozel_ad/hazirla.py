"""P587 ek ipucu kolunun kapalı izleri, önceki makbuzlar ve koruma sayıları."""
from pathlib import Path
from experiments.p587_dort_grup import hazirla as prev
from experiments.p587_dort_grup.hazirla import (
    ROOT, C, FLAGS, POOL, TIES, now, rows, stream, save, atomic, read, digest, require
)

HERE = Path(__file__).resolve().parent
RUN = prev.HERE / "runs/20261224T065244912890Z"
REVIEW = prev.HERE / "kosu_inceleme_makbuzu.json"
STAMP = "bbf6439f186f30f61eb07dfc09306fcb2d48f06ac5a88bb4cb66a05c5f8d2daa"
ARMS = ("ad", "denge")
BASE = dict(correct=22204, wrong=205, bpe=4634, unknown=1297, split=110)
FOCUS = dict(correct=104, wrong=2, bpe=3)
PROTECT = dict(correct=22204, gains=41, blocks=27, history=489, ile_gains=2,
               ile_correct=104, ile_bpe=3, ne_alaka=1, gaps=98)
TABLES = dict(correct="koruma_22204.tsv.gz", gains="p587_41.tsv", blocks="engel_27.tsv",
              history="tarihsel_489.tsv", ile_gains="ile_kazanim_2.tsv", ile_correct="ile_dogru_104.tsv",
              ile_bpe="ile_bpe_3.tsv", ne_alaka="ne_alaka.tsv", gaps="a1_eksik_98.tsv")
FILES = ("izler.jsonl.gz", "iz_makbuzu.json", "kararlar.tsv.gz", "inceleme_109.tsv",
         "adaylar_424.tsv", "eski_kayip.tsv", "diger_uyusmazlik.tsv", "aralik_2.tsv",
         "degisimler.tsv", "kayiplar.tsv", "hizasiz_2.tsv", "gruplar.tsv",
         "sonuclar.json", "SONUC.md", *TABLES.values())
PACKAGE = ("__init__.py", "hazirla.py", "izler.py", "kural.py", "kontrol.py",
           "olcum.py", "rapor.py", "run.py", "BASLAT.cmd", "README.md")
SCOPE = dict(positions=28450, sentences=2497, slots=28065, accepted=23708, aligned=23706,
             unaligned=2, focus=109, focus_sentences=104, focus_dev=80, focus_p225=29,
             focus_accepted=106, focus_bpe=3, candidates=424)


def parent():
    require(digest(REVIEW)==STAMP, "P587 inceleme makbuzu")
    r = read(REVIEW)
    require(r["phase"]=="P587" and r["run"]==RUN.name and r["source_run"]==prev.RUN.name
            and r["reference_run"]==prev.prev.RUN.name and r["pool_run"]==POOL.name and not r["rerun"]
            and r["receipt_sha256"]==digest(RUN/"receipt.json"), "P587 koşu zinciri")
    for name, sha in r["outputs"].items():
        require(digest(ROOT/name)==sha, name)
    cfg = prev.verify(r["preparation_sha256"])
    rec = read(RUN/"receipt.json")
    require(rec["phase"]=="P587" and rec["preparation"]==r["preparation_sha256"]
            and rec["source_run"]==prev.RUN.name and rec["outputs"]=={k:digest(RUN/k) for k in prev.FILES},
            "P587 kapalı çıktıları")
    require(read(RUN/"iz_makbuzu.json")==dict(phase="P587", preparation=rec["preparation"],
            source=digest(prev.RUN/"izler.jsonl.gz"), reference=digest(prev.prev.RUN/"izler.jsonl.gz"),
            pool=digest(POOL/"izler.jsonl.gz"), hash=digest(RUN/"izler.jsonl.gz"),
            sentences=2497, slots=28065, accepted=23708, ambiguous=16392, candidates=73014),
            "P587 izleri ve P578 adayları")
    return cfg


def verify(tag):
    require(digest(HERE/"preparation.json")==tag, "P588 hazırlığı")
    cfg = read(HERE/"preparation.json")
    require(cfg["phase"]=="P588" and cfg["base"]=="ipucu" and cfg["arms"]==list(ARMS)
            and cfg["source_run"]==RUN.name and cfg["reference_run"]==prev.RUN.name
            and cfg["pool_run"]==POOL.name and cfg["review"]==STAMP and cfg["baseline"]==BASE
            and cfg["scope"]==SCOPE and cfg["protections"]==PROTECT and cfg["focus_states"]==FOCUS
            and all(cfg[k]==v for k,v in FLAGS.items()), "P588 deney planı")
    require(cfg["package"]=={k:digest(HERE/k) for k in PACKAGE}, "P588 paket kimliği")
    old = parent()
    require(cfg["models"]==old["models"] and cfg["a1_contract_id"]==old["a1_contract_id"],
            "P21 ve model kimlikleri")
    return cfg
