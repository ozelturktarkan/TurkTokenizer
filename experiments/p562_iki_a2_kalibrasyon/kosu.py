"""Uyarlama, eşik ve değerlendirme için ayrı, doğrulanan ara kayıtlar."""
from collections import Counter
from pathlib import Path
import json
import math
import gzip
import numpy as np
import scipy
from experiments.p543_kontrollu_a3.dosya import atomic,digest,read,save,require,table
from experiments.p561_iki_a3_9_3.ozellik import Scorer
from .hazirla import A1,A3_TAG,ARMS,FILES,FLAGS,RUN,HERE,COUNTS,authorize,verify,now
from .veri import documents,frequencies,save_freq,pool,sentences,Cache,write_rows,tsv
from .kalibrasyon import fit_arm,identity,load_pair,accepted,choose,bind
from .yollar import collect,threshold,pair
from .olcum import evaluate
from .rapor import report

FIT_FILES=("siklik.json.gz","havuz.json")+tuple(a+"/"+n for a in ARMS for n in ("oof.tsv.gz","uyarlama.json"))
CUT_FILES=FIT_FILES+("fit.json",)+tuple(a+"/"+n for a in ARMS for n in ("esik.tsv.gz","model.json"))

def hashes(out,names):
    return {n:digest(out/n) for n in names}

def checkpoint(out,name,files,tag,approval,models):
    require(not (out/name).exists(),"Aşama zaten kapandı")
    authorize(tag)
    require(approval==digest(HERE/"onay.json"),"Onay kimliği")
    save(out/name,dict(phase="P562",preparation=tag,approval=approval,models=models,outputs=hashes(out,files)))

def restore(out,name,files,tag,approval):
    if not (out/name).exists():
        return None
    rec=read(out/name)
    require(rec["preparation"]==tag and rec["approval"]==approval and rec["outputs"]==hashes(out,files),
            name+" aşama kimliği")
    return rec

def check_fit(model,arm,scorer):
    require(model["scorer_id"]==scorer.model_id and model["arm"]==arm and model["a1_contract_id"]==A1
            and model["calibration"]["a"]>=1e-6 and len(model["folds"])==5,"A2 uyarlama kimliği")
    held=set()
    total=0
    for fold in model["folds"]:
        train=set(fold["model"]["fit_documents"])
        docs=set(fold["documents"])
        require(not held&docs and not train&docs and docs|train==set(model["model"]["fit_documents"]),
                "Belge dışı puan")
        held.update(docs)
        total+=fold["held"]
    require(total==model["calibration"]["n"]==model["model"]["fit_words"] and
            held==set(model["model"]["fit_documents"]),"Kat sayıları")

def fit(out,tag,approval,scorers,cfg,jobs,cache,codec,freq,tick):
    ids={a:s.model_id for a,s in scorers.items()}
    seal=restore(out,"fit.json",FIT_FILES,tag,approval)
    if seal:
        require(seal["models"]==ids,"A3 eşleri")
        tick("İki A2 uyarlaması kayıtlı. Tekrar öğrenme yok.")
        return
    for a,scorer in scorers.items():
        authorize(tag)
        folder=out/a
        folder.mkdir(exist_ok=True)
        if (folder/"uyarlama.json").exists():
            done=read(folder/"uyarlama.json")
            check_fit(done,a,scorer)
            require(done["preparation"]==tag and done["oof"]==digest(folder/"oof.tsv.gz")
                    and done["frequencies"]==digest(out/"siklik.json.gz"),"Ara kayıt")
            tick(f"{a} · tamamlanan uyarlama korunuyor")
            continue
        rows,latency=collect("fit",jobs["fit"],scorer,cache,codec,tick)
        model,oof=fit_arm(rows,freq,cfg,a,tick)
        for x,r in zip(oof,rows,strict=True):
            x.update(chosen=r["chosen"],gold=r["gold"],candidate_digest=r["key_hash"])
        write_rows(folder/"oof.tsv.gz",oof,list(oof[0]))
        model.update(preparation=tag,scorer_id=scorer.model_id,a1_contract_id=A1,seconds_propose=latency,
                     frequencies=digest(out/"siklik.json.gz"),oof=digest(folder/"oof.tsv.gz"))
        check_fit(model,a,scorer)
        save(folder/"uyarlama.json",model)
        del rows,oof
    checkpoint(out,"fit.json",FIT_FILES,tag,approval,ids)

