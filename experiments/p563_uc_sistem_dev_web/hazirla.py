"""P563 kaynakları ve yalnız değerlendirme yetkisi. Model çalıştırmaz."""
import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from experiments.p543_kontrollu_a3.dosya import digest,read,save,require,table

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EXP=HERE.parent
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
LOCK=ROOT/"releases/p21-stable/lock.json"
DEV=ROOT/"results_architecture_p21/dev-aligned-source.jsonl.gz"
D250=EXP/"p250_regression/runs/20261215T024930610319Z"
WEB=EXP/"p225_blind_paths"
W225=WEB/"runs/20261210T090827704281Z"
P545=EXP/"p545_p185_kabul_denetimi"
P546=EXP/"p546_ortak_baglam"
P557=EXP/"p557_eylem_adi_ve_yuklem"
P562=EXP/"p562_iki_a2_kalibrasyon"
LAST=P562/"runs/20261223T201742946363Z"
PANEL=P546/"runs/20261223T042144430688Z/karsilastirma_515.tsv"
REPLAY=P557/"runs/20261223T174056699069Z/panel_515.tsv"
STAMPS={
 P545:"1933b1f26c9ef8e68b0c9e54515c2a8b89673a55a530aa35234d433d8c329030",
 P546:"bcb70115840fb43784352d0617aee436c88e401d79ae2661d92ca925c41c5dde",
 P557:"e18d47738df0f24b61d58c5c6cb5d4d8bd879a80ee1de51780d6cd425eaf7eb6",
 P562:"aa0325611a5a3840327f05e4c0deac50fce1546719c69e53aa1ace9587dbfa1e"}
ARMS=("P185","A","B")
SETS=("DEV","P225")
PAIRS=(("P185","A"),("P185","B"),("A","B"))
SIZE={"DEV":1985,"P225":512}
WORDS={"DEV":23478,"P225":4972}
BATCH=50
SCOPE="P563_P185_AB_DEV_P225_ONLY"
FLAGS=dict(training_applied=False,calibration_applied=False,threshold_search=False,labels_changed=False,
           production_changed=False,applied=False,independent_result=False,sealed_test_used=False,
           automatic_selection=False,development_only=True)
FILES=("kontroller.json","tarama_makbuzu.json","kararlar.tsv.gz","panel_515.tsv","panel_degisimi.tsv",
       "bes_kazanim.tsv","degisimler.tsv.gz","yanlis_kabuller.tsv","karsilastirma.tsv",
       "belgeler.tsv","gecisler.tsv","sonuclar.json","SONUC.md")

def now():
    return datetime.now(timezone.utc).isoformat()

def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()

def pack(v):
    return json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True,allow_nan=False)

def sha(v):
    return hashlib.sha256(pack(v).encode()).hexdigest()

def sources():
    entries={}
    def pin(f,want):
        k=rel(f)
        require(entries.get(k,want)==want and (k in entries or digest(f)==want),k)
        entries[k]=want
    for d,signature in STAMPS.items():
        f=d/"kosu_inceleme_makbuzu.json"
        pin(f,signature)
        review=read(f)
        folder=d/"runs"/review["run"]
        pin(d/"preparation.json",review["preparation_sha256"])
        pin(folder/"receipt.json",review["receipt_sha256"])
        proof=read(folder/"receipt.json")
        require(not proof.get("sealed_test_used",False),d.name)
        if d==P545:
            prep=read(d/"preparation.json")
            for k,v in prep["sources"].items():
                if Path(k).name not in ("LATEST_RUN.txt","LATEST_COMPLETE.txt"):
                    pin(ROOT/k,v)
            for n in ("konumlar.json","plan.json"):
                pin(d/n,prep["package"][rel(d/n)])
        elif d==P562:
            require(folder==LAST and proof["calibration_applied"] and not proof["production_changed"],"P562")
            for item in ("sources","package"):
                for k,v in read(d/"preparation.json")[item].items():
                    pin(ROOT/k,v)
            for k,v in proof["outputs"].items():
                pin(folder/k,v)
            pin(d/"onay.json",proof["approval"])
        else:
            f=PANEL if d==P546 else REPLAY
            require(f.parent==folder,"Panel koşusu")
            pin(f,proof["outputs"][f.name])
    for f in (LOCK,DEV,D250/"paired.jsonl.gz",D250/"result.json",W225/"pairs.jsonl",
              W225/"P185.jsonl",W225/"result.json",WEB/"reference.json",WEB/"panel.json",
              WEB/"preparation.json",ROOT/"a23/runtime.py",EXP/"p185_plural_owner/model.py"):
        require(rel(f) in entries,rel(f))
    pin(WEB/"score.py",read(WEB/"preparation.json")["inputs"][rel(WEB/"score.py")])
    return entries

def plan():
    receipt=read(LAST/"receipt.json")
    ids={"P185":read(P545/"plan.json")["models"]}
    web=read(WEB/"preparation.json")["p185_components"]
    require(ids["P185"]==read(D250/"result.json")["models"]["P185"]==
            dict(a1=web["a1"],a3=web["a3"],a2=web["gate"]),"P185 kimlikleri")
    cuts={}
    for a in ("A","B"):
        m=read(LAST/a/"model.json")
        require(m["model_id"]==receipt["models"][a] and m["scorer_id"]==receipt["scorers"][a]
                and m["a1_contract_id"]==A1,"P562 "+a)
        cuts[a]=m["threshold"]["value"]
        ids[a]=dict(a1=A1,a2=m["model_id"],a3=m["scorer_id"])
    require(all(x["a1"]==A1 for x in ids.values()) and len(set(x["a2"] for x in ids.values()))==3,"A1/A2")
    return dict(phase="P563",scope=SCOPE,models=ids,thresholds=cuts,sentences=SIZE,words=WORDS,
                documents={"DEV":36,"P225":512},web_judged={"full":3148,"root":3788},
                panel=dict(total=515,original=484,additional=5,kept_target=489,open=26),
                batch=BATCH,bootstrap=dict(replicates=2000,seed=563,unit="document"),
                reference="P250 DEV / P225 original full and root",**FLAGS)

def build():
    require(not (HERE/"runs").exists() and not (HERE/"preparation.json").exists(),"Mevcut P563")
    pins=sources()
    config=plan()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    names=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    save(HERE/"plan.json",config)
    files.extend((HERE/"plan.json",HERE/"BASLAT.cmd",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P563.md"))
    save(HERE/"preparation.json",dict(phase="P563",scope=SCOPE,sources=pins,models=config["models"],
         package={rel(f):digest(f) for f in files},checks=len(names),a1_contract_id=A1,
         runner="user",experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P563",state="READY",preparation=tag,run=None,updated_utc=now(),
         experiment_started=False,message="DEV ve P225 karşılaştırması kullanıcı başlatıcısına hazır.",**FLAGS))
    print("P563",len(pins),len(files),len(names),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["phase"]=="P563" and pkg["scope"]==SCOPE
            and pkg["a1_contract_id"]==A1 and pkg["runner"]=="user","P563 kimliği")
    for group in ("sources","package"):
        for k,h in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==h,k)
    cfg=read(HERE/"plan.json")
    require(cfg==plan() and cfg["models"]==pkg["models"],"Sabit ayarlar")
    return pkg,cfg
