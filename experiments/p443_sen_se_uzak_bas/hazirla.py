"""P443. Yalnız hazırlık, makbuz ve veri yapısı denetimleri."""
from pathlib import Path
import gzip
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p442_iyelik_hal_obek"
RUN=PREV/"runs/20261218T165856715747Z"
P441=HERE.parent/"p441_ad_zamir_ayrimi/runs/20261218T164107372462Z"
P440=HERE.parent/"p440_ozel_ad_iyelik/runs/20261218T162351519193Z"
P439=HERE.parent/"p439_iyelik_kisi/runs/20261218T160529126873Z"
SCOPE=HERE.parent/"p424_train_kapsam/runs/20261217T231946693232Z/tarama.jsonl"
CONTROLS=HERE.parent/"p417_baglam_isaretleri_archive/summary.json"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
CACHE=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
PIN="5ba3c51e474f2f8d6cbfb6cf9a972cc75eca51828c3971667f9a1757ec3ec4a1"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT="P441 ve P442 TRAIN ile tasarım öbekleri · geliştirme"
FILES=("__init__.py","hazirla.py","run.py","BASLAT.cmd","bas.py","izler.py","olcum.py",
       "kontrol.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","beklentiler.json","girdiler.json")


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P442" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==30
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P442 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P442 durumu")
    for folder,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),
                         (RUN,rc["outputs"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(folder/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (SCOPE,LEDGER,CACHE,DELTA,CONTROLS,lock,ROOT/"context_p21.py",P441/"odak.json",
              P439/"tasarim.jsonl",P440/"tasarim.jsonl",P441/"tasarim.jsonl",PREV/"izler.py",
              HERE.parent/"p418_tamlayan_tamlanan/bag.py",
              HERE.parent/"p417_baglam_isaretleri_archive/gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    locked=read(lock)["files_sha256"]
    for name in ("context_p19.py","context_p20.py","context_p21.py","s06e_r4bpe.py","segmentation_s02.py"):
        pin(ROOT/name,locked[name])
    return sources,prep["inventory"]["cache"]


def subset(path,sids):
    # İmzalı P435 satırlarında ilk alan address. Yalnız istenen cümlelerin kayıtlarını aç.
    prefixes=tuple(('{"address":"'+sid+'/').encode() for sid in sids)
    with gzip.open(path,"rb") as f:
        for line in f:
            if line.startswith(prefixes):
                yield json.loads(line)


# Hedefler yalnız karşılaştırma dosyasına yazılır. Sayılar tamlayandan uzaklık.
NATURAL={
    "1.1.134/0":("N1",2,"çizdiğin","part","çiz"),
    "1.1.340/0":("N2",None,None,None,None),
    "3.110.41/4":("N3",3,"niyetin","bare","niyet"),
}
GAPS={
    "A1":("Senin yeni evini gördüm",2,"acc","ev"),
    "A2":("Senin ev adresini gördüm",2,"acc","adres"),
    "A3":("Senin kendi evini gördüm",2,"acc","ev"),
    "A4":("Senin kendi iç sesini dinledim",3,"acc","ses"),
    "A5":("Senin beni çizdiğin portre",2,"part","çiz"),
}


def inputs():
    history=read(PREV/"kosu_incelemesi.json")
    plan=history["next_proposed"]
    require(history["run"]==RUN.name and plan["source_run"]==P441.name,"P442 incelemesi")
    selected={v["addresses"][0]:v["addresses"] for v in plan["train"]}
    require(set(selected)==set(NATURAL) and {x["case"] for x in plan["designs"]}=={"G07","T08","T33"},
            "Üç doğal ve üç tasarım")
    previous={r["addresses"][0]:r for r in read(RUN/"result.json")["rows"] if r["group"]=="control"}
    require(len(previous)==5 and [r["addresses"] for r in previous.values()]==plan["controls"],"P442 kontrolleri")
    selected.update({a:v["addresses"] for a,v in previous.items()})
    old={tuple(r["addresses"]):r for r in read(P441/"odak.json")["train"]}
    sids={k.split("/")[0] for k in selected}
    scopes={r["sid"]:r for r in lines(SCOPE) if r["sid"] in sids}
    corpus={s:[] for s in sids}
    controls=read(CONTROLS)["controls"]
    reserved=set(controls["spelling"]+controls["no_native_path"])
    require(len(reserved)==55 and len(selected)==len(sids)==len(scopes)==8,"TRAIN adresleri")
    for token in subset(LEDGER,sids):
        sid,n=token["address"].split("/")
        require(len(corpus[sid])==int(n) and token["signature"]==scopes[sid]["signature"],sid)
        corpus[sid].append(token)
    rows=[]
    expectations={}
    for a,ids in selected.items():
        sid,idx=a.split("/")
        seq=corpus[sid]
        i=int(idx)
        j=int(ids[1].split("/")[1])
        base=old[tuple(ids)]
        require(len(seq)==scopes[sid]["tokens"] and seq[j]["address"]==ids[1] and
                base["signature"]==scopes[sid]["signature"] and
                [seq[m]["gold_key"] for m in (i,j)]==base["source"],ids)
        # Kesintisiz pencereyi eski başa göre kesme. Noktalama ve ayrılmış konumları geçme.
        window=[]
        for v in seq[i:]:
            if (v["address"] in reserved or v["alignment"]!="exact" or not v["eligible"]
                or v["slot"]!=seq[i]["slot"]+len(window)):
                break
            window.append(v)
        require(j-i<len(window),ids)
        if a in NATURAL:
            code,target,word,kind,lemma=NATURAL[a]
            group="natural"
            require(target is None or window[target]["raw"]==word,code)
        else:
            code="K"+str(1+list(previous).index(a))
            group,target,kind,lemma="control",j-i,"source",None
            require(previous[a]["reference"]==base["source"] and base["source"] in base["modes"]["form"],a)
        edges=[dict(offset=e["j"]-i,state=e["tk"],reasons=e["reasons"])
               for e in scopes[sid]["edges"] if e["i"]==i]
        require(any(e["offset"]==j-i and e["state"]=="hypothesis" for e in edges),ids)
        if group=="natural" and target is not None:
            require(any(e["offset"]==target and e["state"]=="blocked" for e in edges),code)
        rows.append(dict(id=code,words=[u["raw"] for u in window],saved=None,
                         sizes=[u["candidates"] for u in window]))
        expectations[code]=dict(group=group,text=" ".join(v["raw"] for v in seq),addresses=ids,
            original=j-i,old=base["modes"]["form"],target=target,kind=kind,lemma=lemma,
            source=base["source"],p424=edges,signature=base["signature"],
            target_source=[seq[i]["gold_key"],window[target]["gold_key"]] if target is not None else None)
    archive={r["case"]:r for r in lines(P441/"tasarim.jsonl")}
    saved={r["case"]:r for r in lines(P439/"tasarim.jsonl") if r["case"] in ("G07","G33")}
    saved.update({r["id"]:r for r in lines(P440/"tasarim.jsonl") if r["id"] in ("T08","T33")})
    for code in ("G07","T08","T33","G33"):
        record=saved[code]
        require(record["aligned"],code)
        units=record["units"]
        words=[u["raw"] for u in units]
        keys=[u.get("keys",u.get("candidate_keys")) for u in units]
        require(all(u.get("complete",u.get("search_complete")) is True for u in units),code)
        edge,=archive[code]["edges"]
        offset=edge["slot"][1]
        require(edge["slot"][0]==0 and all(l in keys[0] and h in keys[offset]
                for l,h in edge["modes"]["form"]),code)
        rows.append(dict(id=code,words=words,saved=keys,sizes=list(map(len,keys))))
        adjacent=code=="G33"
        expectations[code]=dict(group="adjacent" if adjacent else "risk",text=archive[code]["text"],
            original=offset,old=edge["modes"]["form"],target=1 if adjacent else None,
            kind="acc" if adjacent else None,lemma="ev" if adjacent else None,
            source=None,target_source=None)
    for code,(text,target,kind,lemma) in GAPS.items():
        rows.append(dict(id=code,words=text.split(),saved=None,sizes=None))
        expectations[code]=dict(group="gap",text=text,original=None,old=[],target=target,
                                kind=kind,lemma=lemma,source=None,target_source=None)
    require(len(rows)==len(expectations)==17,"Kapsam")
    for spec in expectations.values():
        if spec["group"] in ("natural","risk"):
            require(len(spec["old"])==2 and all(json.loads(k)[:2]==["se","NOUN"]
                    for k,h in spec["old"]),"P441 ad rakipleri")
    return rows,dict(phase="P443",applied=False,agent_draft=True,items=expectations)


def write(f,obj):
    f.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def build():
    sources,sizes=pinned()
    rows,expectations=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    data=HERE/"girdiler.json"
    notes=HERE/"beklentiler.json"
    if started:
        require(read(notes)==expectations and read(data)==rows,"Koşu girdisi değişti")
    else:
        write(data,rows)
        write(notes,expectations)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P443.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(cases=len(rows),natural=3,risks=3,prior_controls=5,adjacent_design=1,
             spaced_design=5,cache=sizes)
    obj=dict(phase="P443",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P443",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P443",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
