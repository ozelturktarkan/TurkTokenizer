"""P563 arşivini, panelin kökenini ve deney planını sabitle."""
import ast
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import read,save,require,digest,atomic,table
from experiments.p563_uc_sistem_dev_web import hazirla as prev
from experiments.p563_uc_sistem_dev_web.hazirla import ROOT,rel,now,A1,FLAGS,pack,sha,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=prev.HERE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="27e6114e139a83ae60ec2b23dac6835c60ce1128f5fd3986ef6010edde7b559d"
RUN=P/"runs/20261223T204230089233Z"
FOCUS=P/"karar_farklari_258.tsv"
FREQ=ROOT/"results_architecture_p21/full-frequencies.json"
OLD=prev.P545/"runs/20261223T032739225059Z/p185.json"
ARMS=("P185","dar","baglam")
MODES=ARMS[1:]
SCOPE="P564_FIXED_P185_REPLAY_DEV_P225"
FILES=("kontroller.json","izler.jsonl.gz","iz_makbuzu.json","sonuclar.json","SONUC.md",
       "kararlar.tsv.gz","degisenler.tsv","inceleme_258.tsv","panel_515.tsv","bes_ek.tsv",
       "koruma_21975.tsv.gz","ortak_ret_4218.tsv.gz","karsilastirma.tsv","belgeler.tsv")

def pins():
    require(digest(REVIEW)==STAMP,"P563 inceleme makbuzu")
    r=read(REVIEW)
    require(RUN.name==r["run"] and r["phase"]=="P563" and r["experimental_baseline"]=="P185","P563 koşusu")
    pins={rel(REVIEW):STAMP}
    def pin(path,want):
        k=rel(path)
        require(pins.setdefault(k,want)==want and digest(path)==want,k)
    for k in ("outputs","additional_sources"):
        for f,v in r[k].items():
            pin(ROOT/f,v)
    pin(P/"preparation.json",r["preparation_sha256"])
    pin(RUN/"receipt.json",r["receipt_sha256"])
    old=read(RUN/"receipt.json")
    prep=read(P/"preparation.json")
    require(old["preparation"]==r["preparation_sha256"] and old["models"]==prep["models"]
            and old["a1_contract_id"]==A1 and read(RUN/"status.json")["state"]=="COMPLETE"
            and all(old[k]==v for k,v in FLAGS.items()),"P563 sabit koşu")
    for k in ("sources","package"):
        for f,v in prep[k].items():
            pin(ROOT/f,v)
    for f,v in old["outputs"].items():
        pin(RUN/f,v)
    require(all(rel(f) in pins for f in (FREQ,FOCUS,prev.LOCK,prev.REPLAY,prev.PANEL,
            prev.DEV,prev.WEB/"panel.json",prev.WEB/"score.py",ROOT/"context_p21.py")),"Eksik kaynak")
    for path in (prev.P546/"baglam.py",prev.P546/"__init__.py"):
        pin(path,read(prev.P546/"preparation.json")["package"][rel(path)])
    require(rel(OLD.parent/"receipt.json") in pins,"P545 makbuzu")
    pin(OLD,read(OLD.parent/"receipt.json")["outputs"]["p185.json"])
    for f in ("experiments/p543_kontrollu_a3/dosya.py","context_p19.py","context_p20.py","stable_p21.py"):
        if f not in pins:
            pin(ROOT/f,digest(ROOT/f))
    # P563 partilerinin kimlikleri imzalı tarama makbuzundan gelir.
    m=read(RUN/"tarama_makbuzu.json")
    require(m["models"]==old["models"] and m["preparation"]==old["preparation"] and
            len(m["batches"])==153,"P563 ara kayıtları")
    for name,v in m["batches"].items():
        proof=RUN/(name+".sha.json")
        pin(proof,v)
        pin(RUN/(name+".json.gz"),read(proof)["sha256"])
    return pins

def plan():
    prior=read(RUN/"receipt.json")
    return dict(phase="P564",scope=SCOPE,baseline="P185",models=prior["models"],source_run=RUN.name,
        thresholds=prior["thresholds"],arms=list(ARMS),words=WORDS,
        groups={"opportunity":66,"absent":65,"present":13,"unknown":4,"veto":110},
        protected=21975,shared=4218,panel={"original":484,"additional":5,"open":26},
        policy={"dar":"Aynı öneri, açık bağlam ve sözlük desteği. Güçlü karşı kanıtta ertele.",
                "baglam":"Ek çekim, tümce ve rakip çözümleme kanıtı."},
        offline=True,alternate_path_accepted=False,**FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P564")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(set(checks))==len(checks),"Tekil sınamalar")
    save(HERE/"plan.json",plan())
    files.extend([HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P564.md"])
    save(HERE/"preparation.json",dict(phase="P564",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P564",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P564 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and cfg["models"]["P185"]["a1"]==A1,"P564 planı")
    return pkg,cfg
