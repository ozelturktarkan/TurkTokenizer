"""P445. Yalnız hazırlık, makbuz ve veri yapısı denetimleri."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
PREV=HERE.parent/"p444_rakip_tamlayan"
RUN=PREV/"runs/20261218T173212437616Z"
P416=HERE.parent/"p416_ortak_morfolojik_kurallar_archive"
CONTROLS=HERE.parent/"p417_baglam_isaretleri_archive/summary.json"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
CACHE=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
PIN="caa3d4253c03d59abd7f4df356076dee96bf4904f1568b57ff0a17a4c3cd13cd"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT="Ana TRAIN · P348, P361, P362 ve ayrı tasarımlar · geliştirme"
ARCHIVES={
    348:("p348_dusmanca_alcakca_archive","d51ac9bf0f0641b660564f2704b5f81aeb2cdb12268500bcc86bff380f735703"),
    361:("p361_olusacak_archive","5e04011f87a0ce49034e50face2fa6ceafad5ddb05ad4a0d881ca97521e3b859"),
    362:("p362_artacak_archive","07765046e74e844f1e6869ec207d58fdd5758d84ef79e6959cf9d6140428e7b8"),
}
FILES=("__init__.py","hazirla.py","run.py","BASLAT.cmd","nitele.py","izler.py","olcum.py",
       "kontrol.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","beklentiler.json","girdiler.json",
       "ayri_kontrol.json")


def require(ok,msg):
    if not ok:
        raise ValueError(str(msg))


def rel(f):
    return f.relative_to(ROOT).as_posix()


def read(f):
    return json.loads(f.read_text(encoding="utf-8-sig"))


def lines(f):
    opener=gzip.open if f.suffix==".gz" else open
    with opener(f,"rt",encoding="utf8") as stream:
        for line in stream:
            yield json.loads(line)


def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P444" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==26
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P444 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P444 durumu")
    for folder,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),
                         (RUN,rc["outputs"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(folder/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (LEDGER,CACHE,DELTA,CONTROLS,lock,ROOT/"context_p21.py",
              P416/"ortak.py",P416/"kurallar.json",P416/"kontrol_yazim.json",
              P416/"kontrol_aday_eksigi.json",CONTROLS.parent/"gozlem.py",
              HERE.parent/"p443_sen_se_uzak_bas/izler.py",HERE.parent/"p443_sen_se_uzak_bas/hazirla.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    for number,(name,h) in ARCHIVES.items():
        folder=HERE.parent/name
        pin(folder/"receipt.json",h)
        ref=read(folder/"receipt.json")
        require(ref["phase"]=="P"+str(number) and ref["a1_contract_id"]==A1
                and not ref["sealed_test_used"] and not ref["training_applied"],name)
        for item in ("inceleme.json","desenler.json","onbellek.jsonl","SONUC.md"):
            pin(folder/item,ref["output_sha256"][rel(folder/item)])
    return sources,prep["inventory"]["cache"]


# Yeni karşılaştırmalar yalnız eski yazımlardan kurulur. Beklentiler ayrı dosyada.
DESIGNS=(
    ("alçakça bir cevap verdim",0,2,"alçak","CONV_CASINA","ADJ"),
    ("hareketi düşmanca tekrarladı",1,None,"düşman","DERIV_MANNER_CA","ADV"),
    ("artacak fiyatlar",0,1,"art","PART_FUT","ADJ"),
    ("fiyatlar artacak",1,None,"art","TAM_FUT","VERB"),
    ("ciro oluşacak mı",1,None,"oluş","TAM_FUT","VERB"),
    ("oluşacak bir ciro",0,2,"oluş","PART_FUT","ADJ"),
)


def separate():
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]["modes"]["context"]["rivals"]==6,"P444 incelemesi")
    active=[v for v in review["tracked"] if v["active"]]
    require(Counter(v["code"] for v in active)=={"G07":2,"T08":2,"T33":2},"Üç metin")
    old={r["id"]:r for r in lines(RUN/"izler.jsonl")}
    result=[]
    for code in ("G07","T08","T33"):
        row=old[code]
        pairs=[v["pair"] for v in active if v["code"]==code]
        require(len(set(map(tuple,pairs)))==2 and row["aligned"],code)
        for pair in pairs:
            i,j,l,h=pair
            require(pair in row["trace"]["modes"]["context"] and l in row["units"][i]["keys"]
                    and h in row["units"][j]["keys"] and json.loads(l)[:2]==["se","NOUN"],code)
        result.append(dict(id=code,words=row["words"],units=row["units"],pairs=pairs))
    return dict(phase="P445",source_run=RUN.name,items=result,include_in_main=False,applied=False)


def inputs():
    from experiments.p443_sen_se_uzak_bas.hazirla import subset
    source={}
    cached={}
    for number,(name,_) in ARCHIVES.items():
        p=HERE.parent/name
        archive=read(p/"inceleme.json")
        require(not archive["applied"] and archive["agent_draft"],number)
        targets=read(p/"desenler.json")[0]["positions"]
        require([r["position"] for r in archive["rows"]]==targets,number)
        for v in archive["rows"]:
            source[v["sid"]]=(number,v)
        for entry in lines(p/"onbellek.jsonl"):
            u=entry["record"]
            keys=sorted({a["key"] for a in u["paths"]})
            if u["search_complete"]:
                require(cached.setdefault(entry["raw"],keys)==keys,entry["raw"])
    require(len(source)==10,"On doğal cümle")
    by={s:[] for s in source}
    for unit in subset(LEDGER,source):
        sid,idx=unit["address"].split("/")
        require(int(idx)==len(by[sid]) and unit["slot"]==int(idx),unit["address"])
        by[sid].append(unit)
    reserved=read(CONTROLS)["controls"]
    blocked=set(reserved["spelling"]+reserved["no_native_path"])
    require(len(blocked)==55,"Ayrı konumlar")
    inputs=[]
    spec={}
    for n,(sid,(number,r)) in enumerate(source.items(),1):
        code=f"N{n:02}"
        seq=by[sid]
        i=r["token"]
        require(r["text"]==" ".join(t["raw"] for t in seq) and len({t["signature"] for t in seq})==1
                and seq[i]["address"]==r["position"] and seq[i]["raw"]==r["raw"]
                and r["original_key"]==seq[i]["gold_key"] and r["position"] not in blocked
                and all(k in cached[r["raw"]] for k in (r["preferred_key"],r["original_key"])),code)
        tokens=[]
        for v in seq:
            word=v["raw"]
            state="stop"
            if v["address"] not in blocked:
                if v["alignment"]=="exact" and v["eligible"] and v["complete"] is True:
                    state="word"
                elif v["alignment"]=="non_morph":
                    state="number" if word.isdecimal() else "mark"
            tokens.append(dict(raw=word,state=state,count=v["candidates"] if state=="word" else None))
        require(tokens[i]["state"]=="word",code)
        inputs.append(dict(id=code,tokens=tokens))
        role=json.loads(r["preferred_key"])[-1]
        anchor=int(r["anchor"].split("/")[1])
        j=anchor if role=="ADJ" else None
        require(seq[anchor]["address"]==r["anchor"] and (j is None or j>i and tokens[j]["state"]=="word"),code)
        spec[code]=dict(group="train",address=r["position"],archive=number,signature=seq[i]["signature"],
                        pos=i,head=j,anchor=anchor,role=role,expected=r["preferred_key"],source=r["original_key"])
    for n,(text,i,j,root,event,role) in enumerate(DESIGNS,1):
        code=f"C{n:02}"
        words=text.split()
        require(all(cached.get(w) for w in words),code)
        def matches(k):
            stem,tag,events,last=json.loads(k)
            return stem==root and last==role and event in [a for a,b in events]
        key,=[k for k in cached[words[i]] if matches(k)]
        inputs.append(dict(id=code,tokens=[dict(raw=w,state="word",count=len(cached[w])) for w in words]))
        spec[code]=dict(group="design",address=None,archive=None,signature=None,pos=i,head=j,anchor=None,
                        role=role,expected=key,source=None)
    require(len(spec)==16 and Counter(q["role"] for q in spec.values())=={"ADJ":10,"ADV":2,"VERB":4},
            "Öbek beklentileri")
    return inputs,dict(phase="P445",items=spec,agent_draft=True,applied=False),separate()


def write(f,obj):
    f.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def build():
    sources,sizes=pinned()
    rows,expectations,controls=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    data=HERE/"girdiler.json"
    notes=HERE/"beklentiler.json"
    group=HERE/"ayri_kontrol.json"
    if started:
        require(read(group)==controls and read(notes)==expectations and read(data)==rows,"Koşu girdisi değişti")
    else:
        write(data,rows)
        write(notes,expectations)
        write(group,controls)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P445.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(cases=len(rows),train=10,design=6,old_pairs=6,control_texts=3,cache=sizes)
    obj=dict(phase="P445",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P445",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P445",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
