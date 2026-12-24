"""P565 kaydını, donmuş doğal sıklıkları ve inceleme kapsamını sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p565_baglam_kaniti import hazirla as old
from experiments.p565_baglam_kaniti.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261223T220850004382Z"
BASE=old.BASE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="66aa58862d98c94a01889fd5fd0c572a41a861d2d0bb3533116e47cb05ade6ac"
COHORT=P/"eylem_adi_752.tsv"
FREQ=old.old.FREQ
SCOPE="P566_VN_MA_FIXED_P565_REPLAY"
ARMS=("P185","p565","p566")
GROUPS={"dative":32,"other_third":252,"other":468}
TABLES={"kararlar.tsv.gz":"all","eylem_adi_752.tsv":"vn","yonelme_32.tsv":"dative",
    "kontrol_720.tsv":"controls","degisenler.tsv":"changed","panel_515.tsv":"panel",
    "koruma_22021.tsv.gz":"protected","engellenen_17.tsv":"blocked","kazanim_46.tsv":"gained",
    "geri_alinan_42.tsv":"restored","hedef.tsv":"target"}
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "karsilastirma.tsv","belgeler.tsv",*TABLES)

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P565" and review["run"]==RUN.name and not review["rerun"],"P565 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P565" and receipt["source_run"]==old.RUN.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P565 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (COHORT,FREQ,P/"kosu_incelemesi.json",old.old.OLD,
                BASE/"panel_515.tsv",BASE/"kararlar.tsv.gz",old.RUN/"izler.jsonl.gz",
                old.old.prev.LOCK,old.old.prev.P546/"baglam.py",P/"izler.py",P/"olcum.py")),"P565 kaynakları")
    return sources

def plan():
    return dict(phase="P566",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        models=read(RUN/"receipt.json")["models"],thresholds=read(BASE/"receipt.json")["thresholds"],
        arms=list(ARMS),baseline="P185",comparison="p565",words=WORDS,
        groups=GROUPS,controls=720,protected=22021,blocked=17,gained=46,restored=42,
        panel=515,historical=489,offline=True,policy="Yalnız P565'in ek kabulünde P185 BPE yoluna dönüş.",
        **FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P566")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P566.md"])
    save(HERE/"preparation.json",dict(phase="P566",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P566",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P566 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P566 planı")
    return pkg,cfg
