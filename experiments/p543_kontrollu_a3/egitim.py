"""İç öğrenme kolları. Tek çalıştırma yolu onaya bağlı ana başlatıcıdır."""
import io
from .dosya import read,save,digest,atomic,require
from .hazirla import A1,HERE,PROTOCOL,ARMS
from .ozellik import identity,Scorer
from .veri import fit_inputs,augment


def models(out,tag,tick):
    from .run import require_approval
    require_approval(tag)
    import numpy as np
    import scipy
    from training_controls.architecture_p17.native_train import fit
    plan=read(HERE/"plan.json")
    require(plan["optimization"]==read(PROTOCOL)["optimization"] and
            plan["settings"]==dict(context_ce=0.02,paired=0.0),"Ortak öğrenme ayarı")
    pending=[a for a in ARMS if not (out/a/"manifest.json").exists()]
    if pending:
        tick("P21 ve P17 ortak matrisleri hazırlanıyor")
        natural,authored,ext,aux,vocab=fit_inputs(tick)
    for arm in ARMS:
        target=out/arm
        target.mkdir(exist_ok=True)
        if arm not in pending:
            Scorer(target,tag)
            tick(arm+" · tamamlanmış model doğrulandı")
            continue
        require_approval(tag)
        tick(f"{arm} · iç A3 eğitimi · sıfır başlangıç")
        if arm=="A":
            data,support,names=natural,authored,[]
        else:
            data=augment(natural,ext,vocab)
            support=augment(authored,aux,vocab)
            names=vocab
        require(data[0].shape[1]==support[0].shape[1],"Matris boyutu")
        # P21 tarifinde paired katsayısı 0. Eşli kayıp kullanılmaz.
        w,metrics=fit(data,support,None,plan["settings"],np.zeros(data[0].shape[1],dtype=np.float64),"P543-"+arm)
        require(metrics["optimizer_success"] and np.isfinite(w).all() and
                np.isfinite(metrics["final_loss"]) and metrics["final_loss"]<=metrics["initial_loss"]+1e-9,
                arm+" öğrenme başarısız "+str(metrics["optimizer_message"]))
        buf=io.BytesIO()
        np.save(buf,w,allow_pickle=False)
        atomic(target/"weights.npy",buf.getvalue())
        save(target/"vocabulary.json",names)
        manifest=dict(phase="P543",arm=arm,preparation=tag,a1_contract_id=A1,
            weights=digest(target/"weights.npy"),vocabulary=digest(target/"vocabulary.json"),
            feature_code=digest(HERE/"ozellik.py"),metrics=metrics,extra_columns=len(names),
            extra_natural_rows=len(ext) if arm=="B" else 0,extra_auxiliary_rows=len(aux) if arm=="B" else 0,
            examples=len(data[1]),rows=len(data[2]),auxiliary=len(support[1]),auxiliary_rows=len(support[2]),
            initialization="ZERO",gate_calibrated=False,production_promoted=False,
            settings=plan["settings"],optimizer=plan["optimization"],numpy=np.__version__,scipy=scipy.__version__)
        manifest["model_id"]=identity(manifest)
        save(target/"manifest.json",manifest)
        tick(f"{arm} · model kaydedildi · {metrics['iterations']} yineleme")
        del data,support,w,buf
