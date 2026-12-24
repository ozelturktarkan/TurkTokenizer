import argparse
from collections import Counter
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import json
import msvcrt
from pathlib import Path
import sys
import tempfile
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json,publish_status
from experiments.p166_pair_local.run import Tee,groups,read
from experiments.p176_poss_acc_refit import model,pilot,data
from experiments.p176_poss_acc_refit.run import verify as verify_parent
from experiments.p177_document_train.fit import fit
from experiments.p177_document_train.prepare import BASE,MAT,MANIFEST,TRAIN,HOLD,CATALOG,PRIOR
from stable_p21 import ROOT,digest


def verify():
    verify_parent()
    prep=read(BASE/"preparation-receipt.json")
    for name,sha in prep["sha256"].items():
        if digest(ROOT/name)!=sha:
            raise ValueError("P177 hazırlığı değişmiş "+name)
    meta=read(MANIFEST)
    audit=read(MAT/"verification.json")
    if (audit["material"]!=meta["material_sha256"] or audit["results"]["train"]["rows"]!=meta["train_count"] or
        any(audit[k] for k in ("duplicate_windows","shared_documents","shared_sentence_hashes","protected_content_hits"))):
        raise ValueError("Teslim edilen TRAIN/BELGE ayrımı makbuzu geçersiz")
    for name,sha in meta["material_sha256"].items():
        if digest(MAT/name)!=sha:
            raise ValueError("Eğitim materyali değişmiş "+name)
    if meta["P176_model_code"]!=digest(model.BASE/"model.py") or not meta["ready"] or meta["train_count"]<=500000:
        raise ValueError("A3 kodu veya 500.000 üzeri benzersiz TRAIN koşulu karşılanmıyor")
    return meta


def generate(file,catalog):
    for doc,sid,start,skey,words,i,j,affix,source in data.records(file):
        item=catalog[words[i]]
        if item["ids"][j]!=affix or affix is None:
            raise ValueError(f"Fiziksel hedef ID uyuşmuyor {doc} {sid}")
        yield dict(words=words,index=i,keys=item["keys"],gold_key=item["keys"][j],document=doc,source=source)


def check_math():
    from experiments.p176_poss_acc_refit.checks import check
    from experiments.p177_document_train.valency import supported_context
    check()
    for words,index,expected in ((["kanun","teklifi","kesinleşince"],1,False),
                                (["maden","suyu","bulunmaktadır"],1,False),
                                (["bu","kitabı","okudu"],1,True)):
        if supported_context(words,index,model.ACC,"UD_obj_verb")!=expected:
            raise ValueError("Belirtme bağlam denetimi değişmiş")
    keys=[json.dumps(["kitap","NOUN",[[side,"-"]],"NOUN"],ensure_ascii=False,separators=(",",":"))
          for side in (model.ACC,model.POSS)]
    toy=[dict(words=["bu","kitabı","okudu"],index=1,keys=keys,gold_key=keys[0]),
         dict(words=["onun","kitabı","var"],index=1,keys=keys[::-1],gold_key=keys[1])]
    a=model.fit(toy)
    with tempfile.TemporaryDirectory(dir=BASE) as temp:
        b=fit(toy,temp,lambda *args,**kwargs:None,chunk_size=1)
        weighted=fit(toy,temp,lambda *args,**kwargs:None,chunk_size=1,class_weights={model.ACC:2.,model.POSS:1.})
    if a["weights"].keys()!=b["weights"].keys() or max(abs(v-b["weights"][k]) for k,v in a["weights"].items())>1e-9:
        raise ValueError("Bloklu eğitim P176 ile eşdeğer değil")
    repeated=model.fit([toy[0],toy[0],toy[1]])
    if max(abs(v-weighted["weights"][k]) for k,v in repeated["weights"].items())>1e-9:
        raise ValueError("Örnek ağırlıkları P176 tekrar ağırlığıyla eşdeğer değil")


def measured(rows,old,gate):
    metrics,details=pilot.measure(rows,old,gate)
    metrics["P177"]=metrics.pop("P176")
    for r in details:
        r["P177"]=r.pop("P176")
    return metrics,details


