"""P564'ün tamamlanan koşusunu, kaynak zincirini ve bu paketi sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p564_kabul_ve_ret import hazirla as old
from experiments.p564_kabul_ve_ret.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261223T215403547562Z"
BASE=old.RUN
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="9e635261749bdc719ac57e715caf6dd3cd16e4c940b84f02c7a8ede7ba984fdf"
DIFF=P/"degisim_incelemesi_112.tsv"
SCOPE="P565_FIXED_P185_P564_CONTEXT_REPLAY"
ARMS=("P185","dar","baglam","p565")
FAMILIES={"ortak_rakip":28,"P546_ve_secici":19,"gelecek_ve_sifat_fiil":5,"kabul_riski":11}
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "kararlar.tsv.gz","inceleme_63.tsv","kontrol_49.tsv","degisenler.tsv","panel_515.tsv",
       "kazanim_46.tsv","engellenen_17.tsv","kayip_42.tsv","yeni_yanlis_4.tsv",
       "koruma_21975.tsv.gz","ortak_ret_4218.tsv.gz","karsilastirma.tsv","belgeler.tsv")

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P564" and review["run"]==RUN.name and not review["rerun"],"P564 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P564" and receipt["source_run"]==BASE.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P564 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (DIFF,old.prev.LOCK,old.OLD,old.FOCUS,BASE/"kararlar.tsv.gz",
                P/"izler.py",P/"olcum.py",old.P/"karar.py",old.prev.P546/"baglam.py")),"P564 kaynakları")
    return sources

def plan():
    return dict(phase="P565",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        models=read(RUN/"receipt.json")["models"],thresholds=read(BASE/"receipt.json")["thresholds"],
        arms=list(ARMS),baseline="P185",comparison="baglam",words=WORDS,
        groups=FAMILIES,control=49,focus=63,protected=21975,panel=515,historical=489,
        previous=dict(gained=46,blocked=17,lost=42,added_wrong=4,unknown_to_bpe=3),
        shared=4218,offline=True,policy="P564 bağlam veya P185. Fiziksel yol değişmez.",**FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P565")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P565.md"])
    save(HERE/"preparation.json",dict(phase="P565",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P565",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P565 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P565 planı")
    return pkg,cfg
