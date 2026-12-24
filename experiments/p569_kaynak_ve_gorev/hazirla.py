"""P568 kaydını, donmuş doğal sıklıkları ve inceleme kapsamını sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p568_ikileme_ve_ozel_ad import hazirla as old
from experiments.p568_ikileme_ve_ozel_ad.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261223T225904506771Z"
BASE=old.BASE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="899a8dc5f9b6135edd749c612650625ae8ab45861ca55128137b7c681fcd8f4f"
COHORT=P/"etiket_baglamlari_15.tsv"
P545=old.P545
SCOPE="P569_FIXED_P568_GRAMMAR_REVIEW"
GROUPS={"yer alan":5,"sık sık":10}
TABLES={"kararlar.tsv.gz":"all","koruma_22021.tsv.gz":"correct","engellenen_27.tsv":"blocked",
    "panel_515.tsv":"panel","kazanim_46.tsv":"gained","geri_alinan_42.tsv":"restored"}
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "inceleme_15.tsv","yer_alan_5.tsv","sik_sik_10.tsv","obekler_10.tsv","okuma_karsilastirma.tsv",
       "kaynak_olcumleri.tsv",*TABLES)

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P568" and review["run"]==RUN.name and not review["rerun"],"P568 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P568" and receipt["source_run"]==old.RUN.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P568 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (COHORT,old.RUN/'kararlar.tsv.gz',P/"kosu_incelemesi.json",P545,
                BASE/"panel_515.tsv",BASE/"kararlar.tsv.gz",old.RUN/"izler.jsonl.gz",
                old.old.old.old.old.prev.LOCK,old.old.old.old.old.prev.P546/"baglam.py",P/"izler.py",P/"olcum.py")),"P568 kaynakları")
    return sources

def plan():
    return dict(phase="P569",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        models=read(RUN/"receipt.json")["models"],thresholds=read(BASE/"receipt.json")["thresholds"],
        baseline="P185",comparison="p568",words=WORDS,groups=GROUPS,focus=15,phrases=10,
        original=14,extra=1,outside=28435,protected=22021,blocked=27,former_blocks=17,
        new_blocks=10,gained=46,restored=42,panel=515,historical=489,offline=True,
        policy="P568 çıktısını koru. Öbek görevi ve aday yolları yalnız değerlendirme için.",
        label_audit="Etiketler karar izinden sonra açılır. Her ikileme tek öbek sayılır.",
        rescore=False,alternative_emitted=False,source_labels_fixed=True,
        **FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P569")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P569.md"])
    save(HERE/"preparation.json",dict(phase="P569",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P569",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P569 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P569 planı")
    return pkg,cfg
