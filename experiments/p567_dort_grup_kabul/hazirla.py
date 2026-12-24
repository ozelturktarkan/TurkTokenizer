"""P566 kaydını, donmuş doğal sıklıkları ve inceleme kapsamını sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p566_turemis_tamlayan import hazirla as old
from experiments.p566_turemis_tamlayan.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261223T222438493711Z"
BASE=old.BASE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="809c9a78554d5b55ebefcf918aa1520bbda129acb289fb5c5aba192992f0e1be"
COHORT=P/"yanlis_kabul_398.tsv"
FREQ=old.FREQ
P545=old.old.old.OLD
SCOPE="P567_FIXED_P566_ACCEPTANCE_AND_CANDIDATE_AUDIT"
ARMS=("P185","p566","p567")
GROUPS={"aday eksik":99,"kök":76,"kök türü":120,"ek zinciri veya son tür":103}
TABLES={"kararlar.tsv.gz":"all","inceleme_398.tsv":"focus","aday_eksik_99.tsv":"aday eksik",
    "kok_76.tsv":"kök","tur_120.tsv":"kök türü","zincir_103.tsv":"ek zinciri veya son tür",
    "degisenler.tsv":"changed","panel_515.tsv":"panel","koruma_22021.tsv.gz":"protected",
    "engellenen_17.tsv":"blocked","kazanim_46.tsv":"gained","geri_alinan_42.tsv":"restored",
    "alternatifler.tsv":"alternatives","soru_parcacigi.tsv":"particle","kayiplar.tsv":"losses"}
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "karsilastirma.tsv","belgeler.tsv",*TABLES)

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P566" and review["run"]==RUN.name and not review["rerun"],"P566 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P566" and receipt["source_run"]==old.RUN.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P566 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (COHORT,FREQ,P/"kosu_incelemesi.json",P545,
                BASE/"panel_515.tsv",BASE/"kararlar.tsv.gz",old.RUN/"izler.jsonl.gz",
                old.old.old.prev.LOCK,old.old.old.prev.P546/"baglam.py",P/"izler.py",P/"olcum.py")),"P566 kaynakları")
    return sources

def plan():
    return dict(phase="P567",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        models=read(RUN/"receipt.json")["models"],thresholds=read(BASE/"receipt.json")["thresholds"],
        arms=list(ARMS),baseline="P185",comparison="p566",words=WORDS,
        groups=GROUPS,focus=398,reachable=299,outside=28052,protected=22021,blocked=17,gained=46,restored=42,
        panel=515,historical=489,offline=True,policy="P566 kabulünü koru veya BPE kullan. Alternatif adaylar yalnız ölçüm için.",
        rescore=False,alternative_emitted=False,
        **FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P567")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P567.md"])
    save(HERE/"preparation.json",dict(phase="P567",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P567",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P567 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P567 planı")
    return pkg,cfg
