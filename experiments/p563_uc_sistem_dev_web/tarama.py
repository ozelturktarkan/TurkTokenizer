"""Üç çalışma zamanı. Kaynak yanıtı ve kontrol üyeliği çağrılara girmez."""
import gc
import gzip
import json
from time import perf_counter
from experiments.p543_kontrollu_a3.dosya import atomic,digest,read,require,save
from .hazirla import ARMS,SETS,A1,BATCH,LAST,pack,sha

def load(arm,cfg):
    if arm=="P185":
        from experiments.p185_plural_owner.model import tokenizer
        rt=tokenizer()
    else:
        from experiments.p562_iki_a2_kalibrasyon.kalibrasyon import load_pair
        from a23.runtime import Tokenizer
        scorer,gate=load_pair(LAST,arm)
        rt=Tokenizer(scorer=scorer,gate=gate)
    require(dict(a1=rt.a1_contract_id,a3=rt.scorer.model_id,a2=rt.gate.model_id)==cfg["models"][arm]
            and rt.gate.scorer_id==rt.scorer.model_id and rt.gate.a1_contract_id==rt.scorer.a1_contract_id==A1,
            arm+" model kimliği")
    return rt

class Observe:
    """P21'in döndürdüğü adayları değiştirmeden öneri sırasını kaydeder."""
    def __init__(self,engine):
        self.engine=engine
        self.trace=[]

    def candidates(self,raw):
        record=self.engine.candidates(raw)
        paths=record["paths"]
        keys=sorted({p["key"] for p in paths})
        self.trace.append((raw,keys,record["search_complete"],sha([(p["key"],p["parts"]) for p in paths])))
        return record

def inspect_sentence(rt,text,arm,cfg,limit):
    from context_p21 import MORPH_KINDS,prepare_text
    from candidates_p21 import encode_path,encodable
    rt.analyzer.trace.clear()
    start=perf_counter()
    result=rt.analyze_sentence(text)
    elapsed=perf_counter()-start
    ids=result["input_ids"]
    require(result["raw"]==text==rt.decode(ids) and result["layers"]==cfg["models"][arm]
            and not result["production_selected"] and all(0<=v<limit for v in ids),arm+" çıktı")
    ctx=prepare_text(text)
    spans=[]
    trace=iter(rt.analyzer.trace)
    pos=0
    for u,s in zip(ctx.units,result["spans"],strict=True):
        raw=text[u.start:u.end]
        require((s["start"],s["end"],s["raw"])==(u.start,u.end,raw) and
                pos==s["id_start"] and s["input_ids"]==ids[pos:s["id_end"]],arm+" birim")
        pos=s["id_end"]
        d=s["proposal"]
        ok=s["route"]=="MORPH"
        admission=s["admission"] or {}
        require(s["route"] in ("MORPH","BPE") and bool(s["accepted_path"])==ok==bool(admission.get("accepted")),
                arm+" kabul ve çıkış")
        keys=[]
        fingerprint=done=allowed=None
        chosen=d["path"]["key"] if d else None
        physical=None
        if u.kind in MORPH_KINDS:
            observed,keys,done,fingerprint=next(trace)
            allowed=s["boundary"]["allowed"]
            require(observed==raw and (not d or (chosen in keys and d["candidate_paths"]==len(keys))),
                    arm+" kanonik aday")
            if d and encodable(d["path"],rt.codec):
                physical=list(map(int,encode_path(d["path"],rt.codec,raw)))
            if ok:
                require(done and allowed and d and d["path"]==s["accepted_path"] and physical==s["input_ids"],
                        arm+" fiziksel yol")
        else:
            require(not ok and d is None and not admission,arm+" korunmuş aralık")
        prob=admission.get("calibrated_probability")
        if arm!="P185":
            t=cfg["thresholds"][arm]
            require(ok==(prob is not None and t is not None and prob>=t) and
                    (prob is None or admission.get("threshold")==t),arm+" kayıtlı eşik")
        if not ok:
            low,high=rt.codec.ranges["bpe"]
            require(all(low<=x<high for x in s["input_ids"]),arm+" BPE kimliği")
        spans.append(dict(start=u.start,end=u.end,kind=u.kind,route=s["route"],ids=list(map(int,s["input_ids"])),
                     chosen=chosen,chosen_ids=physical,reason=s["reason"],prob=prob,risk=admission.get("risk_score"),
                     keys=keys,complete=done,boundary=allowed,physical_order=fingerprint))
    require(next(trace,None) is None and pos==len(ids),arm+" tarama sonu")
    return dict(text_sha=sha(text),tokens=len(ids),seconds=elapsed,spans=spans)