def boundaries(out,tag,approval,scorers,cfg,jobs,cache,codec,freq,tick):
    if restore(out,"esikler.json",CUT_FILES,tag,approval):
        tick("İki eşik sabit. Yeniden arama yok.")
        return
    require(restore(out,"fit.json",FIT_FILES,tag,approval),"Önce iki uyarlama")
    ids={}
    for a,scorer in scorers.items():
        authorize(tag)
        folder=out/a
        trained=read(folder/"uyarlama.json")
        check_fit(trained,a,scorer)
        if (folder/"model.json").exists():
            m=read(folder/"model.json")
            require(m["model_id"]==identity(m) and m["preparation"]==tag and
                    m["scorer_id"]==scorer.model_id and m["threshold_rows"]==digest(folder/"esik.tsv.gz")
                    and m["fitted"]==digest(folder/"uyarlama.json"),"Eşik kimliği")
        else:
            rows,latency=collect("threshold",jobs["threshold"],scorer,cache,codec,tick)
            cut=threshold(rows,freq,trained,cfg["threshold"])
            fields=("address","document","role","raw","status","gold","chosen","eligible","reason",
                    "correct","logit","calibrated_logit","p0","p","accepted","key_hash")
            write_rows(folder/"esik.tsv.gz",({k:r[k] for k in fields} for r in rows),fields)
            m={k:trained[k] for k in ("arm","model","calibration","scorer_id","a1_contract_id","frequencies","preparation")}
            m.update(phase="P562",threshold=cut,fitted=digest(folder/"uyarlama.json"),
                     threshold_rows=digest(folder/"esik.tsv.gz"),scope="TRAIN_INNER_ONLY")
            m["model_id"]=identity(m)
            save(folder/"model.json",m)
            del rows
        ids[a]=m["model_id"]
        tick(f"{a} · eşik {m['threshold']['value']} · {m['threshold']['n']} kabul")
    require(ids["A"]!=ids["B"],"A2 özdeşliği")
    checkpoint(out,"esikler.json",CUT_FILES,tag,approval,ids)

def finish(out,tag,approval,plan,jobs,cache,codec,seen,tick):
    require(restore(out,"esikler.json",CUT_FILES,tag,approval),"İki eşik gerekli")
    models={a:read(out/a/"model.json") for a in ARMS}
    scores={}
    gates={}
    rows={}
    seconds={}
    for a in ARMS:
        scores[a],gates[a]=load_pair(out,a)
    for a,b in (("A","B"),("B","A")):
        try:
            bind(scores[b],models[a],gates[a].delegate.freq)
        except ValueError as exc:
            require("yanlış A2" in str(exc),"Çapraz bağ")
        else:
            raise ValueError("Yanlış model çifti kabul edildi")
    tick("İki eşik doğrulandı. 4.989 etiketli ve altı puan dışı iç konum")
    for a in ARMS:
        rows[a],seconds[a]=collect("assessment",jobs["assessment"],scores[a],cache,codec,tick,gates[a])
    pairs=pair(rows,seen)
    ev,bins=evaluate(rows,pairs,plan["evaluation"])
    write_rows(out/"degerlendirme.tsv.gz",pairs,list(pairs[0]))
    write_rows(out/"degisimler.tsv",[r for r in pairs if r["changed"]],list(pairs[0]))
    write_rows(out/"guven.tsv",bins,list(bins[0]))
    for f,kind in (("belgeler","documents"),("karsilastirma","metrics")):
        values=[dict(arm=a,group=k,**v) for a in ARMS for k,v in ev[kind][a].items()]
        write_rows(out/(f+".tsv"),values,list(values[0]))
    result=dict(phase="P562",preparation=tag,approval=approval,a1_contract_id=A1,
                scorers={a:s.model_id for a,s in scores.items()},models={a:g.model_id for a,g in gates.items()},
                seconds=seconds,thresholds={a:m["threshold"] for a,m in models.items()},
                calibrators={a:m["calibration"] for a,m in models.items()},evaluation=ev,
                numpy=np.__version__,scipy=scipy.__version__,calibration_applied=True,threshold_search=True,**FLAGS)
    save(out/"sonuclar.json",result)
    atomic(out/"SONUC.md",report(result))
    return result

