"""P559 · Yalnız kaynak kimliklerini ve karşılaştırma planını sabitle."""
import ast
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require
from experiments.p558_genel_egitim_hazirligi import hazirla as h

HERE=Path(__file__).resolve().parent
ROOT,PREV,RUN,A1,rel=h.ROOT,h.HERE,h.RUN,h.A1,h.rel
TAG="14f269e3c51e1efae76a918b01bb3f262d072bb3d8fa38fda446f60f221bc919"
FLAGS=dict(h.FLAGS,rescored=True)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","inceleme_42.tsv","cogul_3.tsv",
         "yuklem_16.tsv","diger_67.tsv","koruma.tsv","sonuclar.json","SONUC.md")


def pins():
    result={}
    def bind(path,sha):
        name=rel(path)
        require(result.get(name,sha)==sha and (name in result or digest(path)==sha),name)
        result[name]=sha
    bind(PREV/"preparation.json",TAG)
    pkg=read(PREV/"preparation.json")
    for group in ("sources","package"):
        for k,v in pkg[group].items():
            bind(ROOT/k,v)
    p7=read(h.prev.HERE/"preparation.json")
    for k,v in p7["package"].items():
        bind(ROOT/k,v)
    arch=read(h.arch.HERE/"preparation.json")
    for k in ("experiments/p417_baglam_isaretleri_archive/gozlem.py","context_p20.py"):
        bind(ROOT/k,arch["sources"][k])
    for k in ("ozellik.py",):
        f=h.arch.HERE/k
        bind(f,arch["package"][rel(f)])
    require(read(h.P543/"A/manifest.json")["feature_code"]==result[rel(h.arch.HERE/"ozellik.py")],"P543 A")
    return result


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    sources=pins()
    plan=dict(phase="P559",source_run=RUN.name,preparation_558=TAG,scope="TRAIN",
        components=read(RUN/"receipt.json")["components"],training=False,calibration=False,
        observed=109,targets=42,possessed=41,plural=3,unlinked=16,expected=12,holds=4,
        frozen_controls=read(h.prev.HERE/"kosu_incelemesi.json")["replay"],
        branches=["structural","distributive_only","P543_A_restricted","distributive_then_A"],
        predicate_metrics=["position","prior_paths","prior_plus_same_base_alternative","diagnostic_only"],
        blind_inputs=["P557 candidate paths and offsets","raw context","P543 A frozen scores"],
        training_overlap="Three plural targets are ranker_fit. No independent generalization claim.",
        original_candidate_changes=False,**FLAGS)
    save(HERE/"plan.json",plan)
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(set(names))==len(names),"Kontrol adları")
    files.extend([HERE/"BASLAT.cmd",HERE/"README.md",HERE/"plan.json",ROOT/"DEVAM-NOKTASI-P559.md"])
    save(HERE/"preparation.json",dict(phase="P559",source_run=RUN.name,a1_contract_id=A1,
         package={rel(f):digest(f) for f in files},sources=sources,preparation_558=TAG,checks=len(names),
         experiment_started=False,**dict(FLAGS,rescored=False)))
    save(HERE/"status.json",dict(phase="P559",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="Önce P558 raporu, sonra P559.",**dict(FLAGS,rescored=False)))
    print("P559",len(files),"paket",len(sources),"kaynak",digest(HERE/"preparation.json"))


if __name__=="__main__":
    build()
