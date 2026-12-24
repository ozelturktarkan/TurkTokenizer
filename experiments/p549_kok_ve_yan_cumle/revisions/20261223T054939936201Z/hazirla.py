"""P549 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p548_dik_iki_yon import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T050908055927Z"
PIN="46ef2dd7934f51649fdd4a84ff506850868ec817a4f9d46ba497e80613f56562"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.old.PARENT,old.old.DELTA
GROUPS={"kök":4,"karşıt":10,"ana kayıp":6,"ana fırsat":7}
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","hedef_27.tsv",
         "karsit_25.tsv","kontrol_146.tsv","panel_515.tsv","ETIKETLER.md","sonuclar.json","SONUC.md")


def sources():
    pins={}
    def pin(f,want):
        k=rel(f)
        require(f.resolve().is_relative_to(ROOT) and pins.get(k,want)==want and
                (k in pins or digest(f)==want),k)
        pins[k]=want
    f=PREV/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    note=read(f)
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P548 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==41 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P548 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                PREV/"oncelikli_27.tsv",old.PREV/"ayni_ikili.tsv"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    seq=table(PREV/"oncelikli_27.tsv")
    data=read(RUN/"oneriler.json")
    stats=read(RUN/"sonuclar.json")
    main={w["address"]for w in seq}
    links=[a for w in seq for a in json.loads(w["related"])]
    peers=set(links)
    assess={a for a,v in data["inner"].items() if v["role"]=="assessment" and v["pool"]}
    prior={w["address"]for w in seq if not w["P543_A"]}
    require(len(main)==27 and Counter(w["group"]for w in seq)==GROUPS and
            len(links)==25 and len(peers)==20 and not peers&(assess|main),"Başlangıç listeleri")
    require(len(assess)==146 and len(prior)==14 and prior<=data["prior"].keys() and
            main-assess==prior and len(main&data["prior"].keys())==23,"Kesişimler")
    require(len(data["panel"])==515 and stats["panel"]["all"]["exact"]==489 and
            stats["panel"]["all"]["cold_exact"]==488,"P548 panel")
    # Karar aşamasında grup, referans, hazır yorum veya beklenen karşı aday okunmaz.
    save(HERE/"adresler.json",dict(p185=sorted(prior),assessment=sorted(assess),context=sorted(peers)))
    return dict(phase="P549",source_run=RUN.name,components=stats["components"],groups=GROUPS,
        main=27,previous_loss_overlap=23,primary_overlap=13,primary=146,peer_positions=20,peer_links=25,
        train_unique=180,panel=515,protected=489,previous_cold=488,development_only=True,
        review="agent_draft",reference_stage="after_trace",**FLAGS)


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
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json","adresler.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P549.md")
    save(HERE/"preparation.json",dict(phase="P549",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P549",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P549 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),GROUPS)


if __name__=="__main__":
    build()
