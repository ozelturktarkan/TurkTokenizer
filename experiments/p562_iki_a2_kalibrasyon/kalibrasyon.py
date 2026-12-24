"""İki aşamalı P21 lojistik modeli, belge dışı olasılık ve ayrı eşik."""
import gzip
import json
import math
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from a23.runtime import BoundGate
from confidence_p21 import gate_features,model_logit
from experiments.p543_kontrollu_a3.dosya import read,require,digest
from .hazirla import A1,A3_TAG,ARMS,RUN,fingerprint

def fit_layer(rows,freq,cfg,anchor=None):
    mode="baseline" if anchor is None else "anchored_evidence"
    l2=cfg["baseline_l2"] if anchor is None else cfg["residual_l2"]
    features=[gate_features(r["raw"],r["decision"],freq,mode) for r in rows]
    keys=sorted(set().union(*(x.keys() for x in features)))
    X=np.array([[x.get(k,0.) for k in keys] for x in features],dtype=np.float64)
    means=X.mean(axis=0)
    scales=X.std(axis=0)
    for k in ("bias","ev_bias"):
        if k in keys:
            means[keys.index(k)]=0.
    scales[scales<1e-8]=1.
    X=(X-means)/scales
    y=np.array([r["correct"] for r in rows],dtype=float)
    require(set(y)=={0.,1.} and np.isfinite(X).all(),mode+" sınıf veya özellik")
    offset=np.zeros(len(rows)) if anchor is None else np.array(
        [model_logit(r["raw"],r["decision"],freq,anchor) for r in rows])
    def loss(w):
        z=X@w+offset
        return (float(np.mean(np.logaddexp(0.,z)-y*z)+l2*(w@w)),
                X.T@(expit(z)-y)/len(y)+2*l2*w)
    result=minimize(loss,np.zeros(len(keys)),jac=True,method="L-BFGS-B",
                    options=dict(maxiter=cfg["maxiter_per_fit"]))
    require(result.success and np.isfinite(result.x).all() and math.isfinite(result.fun),
            mode+" · "+str(result.message))
    model=dict(mode=mode,keys=keys,weights=result.x.tolist(),means=means.tolist(),scales=scales.tolist(),
               l2=l2,fit_words=len(rows),mismatches=int(len(y)-y.sum()),loss=float(result.fun),
               iterations=int(result.nit),fit_documents=sorted({r["document"] for r in rows}))
    if anchor is not None:
        model["anchor"]=anchor
    return model

def double_fit(rows,freq,cfg):
    require(rows and all(r["role"]=="fit" and r["eligible"] and r["gold"] and
                         r["correct"] is not None for r in rows),"A2 uyarlama alanı")
    return fit_layer(rows,freq,cfg,fit_layer(rows,freq,cfg))

def map_loss(w,z,y):
    a,b=w
    t=a*z+b
    res=expit(t)-y
    return (float(np.mean(np.logaddexp(0.,t)-y*t)+.001*((a-1)**2+b*b)),
            np.array([np.mean(res*z)+.002*(a-1),np.mean(res)+.002*b]))

def calibrate(rows,cfg):
    z=np.array([r["logit"] for r in rows],dtype=float)
    y=np.array([r["correct"] for r in rows],dtype=float)
    require(set(y)=={0.,1.} and np.isfinite(z).all(),"Kat puanları")
    result=minimize(map_loss,np.array(cfg["initial"],dtype=float),args=(z,y),jac=True,
                    method="L-BFGS-B",bounds=[(cfg["a_min"],None),(None,None)],
                    options=dict(maxiter=cfg["maxiter"]))
    require(result.success and np.isfinite(result.x).all() and math.isfinite(result.fun)
            and result.x[0]>=cfg["a_min"],"Kalibrasyon · "+str(result.message))
    return dict(a=float(result.x[0]),b=float(result.x[1]),iterations=int(result.nit),
                n=len(y),loss=float(result.fun),l2=.001)

def probabilities(z,cal):
    t=cal["a"]*z+cal["b"]
    require(math.isfinite(z) and math.isfinite(t) and cal["a"]>0,"A2 puanı")
    return float(expit(z)),float(expit(t)),t

