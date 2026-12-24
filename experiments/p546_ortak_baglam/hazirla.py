"""P545 arşivini sabitle. Hazırlıkta çözümleyici ve karar kodu çağrılmaz."""
import ast
from collections import Counter
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import atomic,save,read,digest,require,table
from experiments.p545_p185_kabul_denetimi import hazirla as previous

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=previous.HERE
RUN=OLD/"runs/20261223T032739225059Z"
A1=previous.A1
PIN="1933b1f26c9ef8e68b0c9e54515c2a8b89673a55a530aa35234d433d8c329030"
PANELS=("DEV","P225")
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","karsilastirma_515.tsv",
         "inceleme_16.tsv","aday_eksikleri_15.tsv","koruma_484.tsv","benzer_25.tsv",
         "degisimler.tsv","sonuclar.json","SONUC.md")
FLAGS=dict(applied=False,training_applied=False,calibration_applied=False,production_changed=False,
           threshold_search=False,labels_changed=False,sealed_test_used=False,independent_result=False)
rel=previous.rel


def inputs():
    pins={}
    def pin(f,expected=None):
        path=f.resolve()
        require(path.is_relative_to(ROOT),str(path))
        key=rel(path)
        value=pins.get(key) or digest(path)
        require(expected is None or value==expected,key)
        pins[key]=value
    ref=OLD/"kosu_inceleme_makbuzu.json"
    pin(ref,PIN)
    proof=read(ref)
    require(proof["run"]==RUN.name and proof["experimental_baseline"]=="P185" and not proof["applied"],"P545")
    for k,v in proof["outputs"].items():
        pin(ROOT/k,v)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(OLD/"preparation.json",proof["preparation_sha256"])
    receipt=read(RUN/"receipt.json")
    history=read(OLD/"preparation.json")
    require(receipt["preparation"]==proof["preparation_sha256"] and receipt["components"]["a1"]==A1
            and all(receipt[k] is False for k in FLAGS),"P545 sözleşmesi")
    for block in ("package","sources"):
        for k,v in history[block].items():
            pin(ROOT/k,v)
    for k,v in receipt["outputs"].items():
        pin(RUN/k,v)
    for name in ("stable_p21.py","releases/p21-stable/lock.json","context_p21.py","typed_candidates_p21.py"):
        pin(ROOT/name)
    return pins


def design(raw):
    require(previous.manifest(raw)==read(OLD/"konumlar.json"),"P545 adresleri")
    base=read(RUN/"p185.json")
    old=read(RUN/"p21.json")
    hist=read(OLD/"kosu_incelemesi.json")
    require(raw.keys()==base.keys()==old.keys() and len(base)==515 and hist["run"]==RUN.name,"515 kayıt")
    addresses={t["address"] for t in table(OLD/"desenler_31.tsv")}
    near={t["control"] for t in table(OLD/"benzer_kontroller_25.tsv")}
    protected={t["address"] for t in table(RUN/"koruma_484.tsv")}
    require(len(near)==25 and near<=protected and len(protected)==484 and len(addresses)==31
            and addresses|protected==raw.keys() and not addresses&protected,"Ayrık kümeler")
    sizes={k:v["count"] for k,v in hist["groups"].items()}
    require(sizes==dict(A=3,B=4,C=6,D=3,E=3,F=7,G=5),"Dört ana grup ve üç eksik türü")
    count=0
    for key,word in raw.items():
        p,q=old[key],base[key]
        cs=q["candidates"]
        require(p["route"]=="BPE" and q["route"]=="MORPH" and p["chosen"]==q["chosen"]==cs[0]["key"]
                and q["ids"] in cs[0]["ids"] and q["search_complete"] and all(c["ids"] for c in cs)
                and len(cs)==len({c["key"]for c in cs}) and word["text"][word["start"]:word["end"]]==word["raw"],
                key+" arşiv biçimi")
        count+=len(cs)
    require(count==1813,"Aday kapsamı")
    return dict(phase="P546",source_run=RUN.name,models=read(RUN/"receipt.json")["components"],
        panels=read(OLD/"plan.json")["panels"],groups=sizes,total=len(base),candidates=count,
        reachable=16,absent=15,protected=484,near_subset=25,development_only=True,
        comparison="P185 proposal vs. offline contextual alternative",fallback="keep P185",
        emission=False,**FLAGS)


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    pins=inputs()
    raw,_=previous.cases()
    plan=design(raw)
    # Ham cümle, sözcük ve adres dışında değerlendirme alanı taşınmaz.
    save(HERE/"girdiler.json",{k:raw[k] for k in sorted(raw)})
    save(HERE/"plan.json",plan)
    files=list(sorted(HERE.glob("*.py")))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","girdiler.json","plan.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P546.md")
    save(HERE/"preparation.json",dict(phase="P546",source_run=RUN.name,a1_contract_id=A1,
        sources=pins,package={rel(f):digest(f) for f in files},checks=len(names),
        experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P546",state="READY",run=None,experiment_started=False,
        message="P546 hazır. Kullanıcı başlatacak.",preparation=digest(HERE/"preparation.json"),**FLAGS))
    print("Hazırlık",len(files),len(pins),len(names),plan["panels"],plan["candidates"])


if __name__=="__main__":
    build()
