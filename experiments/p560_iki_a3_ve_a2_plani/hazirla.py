"""P560. Sadece eski dizinleri sayar ve plan belgelerini sabitler. Eğitim girişi yoktur."""
from pathlib import Path
from collections import Counter,defaultdict
import csv, gzip, hashlib
from experiments.p543_kontrollu_a3.dosya import read,table,save,digest,export,require
from experiments.p558_genel_egitim_hazirligi import hazirla as h
root=h.ROOT
p8=h.HERE
p9=root/'experiments/p559_cogul_ve_yuklem'
r8=p8/'runs/20261223T181415162938Z'
r9=p9/'runs/20261223T181414508027Z'
r543=h.P543
def rel(p): return p.relative_to(root).as_posix()
def stream_tsv(name):
 with gzip.open(r8/name,'rt',encoding='utf8',newline='') as f:
  yield from csv.DictReader(f,delimiter='\t')

HERE=Path(__file__).resolve().parent
FLAGS=dict(experiment_started=False,training_applied=False,calibration_applied=False,
           threshold_search=False,training_authorized=False,calibration_authorized=False,
           production_changed=False,labels_changed=False,sealed_test_used=False,rescored=False)


def sources():
    pins={}
    def pin(f,expected=None):
        k=rel(f)
        actual=digest(f)
        require(expected is None or actual==expected,k)
        require(pins.get(k,actual)==actual,k)
        pins[k]=actual
    for p,r,tag in (
        (p8,r8,"fd80a31e152af2d941254c8a1c4e48631ba7bce28078572c38af2143c49138dc"),
        (p9,r9,"90c71a46ca4243b1d1cf640ff0fe82de712f5b8f9601d6cb2bf438b6c71cebbe"),
        (h.arch.HERE,r543,"f173076842af29f450c9507ca65e85f1d2acd33b2b78ee0f3571ea5485b47daf")):
        note=p/"kosu_inceleme_makbuzu.json"
        pin(note,tag)
        info=read(note)
        require(info["run"]==r.name,"Kaynak koşusu")
        pin(r/"receipt.json",info["receipt_sha256"])
        pin(p/"preparation.json",info["preparation_sha256"])
        for k,v in info["outputs"].items():
            pin((p if p==h.arch.HERE else root)/k,v)
        outputs=read(r/"receipt.json")["outputs"]
        for k in (outputs if p!=h.arch.HERE else ("A/manifest.json","B/manifest.json")):
            pin(r/k,outputs[k])
    old=read(p8/"preparation.json")["sources"]
    for f in (h.arch.SPLITS,h.P185,root/"a23/protocol.json",root/"a23/runtime.py",
              root/"releases/p21-stable/lock.json",root/"path_ranker_p21.py",
              h.arch.NATIVE/"training-labels.npz",h.arch.NATIVE/"matrix-split.npz",
              h.arch.AUX/"curriculum-train.npz",h.arch.AUX/"curriculum-train-labels.npz"):
        pin(f,old[rel(f)])
    for f in ("training_controls/architecture_p21/protocol.json","training_controls/architecture_p21/gate_train.py",
              "training_controls/architecture_p16/admission.py","training_controls/architecture_p17/native_train.py",
              "confidence_p21.py","confidence_p17.py","experiments/p548_dik_iki_yon/bag.py",
              "experiments/p559_cogul_ve_yuklem/bag.py","experiments/p558_genel_egitim_hazirligi/hazirla.py"):
        pin(root/f)
    return pins


def assign():
    split=read(h.arch.SPLITS)
    sents={s['id']:s for s in split['sentences']}
    
    a3=Counter();rows=Counter();examples=Counter();pool=Counter();outside=Counter()
    for w in stream_tsv('a3_dizin.tsv.gz'):
     sid=w['address'].rsplit('/',1)[0];s=sents[sid]
     require(w['role']==("excluded" if s['group']==-1 else s['role']),sid)
     doc=s['document']
     if w['draft_fit']=='1':
      require(w['role']=='ranker_fit' and w['protected']=='0',sid)
      a3[doc]+=1; rows[doc]+=int(w['row_stop'])-int(w['row_start'])
     if w['role']!='excluded' and w['protected']=='0':examples[doc]+=1
    for w in stream_tsv('a2_havuz.tsv.gz'):
     if w['stage'] in ('fit','threshold','assessment','unknown'):
      s=sents[w['address'].rsplit('/',1)[0]]
      require(s['role']==w['role'] and w['protected']=='0',w['address'])
      if w['stage']=="unknown":outside[s['document']]+=1
      else:pool[s['document']]+=1
    docs={s['document']:s['role'] for s in sents.values() if s["group"]!=-1}
    require(all(s['role']==docs[s['document']] for s in sents.values() if s['group']!=-1),"Belge rolü")
    fields=('signature','folded','old')
    aux={w["folded"]for w in table(r8/'yardimci_576.tsv') if w["draft_fit"]=="1"}
    mapping=defaultdict(set)
    block=set()
    for s in sents.values():
     for k in fields:
      mapping[(k,s[k])].add(s['document'])
     if s['folded'] in aux:block.add(s['document'])
    for owners in mapping.values():
     if len(owners)>1:block.update(owners)
    available=sorted([d for d in a3 if d not in block],key=lambda d:hashlib.sha256(('P560-v1/'+d).encode()).hexdigest())
    
    stop=set()
    for prefix,limit in (('1.',1),('3.',16)):
     stop.update([d for d in available if d.startswith(prefix)][:limit])
    require(len(stop)==17 and not stop&block,"Durdurma ayrımı")
    buckets=[0]*5
    folds={}
    for doc in sorted((d for d in docs if docs[d]=='fit'),key=lambda d:(-pool[d],d)):
     ix=min(range(5),key=lambda k:(buckets[k],k))
     folds[doc]=ix+1
     buckets[ix]+=pool[doc]
    def stage(doc):
     if doc in stop:return 'a3_stop'
     return {'ranker_fit':'a3_fit','fit':'a2_fit','threshold':'a2_threshold','assessment':'assessment'}[docs[doc]]
    records=[dict(document=d,previous=docs[d],role=stage(d),a3_examples=examples[d],a3_train_or_stop_rows=rows[d],a2_known_prepool=pool[d],a2_outside=outside[d],a2_fold=folds.get(d,''))for d in sorted(docs)]
    def sums(name):
     return {k:sum(w[k] for w in records if w['role']==name)for k in ("a3_examples","a3_train_or_stop_rows","a2_known_prepool","a2_outside")}|dict(documents=sum(w['role']==name for w in records))
    roles={k:sums(k)for k in ('a3_fit','a3_stop','a2_fit','a2_threshold','assessment')}
    require(len(docs)==271 and sum(a3.values())==184494 and sum(rows.values())==832411,"P558 dizini")
    require(all(len({folds[d] for d in D if d in folds})<=1 for D in mapping.values()),"A2 kat kesişimi")
    require(not any(v for pair in split["shared"].values() for v in pair.values()),"P436 rol ayrımı")
    require(not aux.intersection(s['folded'] for s in sents.values() if s["document"] in stop or s["group"]==1),
            "Yardımcı kesişim")
    require(all(w['draft_fit']=='0' and w['draft_calibration']=='0' for w in table(r8/'korumalar.tsv')),
            "Eski kontrol ataması")
    return records,roles,buckets


