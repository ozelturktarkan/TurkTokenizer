"""P448 paketini hazırla. Yalnız kayıtlı TRAIN, CALIB girdileri ve makbuzlar."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p447_eylem_basi.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p447_eylem_basi"
RUN=PREV/"runs/20261218T191319468626Z"
PIN="dad5a01fd4d5fa17890125e85ecd552e914e9ec747e7c771b81a5a679430d291"
ARCH=HERE.parent/"p288_aorist_archive"
ARCH_PIN="7ddd660e2270fe4a3f1861164cd316e425edf7e944bb58db9a23e20d7565bee4"
SPLIT="P288 · 40 TRAIN, dört ayrı CALIB ve altı gelir adı · geliştirme"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","bag.py","izler.py","kontrol.py",
       "olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
       "girdiler.json","beklentiler.json","ayri_kontrol.json")


def pinned():
    sources={}
    def pin(f,h):
        require(f.resolve().is_relative_to(ROOT) and digest(f)==h,rel(f))
        sources[rel(f)]=h
    note=PREV/"kosu_inceleme_makbuzu.json"
    pin(note,PIN)
    proof=read(note)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    rc=read(RUN/"receipt.json")
    prep=read(PREV/"preparation.json")
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P447" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==30
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P447 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P447 durumu")
    for directory,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                            (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(directory/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,LEDGER,CACHE,DELTA,CONTROLS,P416/"ortak.py",P416/"kurallar.json",
              ROOT/"typed_candidates_p21.py",ROOT/"context_p21.py",PREV/"bag.py",PREV/"hazirla.py",HERE.parent/"p443_sen_se_uzak_bas/izler.py",
              HERE.parent/"p443_sen_se_uzak_bas/preparation.json",CONTROLS.parent/"gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    pin(ARCH/"receipt.json",ARCH_PIN)
    archive=read(ARCH/"receipt.json")
    require(archive["phase"]=="P288" and archive["a1_contract_id"]==A1 and archive["archive_only"]
            and archive["source_changes"]==archive["reference_changes"]==0 and not archive["production_changed"]
            and not archive["training_applied"] and not archive["sealed_test_used"],"P288 makbuzu")
    for f in ("ciftler.jsonl","yonelme.jsonl","SONUC.md","summary.json"):
        pin(ARCH/f,archive["output_sha256"][rel(ARCH/f)])
    model=HERE.parent/"p241_right_aorist/model.py"
    pin(model,archive["source_sha256"][rel(model)])
    return sources,prep["inventory"]["cache"]


def canon(v):
    return json.dumps(v,ensure_ascii=False,separators=(",",":")) if v is not None else None


def expectations(row):
    # Sağ zaman okuması bir karşılaştırma beklentisidir. Aday listesine asla eklenmez.
    left=row["p241"]["expected"]
    require(left==row["p240_check"]["expected"]==row["p185"]["expected"],row["position"])
    if row["usage"]!="zaman":
        require(left is None,"Zaman dışı kullanım")
        return None,None
    stem,root,chain,end=left
    tail=[["TAM_AOR","-"],["AGR_3_SING","-"]]
    require(root==end=="VERB" and chain[-2:]==tail and all(t!="POLARITY_NEG" for t,_ in chain),stem)
    return canon(left),canon([stem,root,chain[:-2]+[["POLARITY_NEG","-"]]+tail,end])


def inputs():
    pairs=list(lines(ARCH/"ciftler.jsonl"))
    negatives=[r for r in lines(ARCH/"yonelme.jsonl") if r["group"]=="income"]
    require(len(pairs)==44 and len(negatives)==6,"P288 kapsamı")
    require(len({r["sid"] for r in pairs+negatives})==50,"Tekil kayıtlar")
    prior=read(PREV/"kosu_incelemesi.json")
    require(prior["phase"]=="P447" and prior["run"]==RUN.name,"Önceki inceleme")
    groups={s:dict(Counter(r["usage"] for r in pairs if r["split"]==s)) for s in ("TRAIN","CALIB")}
    require(groups==prior["next_proposal"]["splits"]=={
        "TRAIN":{"zaman":33,"tarz":5,"sıfat":2},"CALIB":{"zaman":3,"tarz":1}},"Dağılım")
    reserved=read(CONTROLS)["controls"]
    blocked=set(reserved["spelling"]+reserved["no_native_path"])
    require(len(blocked)==55 and not any(a.startswith((r["sid"]+"/",r["sid"]+"@"))
            for a in blocked for r in pairs+negatives),"Ayrı kontrol adresleri")
    ledger=defaultdict(list)
    for u in subset(LEDGER,{r["sid"] for r in pairs+negatives}):
        ledger[u["address"].split("/")[0]].append(u)
    require(len(ledger)==38,"Ana TRAIN kaynakları")
    # Kimlik ve metin dışında hiçbir bilgi bağ aramasına verilmez.
    data={}
    spec={}
    controls={}
    for i,r in enumerate(pairs+negatives,1):
        sid=r["sid"]
        addr=r["position"]
        start=r["start"]
        raw=r["raw"]
        text=r["text"]
        require(text[start:start+len(raw)]==raw and addr not in blocked,addr)
        code=f"S{i:02}"
        data[code]=text
        if i>44:
            require(raw=="gelir" and r["group"]=="income",addr)
            controls[code]=dict(sid=sid,position=addr,start=start,word=raw)
            continue
        a,b=r["pair"].split()
        right=r["p240_check"]["q"]
        require(a==raw and start==r["p240_check"]["p"]==r["p185"]["p"] and right==r["p185"]["q"]
                and text[right:right+len(b)]==b and text[start+len(a):right]
                and all(ch in " \t" for ch in text[start+len(a):right]),addr)
        require(r["p241"]["text"]==r["p240_check"]["text"]==text and
                r["p241"]["usage"]==r["usage"]==r["p240_check"]["usage"],addr)
        left_key,right_key=expectations(r)
        ref_l=canon(r["p241"]["reference"])
        ref_r=None
        original=r["p240_check"]["reference_right"]
        if r["domain"]=="ana" and r["split"]=="TRAIN":
            units=ledger[sid]
            j=int(addr.split("/")[-1])
            require(" ".join(v["raw"] for v in units)==text and units[j]["address"]==addr
                    and (units[j]["raw"],units[j+1]["raw"])==(a,b),addr)
            require(units[j]["gold_key"]==ref_l,addr)
            ref_r=units[j+1]["gold_key"]
        elif r["split"]=="CALIB":
            ref_r=canon(json.loads(original))
        else:
            require(isinstance(original,list) and r["domain"] in ("IMST","ParlaMint"),addr)
        spec[code]=dict(sid=sid,position=addr,document=r["document"],domain=r["domain"],split=r["split"],
             usage=r["usage"],pair=r["pair"],left=a,right=b,start=start,second=right,
             expected_left=left_key,expected_right=right_key,basis=r["p241"]["expected_basis"],
             source_left=ref_l,source_right=ref_r,source_right_raw=original)
    require(len(spec)==44 and len(controls)==6 and len({r["position"] for r in spec.values()})==44,
            "44 çift ve altı kontrol")
    require(not {data[k] for k,r in spec.items() if r["split"]=="TRAIN"} &
            {data[k] for k,r in spec.items() if r["split"]=="CALIB"},"Aynı metin")
    return data,dict(phase="P448",items=spec,agent_draft=True,applied=False),dict(
        phase="P448",items=controls,include_in_main=False,applied=False)


def build():
    sources,sizes=pinned()
    data,notes,controls=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in zip(("girdiler.json","beklentiler.json","ayri_kontrol.json"),(data,notes,controls)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P448.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(pairs=44,words=88,distinct_texts=len({data[k] for k in notes["items"]}),income=6,
             groups={s:dict(Counter(r["usage"] for r in notes["items"].values() if r["split"]==s))
                     for s in ("TRAIN","CALIB")},cache=sizes)
    obj=dict(phase="P448",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P448",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P448",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
