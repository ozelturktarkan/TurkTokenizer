"""Makbuz sabitleme ve şema denetimi. Deney başlatmaz."""
import ast
import csv
import gzip
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import digest,require,read,table,save,stream
from experiments.p547_uc_desen_train import hazirla as old

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T044354851979Z"
P543=HERE.parent/"p543_kontrollu_a3/runs/20261223T023458394706Z"
P544=HERE.parent/"p544_a3_katki_ayrimi/runs/20261223T030121696546Z"
P545=old.P545
P546=old.OLD
TRAIN,LEDGER,A1,rel=old.TRAIN,old.LEDGER,old.A1,old.rel
PIN="9550532eedb9ec698c2830742bdde1a1fe29d4207fe62d38938647809a08c324"
PIN543="85ebf60186b0adb30c402400e2c8b74d8720bf328b01e5f1125f69112536fd18"
ROLES={"assessment":7053,"fit":6754,"threshold":7120}
FLAGS=dict(old.FLAGS,rescored=False)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","aday_ciftleri.tsv",
    "iki_yon.tsv","degisimler.tsv","kayip_403.tsv","etiket_inceleme.tsv","panel_515.tsv",
    "ETIKETLER.md","sonuclar.json","SONUC.md")


def source_rows():
    with gzip.open(P543/"kararlar.tsv.gz","rt",encoding="utf-8-sig",newline="") as fp:
        yield from csv.DictReader(fp,delimiter="\t")


def sources():
    pins={}
    def pin(f,expected):
        k=rel(f)
        require(pins.get(k,expected)==expected and (k in pins or digest(f)==expected),k)
        pins[k]=expected
    f=PREV/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    note=read(f)
    require(note["run"]==RUN.name and not note["applied"],"P547 inceleme")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    rc=read(RUN/"receipt.json")
    require(rc["preparation"]==note["preparation_sha256"] and rc["checks"]==82 and
            rc["components"]["a1"]==A1 and not rc["applied"],"P547 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in rc["outputs"].items():
        pin(RUN/name,sha)
    pin(P543/"receipt.json",PIN543)
    rc=read(P543/"receipt.json")
    require(rc["a1_contract_id"]==A1 and not rc["sealed_test_used"],"P543")
    for name in ("kararlar.tsv.gz","A/manifest.json","A/weights.npy","A/vocabulary.json"):
        pin(P543/name,rc["outputs"][name])
    pin(P543.parents[1]/"preparation.json",rc["preparation"])
    for p in (P544/"izler.jsonl.gz",P544/"tarama.json",P544/"receipt.json",TRAIN,LEDGER,
              P545/"p185.json",P546/"girdiler.json"):
        require(rel(p) in pins,rel(p))
    return pins


def plan():
    manifest=read(P543/"A/manifest.json")
    history=read(P544/"tarama.json")
    require(history["scorer_ids"]["A"]==manifest["model_id"] and
            history["sha256"]==digest(P544/"izler.jsonl.gz") and manifest["arm"]=="A"
            and manifest["a1_contract_id"]==A1 and manifest["extra_columns"]==0 and
            history["counts"]["n"]==sum(ROLES.values()),"P543 A ve P544")
    count=read(RUN/"sonuclar.json")
    require(count["panels"]["all"]["exact_preserved"]==489 and count["train"]["all"]["loss"]==403
            and count["train"]["all"]["gain"]==0 and count["panels"]["all"]["n"]==515,"P547 tabanı")
    return dict(phase="P548",source_run=RUN.name,inner_run=P543.name,scores_run=P544.name,
        roles=ROLES,primary="assessment",components=dict(a1=A1,inner_A=manifest["model_id"],
        panel_reference=count["components"]),losses=403,protected=489,positions=515,
        development_only=True,comparison="two-way PART_DIK, same root and inflection",
        review="agent_draft",**FLAGS)


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    pins=sources()
    save(HERE/"plan.json",plan())
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree)if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P548.md")
    save(HERE/"preparation.json",dict(phase="P548",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P548",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P548 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),ROLES)


if __name__=="__main__":
    build()
