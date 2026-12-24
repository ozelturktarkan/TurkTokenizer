"""İki bağımsız L-BFGS-B koşusu. Yalnız kullanıcı başlatıcısının onaylı hazırlığı."""
from pathlib import Path
import io
import shutil
from time import perf_counter
import numpy as np
import scipy
from scipy.optimize import minimize
from training_controls.architecture_p17.native_train import objective
from experiments.p543_kontrollu_a3.dosya import read,save,atomic,digest,require
from .hazirla import HERE,ARMS,A1
from .ozellik import Scorer,identity
from .durdurma import update


class PlannedStop(Exception):
    pass


def parameters(opt):
    settings=dict(context_ce=opt["context_ce"],paired=opt["paired"])
    return settings,opt["l2"]


def encode(w):
    buf=io.BytesIO()
    np.save(buf,w,allow_pickle=False)
    return buf.getvalue()


def losses(batch,w):
    x,starts,good=batch
    z=np.asarray(x@w,dtype=np.float64)
    require(np.isfinite(z).all(),"Sonlu olmayan puan")
    maximum=np.maximum.reduceat(z,starts)
    lengths=np.diff(np.r_[starts,len(z)])
    sums=np.add.reduceat(np.exp(z-np.repeat(maximum,lengths)),starts)
    nll=maximum+np.log(sums)-z[good]
    require(np.isfinite(nll).all() and nll.min()>=-1e-9,"Geçersiz NLL")
    return np.maximum(nll,0.),z,maximum


def measure(natural,valid,groups,w):
    # Tek geçerli hedefi olan örneklerde ilk sıradaki en yüksek puan.
    train=float(losses(natural,w)[0].mean())
    vals,scores,best=losses(valid,w)
    starts=valid[1]
    winners=np.minimum.reduceat(np.where(scores==np.repeat(best,np.diff(np.r_[starts,len(scores)])),
                                      np.arange(len(scores)),len(scores)),starts)
    hit=int(valid[2][winners].sum())
    docs={k:float(vals[ids].mean()) for k,ids in groups.items()}
    return dict(train=train,documents=docs,macro=float(np.mean(list(docs.values()))),
                micro=float(vals.mean()),correct=hit)


def replay(folder,arm,tag,blocks,partition):
    require(folder.name==arm,"Kol")
    scorer=Scorer(folder,tag)
    meta=read(folder/"manifest.json")
    require(meta["fit_partition"]==partition and meta["files"]=={k:digest(folder/k) for k in
            ("best.npy","best.json","last.npy","last.json","adimlar.json")},"A3 kayıt özeti")
    require(meta["weights"]==digest(folder/"weights.npy")==digest(folder/"best.npy"),"En iyi ağırlık")
    docs=np.asarray(blocks["a3_stop"].docs)
    groups={d:np.flatnonzero(docs==d) for d in sorted(set(docs.tolist()))}
    steps=read(folder/"adimlar.json")
    history=[]
    rule=read(HERE/"plan.json")["stop"]
    for i,w in enumerate(steps):
        require(w["iteration"]==(i+1)*rule["validate_every"] or
                (i==len(steps)-1 and w["iteration"]<(i+1)*rule["validate_every"]),"Doğrulama aralığı")
        record={k:w[k] for k in ("iteration","calls","seconds","train","documents","macro",
                                 "micro","correct","sha256")}
        require(update(history,record,rule)==w,"9/3 geçmişi")
        history.append(w)
    best=read(folder/"best.json")
    require(best==next(v for v in reversed(history) if v["improved"]) and
            history[-1]==read(folder/"last.json") and best["sha256"]==meta["weights"] and
            history[-1]["sha256"]==digest(folder/"last.npy") and len(history)<=50,"En iyi ve son kayıt")
    require(0<meta["iterations"]==history[-1]["iteration"]<=250 and meta["calls"]<=500 and
            meta["best_iteration"]==best["iteration"] and
            (history[-1]["stop"]==meta["stop_reason"] if history[-1]["stop"] else
             meta["stop_reason"] in {"yakınsama","yineleme sınırı","çağrı sınırı"}),"Durdurma nedeni")
    state=measure(blocks["a3_fit"].for_arm(arm),blocks["a3_stop"].for_arm(arm),groups,scorer.w)
    require(all(abs(state[k]-best[k])<1e-9 for k in ("train","macro","micro","correct"))
            and all(abs(v-best["documents"][k])<1e-9 for k,v in state["documents"].items()),
            "Geri yüklenen ağırlık doğrulaması")
    return meta