def audit(out,tag,approval,result):
    pkg=verify(tag)
    require(digest(HERE/"onay.json")==approval and result["scorers"]==pkg["models"] and
            result["preparation"]==tag and result["approval"]==approval,"P562 kimlikleri")
    fitseal=restore(out,"fit.json",FIT_FILES,tag,approval)
    cuts=restore(out,"esikler.json",CUT_FILES,tag,approval)
    require(fitseal["models"]==result["scorers"] and cuts["models"]==result["models"],"A2 makbuzları")
    rule=read(HERE/"plan.json")["a2"]["threshold"]
    check=read(out/"kontroller.json")["checks"]
    require(len(set(check))==len(check)==pkg["checks"] and len(table(out/"guven.tsv"))==40,"Kontroller")
    pairs=list(tsv(out/"degerlendirme.tsv.gz"))
    require(len({r["address"] for r in pairs})==len(pairs)==4995 and
            [r for r in pairs if r["changed"]=="True"]==table(out/"degisimler.tsv"),"İç izler")
    require(len(table(out/"belgeler.tsv"))==34,"Belge dökümü")
    addresses={}
    for a in ARMS:
        folder=out/a
        trained=read(folder/"uyarlama.json")
        m=read(folder/"model.json")
        require(m["model_id"]==identity(m)==result["models"][a] and m["scorer_id"]==pkg["models"][a]
                and m["calibration"]==trained["calibration"]==result["calibrators"][a] and
                m["model"]==trained["model"] and m["frequencies"]==digest(out/"siklik.json.gz"),"Kapı bağı")
        oof=list(tsv(folder/"oof.tsv.gz"))
        threshold_rows=list(tsv(folder/"esik.tsv.gz"))
        for role,records in (("fit",oof),("threshold",threshold_rows),("assessment",pairs)):
            keys={r["address"] for r in records}
            require(len(keys)==len(records)==sum(COUNTS[role]) and keys==addresses.setdefault(role,keys),role)
        valid=[r for r in oof if r["logit"]]
        require(len(valid)==trained["calibration"]["n"] and all((r["eligible"]=="True" and
                bool(r["gold"]))==bool(r["logit"]) for r in oof),"Belge dışı puan kapsamı")
        for fold in trained["folds"]:
            rows=[r for r in valid if int(r["fold"])==fold["fold"]]
            require(len(rows)==fold["held"] and {r["document"] for r in rows}==set(fold["documents"]),"Kat izi")
        check=[]
        for r in threshold_rows:
            p=float(r["p"]) if r["p"] else None
            check.append(dict(role=r["role"],document=r["document"],p=p,
                              correct=None if not r["gold"] else r["chosen"]==r["gold"]))
            require(accepted(p,m["threshold"]["value"])==(r["accepted"]=="True"),r["address"])
        require(choose(check,rule)==result["thresholds"][a]==m["threshold"],"Eşik tekrarı")
        totals=Counter()
        for row in pairs:
            p=row[a+"_p"]
            ok=accepted(float(p) if p else None,m["threshold"]["value"])
            require(ok==(row[a+"_route"]=="MORPH")== (row[a+"_accepted"]=="True"),row["address"])
            # Çözülmüş hedef ve ilk seçimden, kabul kararından bağımsız say.
            if row["gold"] and row["gold"]!=row[a+"_chosen"]:
                if row["status"] in ("unique","multiple"):
                    totals["a3_mismatch"]+=1
                else:
                    totals["gap"]+=1
                    totals["gap_accept"]+=int(ok)
            if not ok:
                totals["bpe"]+=1
                if row["gold"] and row["gold"]==row[a+"_chosen"]:
                    totals["correct_rejected"]+=1
                    totals["unnecessary"]+=int(bool(p))
            else:
                totals["unknown_accept" if not row["gold"] else "correct_accept" if
                       row["gold"]==row[a+"_chosen"] else "wrong_accept"]+=1
        t=result["evaluation"]["metrics"][a]["tümü"]
        require(all(t[k]==totals[k] for k in ("bpe","correct_accept","wrong_accept","unknown_accept",
                "correct_rejected","unnecessary","gap","gap_accept","a3_mismatch")) and
                t["known"]==4989 and t["unknown"]==6 and t["gap"]==COUNTS["assessment"][1],"Kabul sayımı")
    require(len(set.union(*addresses.values()))==18225,"A2 adres kesişimi")
    require((out/"SONUC.md").read_text("utf8")==report(result),"Rapor tutarlılığı")

