"""P569 kaydını, donmuş doğal sıklıkları ve inceleme kapsamını sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p569_kaynak_ve_gorev import hazirla as old
from experiments.p569_kaynak_ve_gorev.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261223T234156162729Z"
BASE=old.BASE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="2c7624d56b302267a14dc6948eabe1f9d8083c234209db0568ff0df0fcc14a7e"
P545=old.P545
SCOPE="P570_POSSESSIVE_ACCUSATIVE_SHADOW"
ARMS=("dar","genis")
GROUPS={"koruma":140,"fırsat":20,"üçüncü":1,"belirsiz":4}
TABLES={"kararlar.tsv.gz":"all","inceleme_165.tsv":"focus","firsat_20.tsv":"fırsat",
    "koruma_140.tsv":"koruma","ucuncu_yol.tsv":"üçüncü","belirsiz_4.tsv":"belirsiz",
    "koruma_22021.tsv.gz":"protected","engellenen_27.tsv":"blocked","panel_515.tsv":"panel",
    "kazanim_46.tsv":"gained","geri_alinan_42.tsv":"restored","degisenler.tsv":"changed",
    "kayiplar.tsv":"losses","kazanclar.tsv":"wins","kalan_firsatlar.tsv":"remaining"}
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "karsilastirma.tsv","kaynak_olcumleri.tsv","gerekceler.tsv",*TABLES)

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P569" and review["run"]==RUN.name and not review["rerun"],"P569 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P569" and receipt["source_run"]==old.RUN.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P569 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (RUN/"kararlar.tsv.gz",RUN/"izler.jsonl.gz",old.RUN/'kararlar.tsv.gz',P/"kosu_incelemesi.json",P545,
                BASE/"panel_515.tsv",BASE/"kararlar.tsv.gz",old.RUN/"izler.jsonl.gz",
                ROOT/"releases/p21-stable/lock.json",ROOT/"experiments/p546_ortak_baglam/baglam.py",
                old.old.RUN/"izler.jsonl.gz",ROOT/"experiments/p567_dort_grup_kabul/izler.py",P/"izler.py",P/"olcum.py")),"P569 kaynakları")
    return sources

def plan():
    return dict(phase="P570",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        models=read(RUN/"receipt.json")["models"],thresholds=read(BASE/"receipt.json")["thresholds"],
        baseline="P185",comparison="p569",words=WORDS,groups=GROUPS,focus=165,
        outside=28285,protected=22021,blocked=27,former_blocks=17,new_blocks=10,
        gained=46,restored=42,panel=515,historical=489,offline=True,arms=list(ARMS),
        targets={"CASE_ACC":16,"POSS_3_SING":4},primary="dar",
        policy="P569 aynen korunur. Dar ve geniş koşullar iki ayrı aday önerisidir.",
        label_audit="Referanslar ve gruplar yalnız mühürlü izlerden sonra kullanılır.",
        output_modified=False,source_labels_fixed=True,rescore=False,**FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P570")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P570.md"])
    save(HERE/"preparation.json",dict(phase="P570",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P570",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P570 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P570 planı")
    return pkg,cfg
