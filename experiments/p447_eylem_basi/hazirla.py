"""P447 paketini hazırla. Yalnız kayıtlı TRAIN girdileri ve makbuzlar."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p446_tarz_niteleme.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p446_tarz_niteleme"
RUN=PREV/"runs/20261218T184849611481Z"
PIN="19efa821ec3085695010ace472853ccab6b52c3a9a7eaa61edaf4e4ede1e0a82"
SPLIT="TRAIN · P446 ve ayrı emir / istek denetimleri · geliştirme"
# Kayıtlı yönerge, kalıp ve istek örnekleri. Beklenti yalnız karşılaştırma geçişine gider.
CHECKS=(("1.1.83",1,"TAM_IMP"),("2.1.1566",1,"TAM_IMP"),("2.1.5289",5,"TAM_IMP"),
        ("3.361.21",19,"TAM_IMP"),("1.4.222",9,"TAM_OPT"),("3.267.4",8,"TAM_OPT"))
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P446" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==30
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P446 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P446 durumu")
    for directory,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                            (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(directory/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,LEDGER,CACHE,DELTA,CONTROLS,P416/"ortak.py",P416/"kurallar.json",
              PREV/"bag.py",PREV/"hazirla.py",HERE.parent/"p443_sen_se_uzak_bas/izler.py",
              HERE.parent/"p443_sen_se_uzak_bas/preparation.json",CONTROLS.parent/"gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources,prep["inventory"]["cache"]


def inputs():
    old=read(PREV/"kosu_incelemesi.json")
    rows=read(RUN/"result.json")["rows"]
    require(old["run"]==RUN.name and old["phase"]=="P446" and not old["applied"],"İnceleme")
    focus={r["code"] for r in old["unmatched"]}
    require(focus=={"N05","N07","N21","N27","N28"},"Beş uyuşmazlık")
    source=read(PREV/"beklentiler.json")["items"]
    data={}
    seen=set()
    for x in lines(RUN/"izler.jsonl"):
        base=[]
        for t in x["traces"]:
            addr=x["units"][t["index"]]["address"]
            require(addr not in seen,addr)
            seen.add(addr)
            base.append(dict(index=t["index"],event=t["event"],context=t["modes"]["context"]))
        data[x["sid"]]=dict(units=x["units"],base=base)
    require(len(data)==33 and len(seen)==39,"P446 izleri")
    spec={}
    for r in rows:
        code=r["id"]
        q=source[code]
        state=r["modes"]["context"]
        require(r["question"]==q and q["position"] in seen and r["available"],code)
        group="special" if q["task"] in {"predicative","equative"} else ("miss" if code in focus else "keep")
        require((group=="keep")==state["correct"] and (group=="miss")==state["wrong"],code)
        spec[code]=dict(q,group=group)
    for n,r in enumerate(old["extras"],1):
        sid,j=r["address"].split("/")
        spec[f"X{n}"]=dict(sid=sid,index=int(j),position=r["address"],word=r["word"],
                            task="extra",group="extra",source=r["source_key"],expected=None,anchor=None)
    require(seen=={q["position"] for q in spec.values()} and len(spec)==39,"Ek biçimler")
    needed=set(data)|{sid for sid,_,_ in CHECKS}
    ledger=defaultdict(list)
    for u in subset(LEDGER,needed):
        sid,i=u["address"].split("/")
        require(int(i)==len(ledger[sid]),u["address"])
        ledger[sid].append(u)
    controls=read(CONTROLS)["controls"]
    blocked=set(controls["spelling"]+controls["no_native_path"])
    require(len(blocked)==55,"Ayrı adresler")
    for sid,record in data.items():
        for a,b in zip(record["units"],ledger[sid],strict=True):
            require(a["raw"]==b["raw"] and a["address"]==b["address"] and
                    (not a["keys"] or b["candidates"]==len(a["keys"]) and b["complete"]),sid)
    for code,q in spec.items():
        u=data[q["sid"]]["units"][q["index"]]
        require(u["address"]==q["position"] and u["raw"]==q["word"] and q["position"] not in blocked
                and q["source"]==ledger[q["sid"]][q["index"]]["gold_key"] and q["source"] in u["keys"]
                and (not q["expected"] or q["expected"] in u["keys"]),code)
    # İkinci grup yalnız P435'teki altı farklı TRAIN cümlesini kullanır.
    for n,(sid,j,tag) in enumerate(CHECKS,1):
        seq=ledger[sid]
        require(sid not in data and all(v["address"] not in blocked for v in seq),sid)
        tokens=[]
        for v in seq:
            word=v["alignment"]=="exact" and v["complete"] is True and v["eligible"] and v["slot"] is not None
            state="word" if word else "mark" if v["alignment"]=="non_morph" else "stop"
            tokens.append(dict(raw=v["raw"],state=state,count=v["candidates"] if word else None))
        a,b=seq[j-1:j+1]
        key=json.loads(b["gold_key"])
        require(tag in {t for t,_ in key[2]} and key[-1]=="VERB" and tokens[j-1]["count"] and tokens[j]["count"],sid)
        data[sid]=dict(tokens=tokens)
        spec[f"C{n}"]=dict(sid=sid,index=j-1,position=a["address"],word=a["raw"],task=tag,
                 group="mood",source=a["gold_key"],expected=None,anchor=b["address"],
                 anchor_word=b["raw"],head_source=b["gold_key"])
    sizes=Counter(q["group"] for q in spec.values())
    require(sizes=={"keep":29,"miss":5,"special":2,"extra":3,"mood":6},"Gruplar")
    pairs=read(PREV/"ayri_kontrol.json")
    tracked=read(RUN/"kontroller.json")["rows"]
    require(not pairs["include_in_main"] and len(tracked)==6 and
            {(r["id"],tuple(k)) for r in pairs["items"] for k in r["pairs"]}==
            {(r["code"],tuple(r["pair"])) for r in tracked if r["kept"]},"Altı ayrı çift")
    return data,dict(phase="P447",items=spec,agent_draft=True,applied=False),dict(
        phase="P447",items=pairs["items"],source_run=RUN.name,include_in_main=False,applied=False)


def build():
    sources,sizes=pinned()
    data,notes,controls=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in zip(("girdiler.json","beklentiler.json","ayri_kontrol.json"),(data,notes,controls)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P447.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(positions=36,train_sentences=33,distinct_texts=32,extra=3,mood=6,
             groups=dict(Counter(x["group"] for x in notes["items"].values())),old_pairs=6,cache=sizes)
    obj=dict(phase="P447",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P447",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P447",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
