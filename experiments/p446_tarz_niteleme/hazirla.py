"""P446 paket ve veri hazırlığı. Bağ araması, model veya deney çalıştırmaz."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
import json
from experiments.p445_niteleyici_ad.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines)
from experiments.p443_sen_se_uzak_bas.hazirla import subset

PREV=HERE.parent/"p445_niteleyici_ad"
RUN=PREV/"runs/20261218T175505612691Z"
PIN="621d7e86cd6ca34f011b28f18976c82891ac842fbe37c7a15a7bae8e60bebef8"
SPLIT="TRAIN · P345–348 · P354 bağ denetimi · geliştirme"
ARCHIVES={
    345:("p345_sessizce_archive","e5e862a348fe5b122968253fe3aa4e97e811bc120b23d302dd3439ab45be8e83"),
    346:("p346_sizca_archive","99dc1d3bd65b4f94c2abb8bc9582a8e01e944c9e661c823992c7cb1cd3dd6839"),
    347:("p347_ca_roles_archive","a3b3ec2924dd4e366759052e917c83640a726b0ade8b1de3b5c0e7e734f55d01"),
    348:("p348_dusmanca_alcakca_archive","d51ac9bf0f0641b660564f2704b5f81aeb2cdb12268500bcc86bff380f735703"),
    354:("p354_attachment_archive","f6651fcda072920b4835c6c48fa5687078e5bec6a621c15ff9803861eb2e1eb7")}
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P445" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==24
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P445 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P445 durumu")
    for directory,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                            (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(directory/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,LEDGER,CACHE,DELTA,CONTROLS,P416/"ortak.py",P416/"kurallar.json",
              PREV/"nitele.py",PREV/"hazirla.py",HERE.parent/"p443_sen_se_uzak_bas/izler.py",
              HERE.parent/"p443_sen_se_uzak_bas/preparation.json",CONTROLS.parent/"gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    for n,(name,h) in ARCHIVES.items():
        p=HERE.parent/name
        pin(p/"receipt.json",h)
        ref=read(p/"receipt.json")
        require(ref["phase"]=="P"+str(n) and ref["a1_contract_id"]==A1
                and not ref["sealed_test_used"] and not ref["training_applied"],name)
        for item in ("inceleme.json","onbellek.jsonl","SONUC.md"):
            pin(p/item,ref["output_sha256"][rel(p/item)])
    return sources,prep["inventory"]["cache"]


def before(sid):
    doc,n=sid.rsplit(".",1)
    return [doc+"."+str(int(n)-v) for v in range(1,4) if int(n)>=v]


def separate():
    controls=read(PREV/"ayri_kontrol.json")
    old=read(RUN/"kontroller.json")
    known={(v["code"],tuple(v["pair"])) for v in old["rows"] if v["kept"]}
    group={(r["id"],tuple(p)) for r in controls["items"] for p in r["pairs"]}
    require(known==group and len(group)==6 and not controls["include_in_main"]
            and {k for k,_ in known}=={"G07","T08","T33"},"Ayrı çiftler")
    return dict(phase="P446",source_run=RUN.name,items=controls["items"],include_in_main=False,applied=False)


def inputs():
    entries={}
    follow={}
    for num,(name,_) in ARCHIVES.items():
        folder=HERE.parent/name
        old=read(folder/"inceleme.json")
        require(old["agent_draft"] and not old["applied"],name)
        if num==354:
            follow={r["position"]:r for r in old["rows"] if r["position"] in entries}
            continue
        bank={r["raw"]:{z["key"] for z in r["record"]["paths"]}
              for r in lines(folder/"onbellek.jsonl") if r["record"]["search_complete"]}
        for r in old["rows"]:
            a=r["position"]
            require(a not in entries and {r["original_key"],r["preferred_key"]}<=bank[r["raw"]],a)
            entries[a]=(num,r)
    require(len(entries)==36 and len(follow)==3,"36 tekil konum, üç ikinci inceleme")
    sids={r["sid"] for _,r in entries.values()}
    ledger=defaultdict(list)
    for u in subset(LEDGER,sids|{p for s in sids for p in before(s)}):
        sid,i=u["address"].split("/")
        # Arşiv adresi ham sözcük dizisindedir. Bölünen noktalama P21 yuvalarını kaydırır.
        require(int(i)==len(ledger[sid]),u["address"])
        ledger[sid].append(u)
    previous={}
    for sid in sids:
        previous[sid]=[]
        for p in before(sid):
            if p not in ledger or ledger[p][0]["document"]!=ledger[sid][0]["document"]:
                break
            previous[sid].append(p)
    used=sids|{s for values in previous.values() for s in values}
    reserved=read(CONTROLS)["controls"]
    blocked=set(reserved["spelling"]+reserved["no_native_path"])
    require(len(blocked)==55 and len(sids)==33,"Cümle sayısı ve ayrı adresler")
    sentences={}
    for sid in sorted(used):
        seq=ledger[sid]
        tokens=[]
        slots=[v["slot"] for v in seq if v["slot"] is not None]
        require(slots==sorted(set(slots)),sid)
        require(len({v["signature"] for v in seq})==len({v["document"] for v in seq})==1,sid)
        for v in seq:
            state="stop"
            if v["address"] not in blocked:
                if v["alignment"]=="exact" and v["eligible"] and v["complete"] is True and v["slot"] is not None:
                    state="word"
                elif v["alignment"]=="non_morph":
                    state="number" if v["raw"].isdecimal() else "mark"
            tokens.append(dict(raw=v["raw"],state=state,count=v["candidates"] if state=="word" else None))
        sentences[sid]=tokens
    spec={}
    for n,(a,(num,r)) in enumerate(entries.items(),1):
        sid,i=r["sid"],r["token"]
        seq=ledger[sid]
        require(a==seq[i]["address"] and seq[i]["raw"]==r["raw"] and seq[i]["gold_key"]==r["original_key"]
                and r["text"]==" ".join(v["raw"] for v in seq) and sentences[sid][i]["state"]=="word",a)
        final=follow.get(a,r)
        require(final["preferred_key"]==r["preferred_key"] and final["original_key"]==r["original_key"],a)
        anchor=final["anchor"]
        other,j=anchor.split("/")
        require(other in [sid,*previous[sid]] and ledger[other][int(j)]["address"]==anchor
                and sentences[other][int(j)]["count"],anchor)
        role=json.loads(r["preferred_key"])[-1]
        if role=="ADV":
            task="local" if other==sid else "previous"
        elif role=="ADJ":
            task="predicative" if r["role"]=="nesneye yüklenen nitelik" else "noun"
        else:
            require(role=="NOUN" and "CASE_EQU" in r["preferred_key"],a)
            task="equative"
        spec[f"N{n:02}"]=dict(archive=num,revisited=a in follow,position=a,sid=sid,index=i,
                  signature=seq[i]["signature"],word=r["raw"],role=role,task=task,anchor=anchor,
                  anchor_word=ledger[other][int(j)]["raw"],expected=r["preferred_key"],source=r["original_key"])
    require(Counter(r["task"] for r in spec.values())==
            {"local":29,"previous":2,"noun":3,"predicative":1,"equative":1},"Beklentiler")
    require(len({q["signature"] for q in spec.values()})==32,"İçerik sayısı")
    data=dict(sentences=sentences,previous={k:previous[k] for k in sorted(sids)})
    return data,dict(phase="P446",items=spec,agent_draft=True,applied=False),separate()


def build():
    sources,sizes=pinned()
    data,notes,controls=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in zip(("girdiler.json","beklentiler.json","ayri_kontrol.json"),(data,notes,controls)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P446.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(positions=36,train_sentences=33,distinct_texts=32,with_context=len(data["sentences"]),
             tasks=dict(Counter(x["task"] for x in notes["items"].values())),old_pairs=6,cache=sizes)
    obj=dict(phase="P446",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P446",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P446",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