def fit_arm(all_rows,freq,cfg,arm,tick):
    rows=[r for r in all_rows if r["eligible"] and r["gold"] is not None]
    require(all(r["role"]=="fit" for r in all_rows),"Uyarlama rolü")
    folds=[]
    scores={}
    count=cfg["calibration"]["folds"]
    for tail in range(1,count+1):
        train=[r for r in rows if r["fold"]!=tail]
        hold=[r for r in rows if r["fold"]==tail]
        docs=sorted({r["document"] for r in hold})
        require(hold and not set(docs)&{r["document"] for r in train},"Belge sızıntısı")
        tick(f"{arm} · kat {tail}/{count} · {len(train)} öğrenme · {len(hold)} belge dışı puan")
        m=double_fit(train,freq,cfg)
        folds.append(dict(fold=tail,documents=docs,held=len(hold),model=m))
        for r in hold:
            addr=r["address"]
            require(addr not in scores,addr+" yinelenen puan")
            scores[addr]=float(model_logit(r["raw"],r["decision"],freq,m))
    require(len(scores)==len(rows) and scores.keys()=={r["address"] for r in rows},"Eksik kat puanı")
    oof=[]
    for r in all_rows:
        record={k:r[k] for k in ("address","document","fold","raw","status","eligible","reason","correct")}
        record["logit"]=scores.get(r["address"])
        oof.append(record)
    cal=calibrate([r for r in oof if r["logit"] is not None],cfg["calibration"])
    tick(f"{arm} · kalibratör sabitlendi · {len(rows)} geçerli konumla son A2 uyarlaması")
    return dict(arm=arm,folds=folds,model=double_fit(rows,freq,cfg),calibration=cal),oof

def lower(correct,n,z):
    p=correct/n
    return (p+z*z/(2*n)-z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)

def accepted(p,threshold):
    return p is not None and threshold is not None and p>=threshold

def choose(rows,rule):
    scored=sorted((r for r in rows if r["p"] is not None),key=lambda r:-r["p"])
    docs=set()
    right=wrong=unknown=0
    best=dict(value=None,n=0,documents=0,right=0,wrong=0,unknown=0,lower=None)
    for i,r in enumerate(scored,1):
        p=r["p"]
        require(0<=p<=1 and r["role"]=="threshold","Eşik alanı")
        docs.add(r["document"])
        if r["correct"] is None:
            unknown+=1
        elif r["correct"]:
            right+=1
        else:
            wrong+=1
        if i<len(scored) and scored[i]["p"]==p:
            continue
        bound=lower(right,i,rule["z"])
        if i>=rule["min_accepted"] and len(docs)>=rule["min_docs"] and bound>=rule["min_lower"]:
            cutoff=0.
            if i<len(scored):
                nxt=scored[i]["p"]
                cutoff=(p+nxt)/2
                if cutoff<=nxt:  # Bitişik kayan nokta değerleri
                    cutoff=p
            best=dict(value=cutoff,n=i,documents=len(docs),right=right,wrong=wrong,unknown=unknown,lower=bound)
    require(sum(accepted(r["p"],best["value"]) for r in scored)==best["n"],"Eşik sınırı")
    return dict(best,eligible=len(scored),pool=len(rows))

def score_row(raw,decision,freq,trained):
    z=float(model_logit(raw,decision,freq,trained["model"]))
    p0,p,t=probabilities(z,trained["calibration"])
    return dict(logit=z,calibrated_logit=t,p0=p0,p=p)

class Delegate:
    def __init__(self,freq,trained):
        self.freq,self.trained=freq,trained

    def decide(self,raw,decision,search_complete,can_encode):
        value=score_row(raw,decision,self.freq,self.trained)
        threshold=self.trained["threshold"]["value"]
        ok=accepted(value["p"],threshold)
        reason="P562_ACCEPT" if ok else "P562_NO_THRESHOLD" if threshold is None else "P562_BELOW_THRESHOLD"
        return dict(accepted=ok,reason=reason,risk_score=value["p"],calibrated_probability=value["p"],
                    threshold=threshold,**value)

def identity(model):
    return "P562:"+model["arm"]+":"+fingerprint({k:v for k,v in model.items() if k!="model_id"})

def bind(scorer,model,freq):
    require(model["arm"] in ARMS and scorer.model_id==model["scorer_id"] and
            model["a1_contract_id"]==scorer.a1_contract_id==A1 and model["model_id"]==identity(model),
            "P562 yanlış A2 ve A3 çifti")
    return BoundGate(Delegate(freq,model),scorer_id=scorer.model_id,a1_contract_id=A1,model_id=model["model_id"])

def load_pair(out,arm):
    """Kararlı seçimi değiştirmeden a23.runtime.Tokenizer için bir çift döndürür."""
    from experiments.p561_iki_a3_9_3.ozellik import Scorer
    from .hazirla import HERE
    require(arm in ARMS,"A2 kolu")
    seal=read(out/"esikler.json")
    path=out/arm/"model.json"
    f=out/"siklik.json.gz"
    require(seal["preparation"]==digest(HERE/"preparation.json") and
            seal["outputs"][arm+"/model.json"]==digest(path) and
            seal["outputs"]["siklik.json.gz"]==digest(f),"A2 makbuzu")
    model=read(path)
    require(model["frequencies"]==digest(f) and model["preparation"]==seal["preparation"]
            and model["arm"]==arm and model["model_id"]==seal["models"][arm],"A2 modeli")
    scorer=Scorer(RUN/arm,A3_TAG)
    return scorer,bind(scorer,model,json.loads(gzip.decompress(f.read_bytes())))