def build():
    require(not (HERE/"runs").exists() and not (HERE/"onay.json").exists(),"Yalnız plan")
    pins=sources()
    plan=read(HERE/"plan.json")
    records,roles,folds=assign()
    a,b=plan["a3"],plan["a2"]
    require(plan["kind"]=="review_only" and not any(plan[k] for k in
            ("experiment_started","training_authorized","calibration_authorized","auto_start","auto_promote")),"Plan kapsamı")
    require(sum(a["arms"]["B"]["block_widths"])==a["arms"]["B"]["extra_dimensions"]==
            a["arms"]["B"]["dimensions"]-a["arms"]["A"]["dimensions"],"Boyut")
    for role,kind in (("a3_fit","natural"),("a3_stop","validation")):
        require((roles[role]["a3_examples"],roles[role]["a3_train_or_stop_rows"])==
                (a[kind+"_examples"],a[kind+"_rows"]),role)
    helpers=table(r8/"yardimci_576.tsv")
    require(sum(int(w["draft_fit"]) for w in helpers)==a["helper_examples"] and
            sum(int(w["row_stop"])-int(w["row_start"]) for w in helpers if w["draft_fit"]=="1")==a["helper_rows"],"P17")
    for role,kind in (("a2_fit","fit"),("a2_threshold","threshold"),("assessment","assessment")):
        require(roles[role]["a2_known_prepool"]==b[kind+"_prepool"] and
                roles[role]["a2_outside"]==b["outside_labels"][kind] and roles[role]["documents"]==17,role)
    require(len(folds)==b["calibration"]["folds"] and sum(folds)==b["fit_prepool"],"A2 katları")
    prior=read(h.arch.HERE/"kosu_incelemesi.json")
    metrics={arm:read(r543/arm/"manifest.json")["metrics"] for arm in ("A","B")}
    seconds=sum(w["seconds"] for w in metrics.values())
    require(abs(seconds-prior["optimizer_seconds"])<.001,"P543 süre")
    estimate=sum(a["maxiter"]*w["seconds"]/w["iterations"] for w in metrics.values())
    export(HERE/"belge_rolleri.tsv",records)
    save(HERE/"ozet.json",dict(phase="P560",kind="plan_only",roles=roles,a2_folds=folds,
         stop_documents=[w["document"] for w in records if w["role"]=="a3_stop"],
         previous_metrics=metrics,previous_seconds=prior["elapsed_seconds"],previous_fit_seconds=seconds,
         a3_linear_extrapolation_seconds=estimate,components=read(r9/"receipt.json")["components"],
         a1_contract_id=h.A1,**FLAGS))
    files=[HERE/k for k in ("README.md","A2.md","OZELLIKLER.md","DURDURMA.md","plan.json",
                           "hazirla.py","belge_rolleri.tsv","ozet.json")]
    files.append(root/"DEVAM-NOKTASI-P560.md")
    save(HERE/"preparation.json",dict(phase="P560",source_runs=[r543.name,r8.name,r9.name],
         a1_contract_id=h.A1,sources=pins,package={rel(f):digest(f) for f in files},**FLAGS))
    save(HERE/"status.json",dict(phase="P560",state="PLAN_FOR_REVIEW",run=None,
         preparation=digest(HERE/"preparation.json"),message="Yalnız plan hazır. Eğitim ve kalibrasyon başlamadı.",**FLAGS))
    print("P560",len(pins),"kaynak",len(records),"belge",round(estimate,1),"saniye doğrusal tahmin")


if __name__=="__main__":
    build()