def evaluate(out,tick,meta):
    from a23.runtime import Tokenizer
    from training_controls.architecture_p21.data import Provider
    catalog=read(CATALOG)
    old=Tokenizer()
    if old.a1_contract_id!=meta["A1"]:
        raise ValueError("A1 sözleşmesi farklı")
    train_sha=meta["material_sha256"][TRAIN.name]
    prior=read(MAT/"ranker-train-prior.json")["labels"]
    present=meta["train"]["labels"]
    masses={s:(prior[s]/sum(prior.values()))/(present[s]/sum(present.values())) for s in model.ENDINGS}
    if not (out/"scorer.json").exists():
        tick("P176 A3 sıfırdan eğitiliyor",TRAIN=meta["train_count"])
        weights=fit(generate(TRAIN,catalog),out,tick,class_weights=masses)
        if weights["examples"]!=meta["train_count"]:
            raise ValueError("Eğitim örnek sayısı farklı")
        weights.update(code=meta["P176_model_code"],training_sha256=train_sha,a1_contract_id=old.a1_contract_id)
        atomic_json(out/"scorer.json",weights)
        del weights
        atomic_json(out/"A3-receipt.json",dict(sha256=digest(out/"scorer.json"),train=train_sha,prep=digest(BASE/"preparation-receipt.json")))
    receipt=read(out/"A3-receipt.json")
    if receipt!={"sha256":digest(out/"scorer.json"),"train":train_sha,"prep":digest(BASE/"preparation-receipt.json")}:
        raise ValueError("A3 ağırlıkları eğitim makbuzuyla eşleşmiyor")
    provider=Provider({})
    provider.live=old.analyzer
    scorer=model.Scorer(old.scorer,provider,out/"scorer.json")
    roles,blocked=data.partitions()
    tick("A2 fit ve eşik belgelerinde yeni A3 önerileri hazırlanıyor")
    raw,sigs=data.evaluation("calib",roles,blocked,set())
    cs={role:{data.context(r["text"])[1] for r in raw if r["document"] in roles[role]} for role in ("fit","threshold")}
    if cs["fit"]&cs["threshold"]:
        raise ValueError("CALIB grupları örtüşüyor")
    calibration=pilot.predict(raw,old,scorer)
    tick("Yeni A2 eğitimi ve ayrı belgelerde eşik seçimi")
    admission,support=pilot.calibrate(calibration,roles,old,scorer)
    admission.update(version="P177-PAIRED-A2-1",training_material_sha256=train_sha)
    atomic_json(out/"admission-model.json",admission)
    gate=model.load_gate(scorer,out/"admission-model.json")
    cal={}
    for role in ("fit","threshold"):
        cal[role],_=measured([r for r in calibration if r[0]["document"] in roles[role]],old,gate)
    t=cal["threshold"]
    if t["P177"].get("scoped_accepted_wrong",0)>support["wrong_budget"] or t["P177"]["unknown"]>t["P21"]["unknown"]:
        raise ValueError("CALIB eşik sınırı aşıldı")
    del raw,calibration
    tick("Kilitli A3 ve A2 ile yeniden kullanılan DEV ölçümü")
    raw,dev_sigs=data.evaluation("dev",roles,blocked,set())
    if sigs&dev_sigs:
        raise ValueError("CALIB ve DEV cümleleri örtüşüyor")
    dev,details=measured(pilot.predict(raw,old,scorer),old,gate)
    previous=read(PRIOR/"result.json")["dev"]
    if previous["P21"]!=dev["P21"]:
        raise ValueError("Tarihsel P21 ile aynı değerlendirme popülasyonu bekleniyor")
    # Class-specific top-1 on the same resolvable physical-ID targets for all arms.
    old_rows={(r["id"],r["unit"]):r for r in read(PRIOR/"dev-id-decisions.json")}
    by_side={}
    for row in details:
        historic=old_rows[(row["id"],row["unit"])]
        if (row["gold_key"],row["reference_suffix_id"])!=(historic["gold_key"],historic["reference_suffix_id"]):
            raise ValueError("P176 ve P177 DEV referansları farklı")
        if row["reference_suffix_id"] is None:
            continue
        side=model.parse(row["gold_key"])[2][-1][0]
        c=by_side.setdefault(side,Counter())
        c["denominator"]+=1
        for name,d in (("P21",row["P21"]),("P176",historic["P176"]),("P177",row["P177"])):
            c[name]+=d["key"]==row["gold_key"]
    atomic_json(out/"dev-id-decisions.json",details)
    tick("Belge ayrımlı dış kaynak tanısı")
    hold={}
    for row in generate(HOLD,catalog):
        key=row["gold_key"]
        side=model.parse(key)[2][-1][0]
        c=hold.setdefault(row["document"].partition(":")[0],Counter())
        c[side+"_count"]+=1
        scores=scorer.score(row["words"],row["index"],row["keys"]).total
        chosen=row["keys"][max(range(len(scores)),key=scores.__getitem__)]
        c[side+"_P177_correct"]+=int(chosen==key)
    tick("Canlı kodlama ve tarihsel kontroller")
    live=Tokenizer(scorer,gate)
    guard=pilot.diagnostic(old,live)
    for r in guard:
        r["P177"]=r.pop("P176")
    spoon=[]
    for text,side in (("Çorbaya bir yemek kaşığı nane ekledim.",model.POSS),
                      ("Bu kaşığı dün yıkadım.",model.ACC)):
        pair={}
        for arm,tokenizer in (("P21",old),("P177",live)):
            encoded=tokenizer.analyze_sentence(text)
            if tokenizer.decode(encoded["input_ids"])!=text:
                raise ValueError("Kaşık örneği kayıpsız çözülemedi")
            span,=[s for s in encoded["spans"] if s["raw"]=="kaşığı"]
            key=span["proposal"]["path"]["key"]
            emitted=span["input_ids"][-1] if span["route"]=="MORPH" else None
            pair[arm]=dict(selected=model.parse(key)[2][-1][0],route=span["route"],emitted=emitted)
        spoon.append(dict(text=text,expected=side,**pair))
    controls=groups()
    fixed=[]
    for r in controls["adj59"]+controls["noun45"]:
        if scorer.active(r["raw"]):
            raise ValueError("Korunan 104 kontrol A3 kapsamına girdi")
        # Outside the scope the scorer and gate both delegate to P21.
        fixed.append([r["id"],r["unit"],r["raw"]])
    atomic_json(out/"controls.json",dict(diagnostic=guard,outside_scope=fixed,spoon=spoon))
    tested=set()
    for row in details:
        p=row["P177"]
        category=(p["accepted"],p["strict_id"],p["key"]!=row["P21"]["key"])
        if category in tested:
            continue
        result=live.analyze_sentence(row["text"])
        span=result["spans"][row["unit"]]
        if (span["proposal"]["path"]["key"]!=p["key"] or (span["route"]=="MORPH")!=p["accepted"] or
            (p["emitted_id"] is not None and span["input_ids"][-1]!=p["emitted_id"]) or
            live.decode(result["input_ids"])!=row["text"]):
            raise ValueError("Canlı çıktı DEV ölçümüyle uyuşmuyor")
        tested.add(category)
    before,after=dev["P21"],dev["P177"]
    success=(after["accepted_ID_and_path_correct"]>before["accepted_ID_and_path_correct"]
        and all(after.get(k,0)<=before.get(k,0) for k in ("wrong","unknown","accepted_ID_mismatch")))
    return dict(verdict="ÖLÇÜT KARŞILANDI" if success else "ÖLÇÜT KARŞILANMADI",train=meta["train_count"],
                dev=dev,P176=previous["P176"],calib=cal,calibration_support=support,threshold=admission["threshold"],
                dev_top1_by_side=by_side,document_holdout=hold,guards_outside_scope=len(fixed),live_checks=len(tested),a1=old.a1_contract_id,
                a3=scorer.model_id,a2=gate.model_id,class_weights=masses,ranker_train_prior=prior,production_changed=False)