def pieces(panel,records):
    for i in range(0,len(records),BATCH):
        yield f"{panel}_{i:04d}",records[i:i+BATCH]

def marker(out,tag,arm,name,chunk):
    return dict(preparation=tag,arm=arm,batch=name,n=len(chunk),source=sha(chunk))

def verified(folder,meta):
    name=meta["batch"]
    data=folder/(name+".json.gz")
    proof=folder/(name+".sha.json")
    if not proof.exists():
        return False
    require(read(proof)==dict(meta,sha256=digest(data)),str(proof)+" ara kayıt")
    return True

def manifest(out,tag,raw,cfg):
    files={}
    for arm in ARMS:
        for panel in SETS:
            for name,chunk in pieces(panel,raw[panel]):
                folder=out/arm
                require(verified(folder,marker(out,tag,arm,name,chunk)),name)
                files[arm+"/"+name]=digest(folder/(name+".sha.json"))
    return dict(preparation=tag,models=cfg["models"],batches=files)

def scan(out,tag,raw,cfg,lock,tick):
    receipt=out/"tarama_makbuzu.json"
    if receipt.exists():
        require(read(receipt)==manifest(out,tag,raw,cfg),"Tarama makbuzu")
        tick("Üç kolun taramaları kayıtlı. Yeniden model çalıştırılmıyor.")
        return
    for arm in ARMS:
        rt=None
        folder=out/arm
        folder.mkdir(exist_ok=True)
        for panel in SETS:
            n=reused=0
            for name,chunk in pieces(panel,raw[panel]):
                meta=marker(out,tag,arm,name,chunk)
                if verified(folder,meta):
                    reused+=len(chunk)
                else:
                    if rt is None:
                        tick(arm+" · sabit seçici ve bağlı kapı yükleniyor")
                        rt=load(arm,cfg)
                        require(rt.analyzer.manifest()==lock["native_manifest"],"P21 aday sözleşmesi")
                        rt.analyzer=Observe(rt.analyzer)
                    data=[dict(sentence=w["sentence"],**inspect_sentence(rt,w["text"],arm,cfg,lock["vocabulary_size"]))
                          for w in chunk]
                    f=folder/(name+".json.gz")
                    atomic(f,gzip.compress(pack(data).encode(),compresslevel=3,mtime=0))
                    save(folder/(name+".sha.json"),dict(meta,sha256=digest(f)))
                n+=len(chunk)
                if n%100==0 or n==len(raw[panel]):
                    tick(f"{arm} · {panel} · {n}/{len(raw[panel])} cümle · {reused} kayıtlı")
        del rt
        gc.collect()
    save(receipt,manifest(out,tag,raw,cfg))

def joined(out,panel,records):
    for name,chunk in pieces(panel,records):
        data=[json.loads(gzip.decompress((out/arm/(name+".json.gz")).read_bytes())) for arm in ARMS]
        for item,*pred in zip(chunk,*data,strict=True):
            require(all(p["sentence"]==item["sentence"] and p["text_sha"]==sha(item["text"]) for p in pred),
                    name+" cümle sırası")
            for triple in zip(*(p["spans"] for p in pred),strict=True):
                for field in ("start","end","kind","keys","complete","boundary","physical_order"):
                    require(all(s[field]==triple[0][field] for s in triple),item["sentence"]+" "+field)
                emitted={}
                for span in triple:
                    key=(span["route"],span["chosen"] if span["route"]=="MORPH" else None)
                    require(emitted.setdefault(key,span["ids"])==span["ids"],"Aynı yolda farklı fiziksel çıktı")
            yield item,dict(zip(ARMS,pred,strict=True))