def train(out,arm,blocks,partition,tag,tick,authorize):
    authorize(tag)
    require(arm in ARMS and digest(HERE/"preparation.json")==tag,"P561 A3 yetkisi")
    folder=out/arm
    folder.mkdir(exist_ok=True)
    if (folder/"manifest.json").exists():
        tick(f"{arm} · Kayıtlı model ve sayaçlar doğrulanıyor. Yeniden öğrenme yok.")
        return replay(folder,arm,tag,blocks,partition)
    if (folder/"adimlar.json").exists():
        prev=folder/"onceki"
        prev.mkdir(exist_ok=True)
        target=prev/str(len(list(prev.iterdir()))+1)
        target.mkdir()
        for f in folder.iterdir():
            if f.is_file() and f.suffix in (".npy",".json"):
                shutil.copyfile(f,target/f.name)
        tick(f"{arm} · Kesilen kolun kayıtları saklandı. Çözücü sıfırdan başlıyor.")
    plan=read(HERE/"plan.json")
    opt=plan["a3"]
    rule=plan["stop"]
    natural=blocks["a3_fit"].for_arm(arm)
    valid=blocks["a3_stop"].for_arm(arm)
    helper=blocks["helper"].for_arm(arm)
    docs=np.asarray(blocks["a3_stop"].docs)
    groups={d:np.flatnonzero(docs==d) for d in sorted(set(docs.tolist()))}
    size=opt["arms"][arm]["dimensions"]
    require(all(batch[0].shape[1]==size for batch in (natural,valid,helper)) and len(groups)==17,
            "Doğrulama boyutu")
    settings,l2=parameters(opt)
    tick(f"{arm} · {size} sütun · sıfırdan L-BFGS-B · 9/3")
    start=perf_counter()
    history=[]
    calls=iterations=0
    latest=None
    def loss(w):
        nonlocal calls
        if calls>=opt["maxfun"]:
            raise PlannedStop("çağrı sınırı")
        calls+=1
        value,grad=objective(w,natural,helper,None,settings,l2)
        require(np.isfinite(value) and np.isfinite(grad).all(),"Geçersiz gradyan veya amaç")
        return value,grad

    def validate():
        require(latest is not None and iterations>0,"Geçerli adım yok")
        require(np.isfinite(latest).all(),"Ağırlıklar geçersiz")
        record=measure(natural,valid,groups,latest)
        atomic(folder/"last.npy",encode(latest))
        record.update(iteration=iterations,calls=calls,seconds=round(perf_counter()-start,3),
                      sha256=digest(folder/"last.npy"))
        row=update(history,record,rule)
        if row["improved"]:
            atomic(folder/"best.npy",(folder/"last.npy").read_bytes())
            require(digest(folder/"best.npy")==row["sha256"],"En iyi kayıt yazımı")
            save(folder/"best.json",row)
        history.append(row)
        save(folder/"last.json",row)
        save(folder/"adimlar.json",history)
        message="yeni en iyi, kayıt doğrulandı" if row["improved"] else "ilerleme yok"
        if row["joker"] and not row["stop"]:
            message="joker izleniyor"
        if row["stop"]:
            message=" + ".join(row["reasons"])+" ile dur"
        tick(f"{arm} · yineleme {iterations} · çağrı {calls} · ölçüm {len(history)} · "
             f"öğrenme {row['train']:.6f} · belge {row['macro']:.6f} · örnek {row['micro']:.6f} · "
             f"{row['correct']}/10247 · kötüleşen {row['worse_documents']}/17 · {message} · "
             f"sabır {row['normal']}/9 · joker {row['joker']}/3 · en iyi {row['best_iteration']} · {row['seconds']:.1f} sn",
             validation=row,arm=arm)

    def callback(xk):
        nonlocal iterations,latest
        iterations+=1
        latest=np.array(xk,dtype=np.float32,copy=True)
        if iterations%rule["validate_every"]==0:
            validate()
            if history[-1]["stop"]:
                raise PlannedStop(history[-1]["stop"])

    options={k:opt[k] for k in ("maxiter","maxfun","gtol","ftol","maxcor")}
    try:
        res=minimize(loss,np.zeros(size,dtype=np.float64),jac=True,method="L-BFGS-B",
                     callback=callback,options=options)
        require(res.nit==iterations and res.nfev==calls and np.isfinite(res.fun)
                and np.isfinite(res.x).all(),"Çözücü kayıtları")
        if res.success:
            reason="yakınsama"
        elif res.status==1 and iterations>=opt["maxiter"]:
            reason="yineleme sınırı"
        elif res.status==1 and calls>=opt["maxfun"]:
            reason="çağrı sınırı"
        else:
            raise ValueError("L-BFGS-B · "+str(res.message))
        optimizer_message=str(res.message)
    except PlannedStop as stop:
        reason=optimizer_message=str(stop)
    if not history or history[-1]["iteration"]!=iterations:
        validate()
    reason=history[-1]["stop"] or reason
    best=read(folder/"best.json")
    require(best["sha256"]==digest(folder/"best.npy"),"En iyi dosya özeti")
    atomic(folder/"weights.npy",(folder/"best.npy").read_bytes())
    meta=dict(phase="P561",arm=arm,preparation=tag,a1_contract_id=A1,
              fit_partition=partition,feature_code=digest(HERE/"ozellik.py"),schema=digest(HERE/"plan.json"),
              weights=digest(folder/"weights.npy"),gate_calibrated=False,production_promoted=False,
              iterations=iterations,calls=calls,stop_reason=reason,optimizer_message=optimizer_message,
              best_iteration=best["iteration"],best_macro=best["macro"],best_micro=best["micro"],
              best_hits=best["correct"],validations=len(history),seconds=round(perf_counter()-start,3),
              optimizer=options,settings=settings,l2=l2,numpy=np.__version__,scipy=scipy.__version__,
              files={k:digest(folder/k) for k in ("best.npy","best.json","last.npy","last.json","adimlar.json")})
    meta["model_id"]=identity(meta)
    del natural,valid,helper
    save(folder/"manifest.json",meta)
    checked=replay(folder,arm,tag,blocks,partition)
    tick(f"{arm} · {reason} · en iyi {best['iteration']}. yineleme geri yüklendi ve doğrulandı")
    return checked
