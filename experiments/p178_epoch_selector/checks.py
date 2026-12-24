import tempfile
from pathlib import Path

from experiments.p176_poss_acc_refit import model,data
from experiments.p178_epoch_selector.epochs import Paths,measure,train_epochs,update_weights
from experiments.p178_epoch_selector.policy import advance
from training_controls.architecture_p21.gate_train import np


def policy_checks():
    counts = np.full((4,2),25)
    def step(history,train,val,hits):
        anchor = history[-1]["loss_anchor_epoch"] if history else 0
        summed = counts*history[anchor-1]["validation_loss"] if anchor else None
        history.append(advance(history,summed,train,counts*val,counts,np.asarray(hits)))
        return history[-1]
    h = []
    step(h,.1,1.,[20,90])   # Ratio 10; the first epoch is a valid safe checkpoint.
    step(h,.09,1.2,[21,90])
    assert step(h,.08,1.3,[22,90])["risk_streak"]==2
    assert step(h,.07,1.001,[23,90])["risk_streak"]==0
    for train,loss,acc in ((.06,1.2,24),(.05,1.21,25),(.04,1.22,26)):
        r=step(h,train,loss,[acc,90])
    assert r["stop"]=="OVERFIT_3" and r["safe_epoch"]==4 and r["best_epoch"]==7 and r["no_best"]==0
    h=[]
    step(h,1.,1.,[10,90])
    for _ in range(8):
        assert step(h,1.,1.2,[10,90])["stop"] is None
    assert step(h,1.,1.2,[11,90])["no_best"]==0
    for _ in range(9):
        r=step(h,1.,1.2,[11,90])
    assert r["stop"]=="NO_BEST_9" and not r["risk"]
    h=[]
    step(h,.5,1.,[60,65])
    # One noisy document raises the average; paired document variation vetoes a warning.
    varying=counts.astype(float)
    varying[0]*=1.5
    h1=advance(h,counts.astype(float),.45,varying,counts,np.array([58,64]))
    assert not h1["risk"] and h1["document_standard_error"]>0


def smoke():
    import json
    policy_checks()
    keys=sorted(json.dumps(["kaşık","NOUN",[[s,"-"]],"NOUN"],ensure_ascii=False,separators=(",",":"))
                for s in model.ENDINGS)
    rows=[dict(document=str(i),keys=keys,gold_key=keys[i%2],index=1,
               words=["bu","kaşığı","yıkadım"] if i%2==0 else ["yemek","kaşığı","şeker"]) for i in range(12)]
    vocab={}
    quiet=lambda *args,**kwargs: None
    tr=Paths(rows,vocab,True,quiet)
    valid_rows=[dict(r,words=r["words"]+["görülmemiş"]) for r in rows]
    width=len(vocab)
    val=Paths(valid_rows,vocab,False,quiet)
    assert len(vocab)==width
    w=np.linspace(-.25,.13,width)
    sums,_,hits=measure(val,w)
    for i,r in enumerate(valid_rows):
        scores=np.array([sum(w[vocab[f]] for fs in model.features(r["words"],1,k) for f in fs if f in vocab) for k in keys])
        j=keys.index(r["gold_key"])
        expected=np.logaddexp.reduce(scores)-scores[j]
        assert abs(sums[i,j]-expected)<1e-12
    assert sum(hits)==sum(int(x==y) for x,y in zip(np.argmax((val.x@w).reshape(-1,2),axis=1),val.gold))
    # A different number of paths per target must preserve both the denominator
    # and the per-target weight after randomly gathering rows into a batch.
    derived=sorted([*keys,*(json.dumps(["kaşık","ADJ",[["ZERO_NOUN","NOUN"],[s,"-"]],"NOUN"],
                            ensure_ascii=False,separators=(",",":")) for s in model.ENDINGS)])
    mixed=[rows[0],dict(rows[1],keys=derived)]
    vocab2={}
    matrix=Paths(mixed,vocab2,True,quiet)
    start=np.linspace(-.08,.11,len(vocab2))
    mass=np.array([1.5,.5])
    def objective(v):
        total=0.
        for r in mixed:
            scores=[sum(v[vocab2[f]] for fs in model.features(r["words"],1,k) for f in fs) for k in r["keys"]]
            side=int(model.parse(r["gold_key"])[2][-1][0]==model.POSS)
            total+=mass[side]*(np.logaddexp.reduce(scores)-scores[r["keys"].index(r["gold_key"])])
        return total/len(mixed)+.01*(v@v)
    after=start.copy()
    rate=update_weights(matrix,after,mass,epoch=1,batch_size=2)
    direction=np.sin(np.arange(len(start)))
    eps=1.e-6
    numeric=(objective(start+eps*direction)-objective(start-eps*direction))/(2*eps)
    assert np.isclose(numeric,((start-after)/rate)@direction,rtol=1e-6,atol=1e-8)
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        direct,interrupted=Path(tmp)/"one",Path(tmp)/"two"
        direct.mkdir()
        interrupted.mkdir()
        mass=np.array([1.5,.5])
        fresh,selected=train_epochs(direct,tr,val,mass,"smoke",quiet,batch_size=4)
        def interrupt(_,**row):
            if row["epoch"]==2:
                raise InterruptedError
        try:
            train_epochs(interrupted,tr,val,mass,"smoke",interrupt,batch_size=4)
        except InterruptedError:
            pass
        resumed,other=train_epochs(interrupted,tr,val,mass,"smoke",quiet,batch_size=4)
        assert np.array_equal(fresh,resumed) and selected==other
        assert data.read(direct/"epochs.json")["epochs"]==data.read(interrupted/"epochs.json")["epochs"]
        assert np.isfinite(fresh).all() and selected["epoch"]>=1