def render(r):
    lines=["# P177 · İyelik ve belirtme","",r["verdict"],"",f"A3 eğitimi {r['train']:,} benzersiz hedef kullandı.",
           "","| Yeniden kullanılan DEV | P21 | P176 | P177 |","|---|---:|---:|---:|"]
    for k,label in (("scoped","Kapsam"),("scoped_selected_correct","A3 doğru tam yol"),
                    ("accepted_ID_and_path_correct","A2 kabulü, doğru tam yol ve fiziksel ek ID"),
                    ("POSS_3_SING_accepted_ID_and_path_correct","İyelik"),
                    ("CASE_ACC_accepted_ID_and_path_correct","Belirtme"),
                    ("accepted_ID_mismatch","Yanlış fiziksel ek ID"),("wrong","Tüm yanlış kabuller"),("unknown","Belirsiz kabuller")):
        lines.append(f"| {label} | {r['dev']['P21'].get(k,0)} | {r['P176'].get(k,0)} | {r['dev']['P177'].get(k,0)} |")
    lines.extend(["",f"A2 eşiği {r['threshold']}.","",
        "| DEV · tekil fiziksel referansı olan örneklerde A3 tam yolu | Hedef | P21 doğru | P176 doğru | P177 doğru |",
        "|---|---:|---:|---:|---:|"])
    for side,c in sorted(r["dev_top1_by_side"].items()):
        lines.append(f"| {side} | {c['denominator']} | {c['P21']} | {c['P176']} | {c['P177']} |")
    lines.extend(["","| Ayrılan dış belgelerde A3 tam yol uyumu · kaynak etiketi | Hedef | P177 doğru |",
        "|---|---:|---:|"])
    for source,counts in sorted(r["document_holdout"].items()):
        for side in (model.POSS,model.ACC):
            lines.append(f"| {source} · {side} | {counts.get(side+'_count',0)} | {counts.get(side+'_P177_correct',0)} |")
    return "\n".join(lines)+"\n"


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P177 zaten çalışıyor.")
            return 2
        try:
            meta=verify()
        except Exception as exc:
            publish_status(BASE/"status.json",dict(state="FAILED",phase="preflight",error=str(exc),
                           updated_utc=datetime.now(timezone.utc).isoformat()),print)
            print("P177 hazırlık denetimi durdu.",exc,flush=True)
            return 1
        done=BASE/"LATEST_COMPLETE.txt"
        latest=BASE/"LATEST_RUN.txt"
        if done.exists():
            out=Path(done.read_text(encoding="utf8").strip())
            receipt=read(out/"receipt.json")
            if receipt["preparation"]!=digest(BASE/"preparation-receipt.json"):
                raise ValueError("Tamamlanan koşunun hazırlık makbuzu farklı")
            for name,sha in receipt["outputs"].items():
                if digest(out/name)!=sha:
                    raise ValueError("Son koşu makbuzu uyuşmuyor "+name)
            print("Tamamlanan koşu",out/"SONUC.md")
            return 0
        previous=Path(latest.read_text(encoding="utf8").strip()) if latest.exists() else None
        out=previous if previous and (previous/"A3-receipt.json").exists() else BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True,exist_ok=True)
        latest.write_text(str(out)+"\n",encoding="utf8")
        start=time.monotonic()
        print("Günlük",out/"run.log")
        with (out/"run.log").open("a",encoding="utf8") as log,redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase,state="RUNNING",**kw):
                status=dict(state=state,phase=phase,updated_utc=datetime.now(timezone.utc).isoformat(),run=str(out),
                            elapsed_seconds=round(time.monotonic()-start,2),**kw)
                for folder in (out,BASE):
                    publish_status(folder/"status.json",status,print)
                print(phase,kw or "",flush=True)
            try:
                tick("Başlıyor")
                result=evaluate(out,tick,meta)
                verify()
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",result)
                    (folder/"SONUC.md").write_text(render(result),encoding="utf8")
                names=["A3-receipt.json","scorer.json","admission-model.json","dev-id-decisions.json","controls.json","result.json","SONUC.md"]
                atomic_json(out/"receipt.json",dict(preparation=digest(BASE/"preparation-receipt.json"),outputs={n:digest(out/n) for n in names}))
                done.write_text(str(out)+"\n",encoding="utf8")
                tick(result["verdict"],"COMPLETE")
                return 0
            except (Exception,KeyboardInterrupt) as exc:
                traceback.print_exc()
                tick(str(exc) or type(exc).__name__,"FAILED")
                return 1


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    if parser.parse_args().check:
        m=verify()
        check_math()
        print("P177 hazır. TRAIN",m["train_count"],"Ayrı belge tanısı",m["holdout_count"])
    else:
        sys.exit(launch())
