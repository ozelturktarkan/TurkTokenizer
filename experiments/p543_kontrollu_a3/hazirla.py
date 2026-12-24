"""P543 hazırlığı yalnız kayıt ve sözleşme okur. Öğrenme modülü çağrılmaz."""
import ast
from collections import Counter
from pathlib import Path
from .dosya import digest,read,save,table,export,require

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p542_a3_girdi_denetimi"
RUN=PREV/"runs/20261223T013539949913Z"
P541=HERE.parent/"p541_gelecek_ve_kapanis"
ARCH=HERE.parent/"p436_gorulmeyen_bicimler/runs/20261218T024728931980Z"
SPLITS=ARCH/"bolumler.json"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
BASE=ROOT/"results_architecture_p21"
NATIVE=BASE/"native-trained"
AUX=ROOT/"results_architecture_p17"
PROTOCOL=ROOT/"training_controls/architecture_p17/protocol.json"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN="3aecbae1daa46c5e4fcc01776847ae55ced0df12a36e3c7b8c6a145703fc7ea8"
ARMS=("A","B")
ROLES=("fit","threshold","assessment")
SIGNALS=("madan_bicimi","ca_bicimi")
FILES=("__init__.py","BASLAT.cmd","hazirla.py","dosya.py","ozellik.py","veri.py","egitim.py",
       "olcum.py","rapor.py","kontrol.py","kosu_denetimi.py","run.py","README.md","INCELEME.md",
       "plan.json","kontrol_100.tsv","diger_808.tsv")
OUTPUTS=("kontroller.json","A/weights.npy","A/manifest.json","A/vocabulary.json",
         "B/weights.npy","B/manifest.json","B/vocabulary.json","karsilastirma.tsv","belgeler.tsv",
         "kararlar.tsv.gz","kontrol_100.tsv","panel_908.tsv","a2_plani.json","result.json","SONUC.md")

def rel(p):
    return p.resolve().relative_to(ROOT).as_posix()

