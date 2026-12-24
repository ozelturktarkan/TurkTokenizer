"""P442. Yalnız hazırlık, makbuz ve veri yapısı denetimleri."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p441_ad_zamir_ayrimi"
RUN=PREV/"runs/20261218T164107372462Z"
SCOPE=HERE.parent/"p424_train_kapsam/runs/20261217T231946693232Z/tarama.jsonl"
CONTROLS=HERE.parent/"p417_baglam_isaretleri_archive/summary.json"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
CACHE=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
PIN="ce23ff02513250a129cc8f903234c77eb209003b1eacadc9602de0f435fc79b9"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT="P441 TRAIN · beş uyuşmazlık ve beş korunan çift · geliştirme"
FILES=("__init__.py","hazirla.py","run.py","BASLAT.cmd","cozum.py","izler.py","olcum.py",
       "kontrol.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","baglam_notlari.json","girdiler.json")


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P441" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==28
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P441 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P441 durumu")
    for folder,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),
                         (RUN,rc["outputs"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(folder/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (SCOPE,LEDGER,CACHE,DELTA,CONTROLS,lock,HERE.parent/"p418_tamlayan_tamlanan/bag.py",
              HERE.parent/"p417_baglam_isaretleri_archive/gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources,prep["inventory"]["cache"]


def focus():
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["results"]==read(RUN/"result.json"),"P441 incelemesi")
    changes={tuple(a) for a in review["review_addresses"]}
    baseline=read(RUN/"odak.json")["train"]
    controls={tuple(r["addresses"]) for r in baseline if r["retained"]["form"]}
    require(len(baseline)==23 and len(changes)==len(controls)==5 and not changes & controls,"5 + 5")
    require(changes=={tuple(r["addresses"]) for r in review["endpoint_rows"]
                      if r["group"]=="active_head_difference"},"Beş sağ uç")
    pairs=changes|controls
    by_sid={a.split("/")[0]:(a,b) for a,b in pairs}
    require(len(by_sid)==10,"On ayrı cümle")
    return by_sid,changes


def subset(path,sids):
    # İmzalı P435 satırlarında ilk alan address. Yalnız on cümlenin kayıtlarını aç.
    prefixes=tuple(('{"address":"'+sid+'/').encode() for sid in sids)
    with gzip.open(path,"rb") as f:
        for line in f:
            if line.startswith(prefixes):
                yield json.loads(line)


def inputs():
    by_sid,_=focus()
    addresses=set(by_sid.values())
    base={tuple(r["addresses"]):r for r in lines(RUN/"train.jsonl") if tuple(r["addresses"]) in addresses}
    ref={r["sid"]:r for r in lines(SCOPE) if r["sid"] in by_sid}
    require(set(base)==addresses and ref.keys()==by_sid.keys(),"P424 ve P441 kapsamı")
    notes=read(HERE/"baglam_notlari.json")
    cards={r["address"]:r for r in notes["items"]}
    require(notes["agent_draft"] and not notes["applied"] and len(cards)==len(notes["items"])==10
            and set(cards)=={b for a,b in addresses},"Bağlam notları")
    controls=read(CONTROLS)["controls"]
    reserved=set(controls["spelling"]+controls["no_native_path"])
    require(len(reserved)==55,"Ayrı kontroller")
    sentences={sid:[] for sid in by_sid}
    for r in subset(LEDGER,by_sid):
        sid,n=r["address"].split("/")
        require(int(n)==len(sentences[sid]) and r["signature"]==ref[sid]["signature"],r["address"])
        # Kaynak anahtarı, durum, grup ve karşılaştırma bilgisi girdi dosyasına alınmaz.
        ok=(r["address"] not in reserved and r["alignment"]=="exact" and r["eligible"]
            and r["complete"] is True and bool(r["candidates"]))
        sentences[sid].append(dict(raw=r["raw"],slot=r["slot"],usable=ok,
                                   count=r["candidates"] if ok else None))
    result=[]
    for sid,(a,b) in sorted(by_sid.items()):
        row=base[a,b]
        seq=sentences[sid]
        i,j=[int(x.split("/")[1]) for x in (a,b)]
        card=cards[b]
        require(len(seq)==ref[sid]["tokens"] and row["signature"]==ref[sid]["signature"]
                and row["gate"]=="hypothesis" and not row["applied"]
                and [seq[n]["raw"] for n in (i,j)]==row["raw"]
                and [seq[n]["slot"] for n in (i,j)]==row["slot"]
                and all(x["usable"] for x in seq[i:j+1]) and 0<=i<j<len(seq),b)
        require(" ".join(x["raw"] for x in seq[i:j+1])==card["phrase"]
                and j<card["slot"]<len(seq) and seq[card["slot"]]["raw"]==card["word"]
                and card["case"] in ("CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL"),b)
        require(sum(e["i"]==i and e["j"]==j and e["slot"]==row["slot"]
                    for e in ref[sid]["edges"])==1,"P424 uçları")
        result.append(dict(addresses=[a,b],signature=row["signature"],i=i,j=j,tokens=seq))
    return result


def write(f,obj):
    f.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def build():
    sources,sizes=pinned()
    rows=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    data=HERE/"girdiler.json"
    if started:
        require(read(data)==rows,"Koşu girdisi değişti")
    else:
        write(data,rows)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P442.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(sentences=len(rows),tokens=sum(len(r["tokens"]) for r in rows),
             review=5,controls=5,cache=sizes)
    obj=dict(phase="P442",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P442",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P442",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
