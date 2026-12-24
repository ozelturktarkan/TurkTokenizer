"""P570 kaydını, donmuş doğal sıklıkları ve inceleme kapsamını sabitle."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,require,table,stream
from experiments.p570_iyelik_ve_belirtme import hazirla as old
from experiments.p570_iyelik_ve_belirtme.hazirla import ROOT,rel,A1,FLAGS,pack,now,SETS,WORDS

HERE=Path(__file__).resolve().parent
P=old.HERE
RUN=P/"runs/20261224T000601079683Z"
BASE=old.BASE
REVIEW=P/"kosu_inceleme_makbuzu.json"
STAMP="8c384c7a78a785a40d35ce73f82a8bbbd7aaae129e41c316f7fd96e2dcf8ae1b"
P545=old.P545
P568=old.old.RUN
P569=old.RUN
SCOPE="P571_P185_P568_LIVE"
TABLES={"kararlar.tsv.gz":"all","koruma_22021.tsv.gz":"correct","engellenen_27.tsv":"blocks",
        "panel_515.tsv":"panel","kazanim_46.tsv":"gain","geri_alinan_42.tsv":"recovery",
        "degisenler.tsv":"diff","kayiplar.tsv":"loss","p185_farklari.tsv":"delta"}
FILES=("kontroller.json","iz_makbuzu.json","sonuclar.json","SONUC.md","kaynak_olcumleri.tsv",
       "cumleler.tsv","rotalar.tsv",*TABLES)

def pins():
    sources={}
    def pin(f,want):
        key=rel(f)
        require(sources.setdefault(key,want)==want and digest(f)==want,key)
    pin(REVIEW,STAMP)
    review=read(REVIEW)
    require(review["phase"]=="P570" and review["run"]==RUN.name and not review["rerun"],"P570 kaydı")
    pin(P/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    prep=read(P/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P570" and receipt["source_run"]==old.RUN.name and
            receipt["preparation"]==review["preparation_sha256"] and
            receipt["a1_contract_id"]==A1 and all(receipt[k]==v for k,v in FLAGS.items()),"P570 sözleşmesi")
    for group in (prep["sources"],prep["package"],review["outputs"],review["additional_sources"]):
        for key,want in group.items():
            pin(ROOT/key,want)
    for key,want in receipt["outputs"].items():
        pin(RUN/key,want)
    require(read(RUN/"status.json")["state"]=="COMPLETE" and
            read(BASE/"receipt.json")["models"]==receipt["models"] and all(
                rel(path) in sources for path in (P568/"kararlar.tsv.gz",P569/"kararlar.tsv.gz",
                P569/"izler.jsonl.gz",P545,BASE/"panel_515.tsv",BASE/"kararlar.tsv.gz",
                ROOT/"releases/p21-stable/lock.json",ROOT/"experiments/p546_ortak_baglam/baglam.py")),
                "P570 kaynakları")
    selected=ROOT/"releases/selected.json"
    require(read(selected)["release"]=="S06E-P21-Stable-v1.0.0","P21 seçimi")
    pin(selected,digest(selected))
    return sources

def runtime_spec(sources):
    from experiments.p563_uc_sistem_dev_web.hazirla import LAST
    freq="results_architecture_p21/full-frequencies.json"
    files={k:v for k,v in sources.items() if
           k in (freq,"a23/runtime.py","pipeline_p21.py","bootstrap.py","experiments/p185_plural_owner/model.py",
                 "experiments/p546_ortak_baglam/baglam.py","experiments/p561_iki_a3_9_3/ozellik.py",
                 "experiments/p562_iki_a2_kalibrasyon/kalibrasyon.py","experiments/p563_uc_sistem_dev_web/hazirla.py")
           or (k.startswith(tuple("experiments/p"+str(i)+"_" for i in range(564,569))) and
               k.endswith(("/kural.py","/kapi.py","/izler.py")))}
    require(freq in files and sum(k.endswith("/izler.py") for k in files)==5 and
            sum(k.endswith(("/kural.py","/kapi.py")) for k in files)==5,"Motor katmanları")
    for name in ("__init__.py","motor.py"):
        files[rel(HERE/name)]=digest(HERE/name)
    ref=read(BASE/"receipt.json")
    return dict(phase="P571",arms=["P185","A","B"],models=ref["models"],thresholds=ref["thresholds"],
                frequency=freq,pairs=rel(LAST),files=files)

def plan():
    ref=read(BASE/"receipt.json")
    return dict(phase="P571",scope=SCOPE,source_run=RUN.name,base_run=BASE.name,
        reference_run=P568.name,models=ref["models"],thresholds=ref["thresholds"],
        engine=dict(ref["models"]["P185"],a2="P571:"+digest(HERE/"motor.json")),
        baseline="P185",comparison="P568",words=WORDS,sentences=2497,slots=28065,batch=50,
        protected=22021,blocked=27,former_blocks=17,new_blocks=10,gained=46,restored=42,
        panel=515,historical=489,offline=True,p570_rules=False,raw_input_only=True,
        policy="Önce canlı motorun çıktısını kaydet. Kaynak ve arşivi daha sonra karşılaştır.",**FLAGS)

def build():
    require(not (HERE/"preparation.json").exists() and not (HERE/"runs").exists(),"Mevcut P571")
    sources=pins()
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    cases=next(ast.literal_eval(x.value) for x in ast.walk(tree) if isinstance(x,ast.Assign)
               and isinstance(x.targets[0],ast.Name) and x.targets[0].id=="samples")
    checks=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="check":
            name=n.args[0]
            if isinstance(name,ast.Constant):
                checks.append(name.value)
            else:
                checks.extend(title+name.right.value for title,_ in cases)
    require(checks and len(checks)==len(set(checks)),"Tekil sınama adları")
    save(HERE/"motor.json",runtime_spec(sources))
    save(HERE/"plan.json",plan())
    files.extend([HERE/"motor.json",HERE/"BASLAT.cmd",HERE/"plan.json",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P571.md"])
    save(HERE/"preparation.json",dict(phase="P571",scope=SCOPE,runner="user",sources=sources,
        package={rel(f):digest(f) for f in files},checks=len(checks),experiment_started=False,**FLAGS))
    tag=digest(HERE/"preparation.json")
    save(HERE/"status.json",dict(phase="P571",state="READY",preparation=tag,run=None,
        message="Kullanıcının çalıştırması için hazır.",updated_utc=now(),experiment_started=False,**FLAGS))
    print(len(sources),len(files),len(checks),tag)

def verify(tag):
    pkg=read(HERE/"preparation.json")
    require(digest(HERE/"preparation.json")==tag and pkg["runner"]=="user" and pkg["scope"]==SCOPE
            and pkg["sources"][rel(REVIEW)]==STAMP,"P571 kimliği")
    for group in ("package","sources"):
        for k,v in pkg[group].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==v,k)
    cfg=read(HERE/"plan.json")
    require(read(HERE/"motor.json")==runtime_spec(pkg["sources"]),"Çalışma bileşenleri")
    require(cfg==plan() and all(v["a1"]==A1 for v in cfg["models"].values()),"P571 planı")
    return pkg,cfg