def pinned():
    sources={}
    def pin(p,h):
        k=rel(p)
        require(sources.get(k,h)==h and (k in sources or digest(p)==h),k)
        sources[k]=h
    f=PREV/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    proof=read(f)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    rc=read(RUN/"receipt.json")
    old=read(PREV/"preparation.json")
    require(proof["run"]==RUN.name and not proof["rerun"] and not proof["applied"]
            and rc["checks"]==46 and len(rc["outputs"])==14 and rc["a1_contract_id"]==A1
            and rc["preparation"]==proof["preparation_sha256"] and not rc["training_applied"],"P542 makbuzu")
    for base,entries in ((ROOT,old["sources"]),(ROOT,old["package"]),(ROOT,old["resume"]["files"]),
                         (RUN,rc["outputs"]),(ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in entries.items():
            pin(base/name,h)
    p17=AUX/"release-receipt.json"
    p21=BASE/"release-receipt.json"
    require(rel(p17) in sources and rel(p21) in sources,"P17/P21 makbuzu")
    for f in [PROTOCOL,PROTOCOL.with_name("native_train.py")]:
        pin(f,read(p17)["source_sha256"][str(f.relative_to(ROOT))])
    for f in ["inner-weights.npy","inner-fit.json"]:
        pin(BASE/f,read(p21)["artifact_sha256"][f])
    for f in [ROOT/"results_architecture_p15/repaired-train.jsonl.gz",LEDGER,SPLITS,ARCH/"bicimler.jsonl.gz",NATIVE/"example-metadata.jsonl.gz",
              NATIVE/"training-labels.npz",NATIVE/"matrix-split.npz",ROOT/"path_ranker_p21.py",
              ROOT/"a23/runtime.py",ROOT/"a23/protocol.json",ROOT/"releases/p21-stable/lock.json"]:
        require(rel(f) in sources,rel(f))
    return sources

def design():
    review=read(PREV/"kosu_incelemesi.json")
    require(review["contract"]["feature_candidates"]==list(SIGNALS) and not review["contract"]["blocked"]
            and not review["training_authorized"] and review["a1_contract_id"]==A1,"P542 sözleşmesi")
    roles={r["role"]:r for r in review["roles"]}
    require(roles["ranker_fit"]["examples"]==189155 and roles["ranker_fit"]["rows"]==853727
            and sum(roles[k]["examples"] for k in ROLES)==20927,"A3 rol sayıları")
    split=read(SPLITS)
    records={r["id"]:r for r in split["sentences"]}
    require(len(records)==27512 and len(split["shared"])==6 and not split["authored_hits"] and
            not any(v for fields in split["shared"].values() for v in fields.values()),"Rol örtüşmesi")
    fit=[s for s in records.values() if s["group"]==0]
    excluded={f:{b[f] for b in fit} for f in ("document","signature","old","folded")}
    prior={w["address"]:w for w in table(P541/"secici_908.tsv")}
    reserved=[]
    rest=[]
    risk=table(RUN/"risk_908.tsv")
    require(len(prior)==len(risk)==908 and {w["address"] for w in risk}==prior.keys(),"P541 adresleri")
    for item in risk:
        a=item["address"]
        sid,i=a.rsplit("/",1)
        s=records[sid]
        q=prior[a]
        require(s["group"]==1 and s["role"]==item["role"] in ROLES and i.isdecimal()
                and all(s[k] not in vals for k,vals in excluded.items()),a+" öğrenme kesişimi")
        require(q["change"]==item["change"] and q["branch"]==item["branch"] and
                (q["prior"]==q["gold"])==(q["change"] in ("lost","both_hit")) and
                (q["ek41"]==q["gold"])==(q["change"] in ("gain","both_hit")),a+" geçmiş karar")
        picked=item["change"] in ("lost","gain")
        require(not picked or (item["metadata"]=="1" and int(item["candidates"])>=2),a+" kontrol")
        (reserved if picked else rest).append(dict(address=a,document=s["document"],role=s["role"],
            change=item["change"],branch=item["branch"],raw=q["raw"],candidates=item["candidates"],
            metadata=item["metadata"],surface=item["surface"],usage="regression_only"))
    counts={role:dict(Counter(z["change"] for z in reserved if z["role"]==role)) for role in ROLES}
    require(counts=={"fit":{"lost":21,"gain":3},"threshold":{"lost":24,"gain":5},
            "assessment":{"lost":38,"gain":9}} and len(reserved)==100 and len(rest)==808
            and Counter(v["change"] for v in rest)=={"both_hit":797,"both_miss":11},"Kontrol dağılımı")
    opt=read(PROTOCOL)["optimization"]
    require(opt==dict(l2=1e-6,maxiter=250,ftol=1e-9,gtol=1e-5,maxcor=10),"P17 ayarları")
    plan=dict(phase="P543",source_run=RUN.name,a1_contract_id=A1,
        arms={"A":"P21 split","B":"P21 split + son biçim × aday yapısı ve en yakın ham komşular"},
        features=list(SIGNALS),optimizer="L-BFGS-B",optimization=opt,initialization="ZERO",
        settings=dict(context_ce=0.02,paired=0.0),threads=1,roles=roles,
        expected=dict(natural=189155,rows=853727,auxiliary=576,auxiliary_rows=1494,
                      evaluation=20927,assessment=7053,aligned_assessment=7048,focus_assessment=105,
                      excluded=14,reserved=100,lost=83,gain=17,other=808,unique=209),
        controls=counts,features_from=["words","index","keys"],target_policy="P21_UNCHANGED",
        metrics=["top1","paired_gain","paired_loss","mean_nll","document_delta","new_surface","latency"],
        primary="assessment",independent_evaluation=False,automatic_selection=False,gate_training=False,
        sealed_test_used=False,production_changed=False,approval_required=True)
    return plan,reserved,rest

def build():
    require(not any((HERE/n).exists() for n in ("onay.json","runs","LATEST_RUN.txt")),"Koşu veya onay mevcut")
    sources=pinned()
    plan,held,rest=design()
    save(HERE/"plan.json",plan)
    export(HERE/"kontrol_100.tsv",held)
    export(HERE/"diger_808.tsv",rest)
    for name in FILES:
        if name.endswith(".py"):
            compile((HERE/name).read_text(encoding="utf8"),name,"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and
            isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(set(checks))==len(checks),"Sınama adları")
    files=[HERE/f for f in FILES]+[ROOT/"DEVAM-NOKTASI-P543.md"]
    prep=dict(phase="P543",previous=RUN.name,a1_contract_id=A1,sources=sources,
        package={rel(f):digest(f) for f in files},inventory=dict(plan["expected"],checks=len(checks)),
        agent_draft=True,approval_required=True,training_applied=False,calibration_applied=False,
        sealed_test_used=False,applied=False,production_changed=False)
    save(HERE/"preparation.json",prep)
    save(HERE/"status.json",dict(phase="P543",state="AWAITING_REVIEW",experiment_started=False,run=None,
         preparation=digest(HERE/"preparation.json"),training_authorized=False,
         message="İki A3 kolu incelemeye hazır. Eğitim için kullanıcı kararı bekleniyor."))
    print("P543",len(sources),len(files),prep["inventory"],plan["controls"])

if __name__=="__main__":
    build()
