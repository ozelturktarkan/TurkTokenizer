"""P561 hazırlığı. Yalnız sabit dosya kimlikleri ve plan şeması. Model çağrısı yok."""
import ast
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import digest,read,table,save,require

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PLAN=HERE.parent/"p560_iki_a3_ve_a2_plani"
P543=HERE.parent/"p543_kontrollu_a3"
INDEX=HERE.parent/"p558_genel_egitim_hazirligi/runs/20261223T181415162938Z"
PRIOR=HERE.parent/"p559_cogul_ve_yuklem/runs/20261223T181414508027Z"
TAG="3f7ef4622d4f18f34374518c9faf6adaac2e6ae30b84463a729b8202f53c5bba"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
ARMS=("A","B")
SCOPE="P561_A3_AB_9_3_ONLY"
FLAGS=dict(calibration_authorized=False,calibration_applied=False,gate_applied=False,
           threshold_search=False,production_changed=False,labels_changed=False,
           applied=False,bpe_applied=False,sealed_test_used=False,independent_result=False,
           automatic_selection=False)
OUTPUTS=("kontroller.json","kapsam.json","degerlendirme.tsv.gz","karsilastirma.tsv","belgeler.tsv",
         "yeni_kokler.tsv","cogul_3.tsv","degisimler.tsv","sonuclar.json","SONUC.md")+tuple(
         arm+"/"+name for arm in ARMS for name in
         ("manifest.json","weights.npy","best.json","best.npy","last.json","last.npy","adimlar.json"))

def rel(f):
    return f.resolve().relative_to(ROOT).as_posix()


def pins():
    entries={}
    def pin(f,want):
        name=rel(f)
        require(entries.get(name,want)==want and (name in entries or digest(f)==want),name)
        entries[name]=want
    pin(PLAN/"preparation.json",TAG)
    plan=read(PLAN/"preparation.json")
    require(plan["phase"]=="P560" and plan["a1_contract_id"]==A1,"P560 kimliği")
    for group in ("sources","package"):
        for name,sha in plan[group].items():
            pin(ROOT/name,sha)
    pin(P543/"preparation.json","5f547afa7b80d110806b648b1f631a8d4a65ac47c303a58e56c8a7bdb75f645c")
    old=read(P543/"preparation.json")
    for n in ("dosya.py","hazirla.py","veri.py","ozellik.py","__init__.py"):
        f=P543/n
        pin(f,old["package"][rel(f)])
    for name in ("results_architecture_p15/repaired-train.jsonl.gz",
                 "results_architecture_p21/native-trained/example-metadata.jsonl.gz",
                 "results_architecture_p17/curriculum-train-metadata.json",
                 "experiments/p417_baglam_isaretleri_archive/gozlem.py",
                 "training_controls/architecture_p17/native_train.py","typed_candidates_p21.py",
                 "context_p20.py","context_p21.py","path_ranker_p21.py","stable_p21.py",
                 "upstream/base/src/r5/lexicon.py"):
        pin(ROOT/name,old["sources"][name])
    from experiments.p543_kontrollu_a3.hazirla import SPLITS
    for f in (SPLITS,INDEX/"a3_dizin.tsv.gz",INDEX/"yardimci_576.tsv",INDEX/"korumalar.tsv",
              PRIOR/"cogul_3.tsv",ROOT/"a23/runtime.py",ROOT/"releases/p21-stable/lock.json"):
        require(rel(f) in entries,rel(f))
    return entries


def training_config(a3):
    # P560 katsayıları amaç ifadesinde saklar. Yalnız bu sabit formülü aç.
    require(a3["objective"]=="mean_natural_CE + 0.02*mean_helper_CE + 1e-6*dot(w,w)"
            and a3["paired"]==0 and "l2" not in a3 and "context_ce" not in a3,
            "P560 amaç fonksiyonu")
    return dict(a3,context_ce=0.02,l2=1e-6)


def build():
    if (HERE/"runs").exists() or (HERE/"onay.json").exists():
        # Sadece ilk amaç çağrısında kesilen, ağırlık üretmemiş hazırlık yenilenebilir.
        record=HERE/"ilk_hazirlik/kayit.json"
        require(digest(record)=="7460de5c9440b29496ad36370d7fe3832325cebafd382acce545144f7eae88e1",
                "İlk P561 arşivi")
        prior=read(record)
        failed=HERE/"runs"/prior["run"]
        require(list((HERE/"runs").iterdir())==[failed] and
                digest(HERE/"preparation.json")==prior["preparation"] and
                digest(HERE/"onay.json")==prior["approval"] and
                all(digest(record.parent/k)==v for k,v in prior["files"].items()) and
                {f.relative_to(failed).as_posix():digest(f) for f in failed.rglob("*")
                 if f.is_file()}==prior["outputs"],"Mevcut P561 hazırlığı")
    sources=pins()
    ref=read(PLAN/"plan.json")
    summary=read(PLAN/"ozet.json")
    docs=table(PLAN/"belge_rolleri.tsv")
    require(len(docs)==len({v["document"] for v in docs})==271 and summary["a1_contract_id"]==A1,"Belge planı")
    plan=dict(phase="P561",source_phase="P560",source_preparation=TAG,a1_contract_id=A1,scope=SCOPE,
              a3=training_config(ref["a3"]),stop=ref["stop"],roles=summary["roles"],evaluation=ref["evaluation"]["a3"],
              bootstrap=ref["evaluation"]["paired_bootstrap"],gate_training=False,**FLAGS)
    require(plan["stop"]["patience"]==9 and plan["stop"]["joker_patience"]==3 and
            plan["a3"]["arms"]["B"]["extra_dimensions"]==52,"P560 karşılaştırması")
    save(HERE/"plan.json",plan)
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    names=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    files.extend((HERE/"plan.json",HERE/"README.md",HERE/"BASLAT.cmd",ROOT/"DEVAM-NOKTASI-P561.md"))
    save(HERE/"preparation.json",dict(phase="P561",a1_contract_id=A1,source_preparation=TAG,
         scope=SCOPE,sources=sources,package={rel(f):digest(f) for f in files},checks=len(names),
         experiment_started=False,**FLAGS))
    print("P561 ·",len(files),"paket dosyası",len(sources),"kaynak",len(names),"sınama tanımı")
    print(digest(HERE/"preparation.json"))


if __name__=="__main__":
    build()