def execute(out,tag,approval,tick):
    tick("P21 kilidi, P560 planı, P561 en iyi kayıtları ve A2 yetkisi")
    pkg=verify(tag)
    from stable_p21 import verify_lock
    require(verify_lock()["a1_contract_id"]==A1,"P21 sözleşmesi")
    plan=read(HERE/"plan.json")
    if (out/"receipt.json").exists():
        rec=read(out/"receipt.json")
        require(rec["preparation"]==tag and rec["approval"]==approval and
                hashes(out,FILES)==rec["outputs"],"Önceki koşu")
        audit(out,tag,approval,read(out/"sonuclar.json"))
        return
    from .kontrol import tests
    from codec_p21 import Tokenizer
    passed=tests(plan["a2"])
    require(len(passed)==pkg["checks"],"Kontrol sayısı")
    save(out/"kontroller.json",dict(checks=passed))
    tick(f"{len(passed)} sınama geçti. Beş belge katı ve A3 öğrenme sıklıkları")
    scorers={a:Scorer(RUN/a,A3_TAG) for a in ARMS}
    require(all(s.model_id==pkg["models"][a] for a,s in scorers.items()),"P561 modelleri")
    docs=documents()
    freq,seen=frequencies(docs,tick)
    save_freq(out/"siklik.json.gz",freq)
    selected,total=pool(docs)
    if (out/"havuz.json").exists():
        require(read(out/"havuz.json")==total,"Havuz değişti")
    else:
        save(out/"havuz.json",total)
    jobs,surfaces=sentences(selected)
    cache=Cache(surfaces,tick)
    codec=Tokenizer()
    fit(out,tag,approval,scorers,plan["a2"],jobs,cache,codec,freq,tick)
    boundaries(out,tag,approval,scorers,plan["a2"],jobs,cache,codec,freq,tick)
    result=finish(out,tag,approval,plan,jobs,cache,codec,seen,tick)
    tick("Belge ayrımı, eşik, BPE ve kabul sayımları doğrulanıyor")
    audit(out,tag,approval,result)
    save(out/"receipt.json",dict(phase="P562",preparation=tag,approval=approval,a1_contract_id=A1,
        scorers=result["scorers"],models=result["models"],checks=len(passed),outputs=hashes(out,FILES),
        finished_utc=now(),calibration_applied=True,threshold_search=True,**FLAGS))
