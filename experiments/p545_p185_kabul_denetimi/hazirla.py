"""P545 için kayıtlı konumların ve model kimliklerinin hazırlığı. Çözümleyici çağırmaz."""
from collections import Counter,defaultdict
from pathlib import Path
import ast
import json
from experiments.p543_kontrollu_a3.dosya import digest,read,save,table,require,stream

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p544_a3_katki_ayrimi"
OLD=PREV/"runs/20261223T030121696546Z"
WEB=HERE.parent/"p225_blind_paths"
W=WEB/"runs/20261210T090827704281Z"
DEV=HERE.parent/"p250_regression/runs/20261215T024930610319Z"
PIN="db9ec046855577302ac92f6f60b102666da5238297bfb754bbb8938cb306abfd"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PANELS=("DEV","P225")
FILES=("__init__.py","hazirla.py","tarama.py","incele.py","kontrol.py","rapor.py",
       "run.py","BASLAT.cmd","README.md","plan.json","konumlar.json")
OUTPUTS=("kontroller.json","p21.json","p21_makbuz.json","p185.json","p185_makbuz.json",
         "uyusmazlik_31.tsv","koruma_484.tsv","aday_eksikleri.tsv","diger_engeller.tsv",
         "gruplar.tsv","sonuclar.json","SONUC.md")


def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()


def pack(key):
    """Aynı kanonik anahtarın JSON boşluklarını birleştir. İçeriği değiştirme."""
    a=json.loads(key) if isinstance(key,str) else key
    require(isinstance(a,list) and len(a)==4 and isinstance(a[2],list),"Kanonik yol yapısı")
    return json.dumps(a,ensure_ascii=False,separators=(",",":"))


def inputs():
    pins={}
    def pin(path,sha):
        name=rel(path)
        require(pins.get(name,sha)==sha and (name in pins or digest(path)==sha),name)
        pins[name]=sha
    proof=PREV/"kosu_inceleme_makbuzu.json"
    pin(proof,PIN)
    prev=read(proof)
    require(prev["run"]==OLD.name and prev["experimental_baseline"]=="P185" and not prev["applied"],"P544")
    pin(PREV/"preparation.json",prev["preparation_sha256"])
    pin(OLD/"receipt.json",prev["receipt_sha256"])
    for group in ("outputs","additional_sources"):
        for name,h in prev[group].items():
            pin(ROOT/name,h)
    for name,h in read(OLD/"receipt.json")["outputs"].items():
        pin(OLD/name,h)
    for name in ("panel.json","reference.json"):
        f=WEB/name
        pin(f,read(WEB/"preparation.json")["inputs"][rel(f)])
    oldprep=read(PREV/"preparation.json")
    for f in ("__init__.py","dosya.py","run.py","hazirla.py"):
        p=HERE.parent/"p543_kontrollu_a3"/f
        pin(p,oldprep["sources"][rel(p)])
    ref=read(PREV/"p185_taban.json")
    for name,h in ref["component_files"].items():
        pin(ROOT/name,h)
    require(ref["components"]==read(DEV/"result.json")["models"]["P185"] and
            ref["components"]["a1"]==A1 and ref["name"]=="P185","P185 kimlikleri")
    return pins


def cases():
    # P544 adreslerini kaynaktaki dizinleriyle birleştir. Ham yazım tekil anahtar değildir.
    selected=("new_mismatch","new_match")
    bydev={(d["sentence"],int(d["token"])):d for d in table(PREV/"dev_gecis_614.tsv") if d["group"] in selected}
    byweb={(d["sentence"],int(d["start"]),int(d["end"])):d for d in table(PREV/"web_gecis_177.tsv")
           if d["group"] in selected}
    require(len(bydev)==412 and len(byweb)==103,"P544 iki panel")
    raw={}
    refs={}
    def add(panel,sid,doc,text,lo,hi,word,group,reference,expected,ids,**kw):
        code=f"{panel}/{sid}/{lo}:{hi}"
        require(code not in refs and text[lo:hi]==word and 0<=lo<hi<=len(text),code)
        require(ids and all(type(i) is int and i>=0 for i in ids),code+" kimlik dizisi")
        raw[code]=dict(address=code,panel=panel,sentence=sid,document=doc,text=text,start=lo,end=hi,raw=word)
        refs[code]=dict(group=group,gold=pack(reference),chosen=pack(expected),ids=ids,**kw)
    p21={}
    for u in stream(ROOT/"results_architecture_p21/live-dev-decisions.jsonl.gz"):
        ix=u["id"],u["token"]
        if ix in bydev:
            require(ix not in p21,"P21 adresi")
            p21[ix]=u
    require(p21.keys()==bydev.keys(),"P21 kayıt kapsamı")
    for line in stream(DEV/"paired.jsonl.gz"):
        for v in line["dev"]:
            ix=v["id"],v["token"]
            q=bydev.pop(ix,None)
            if q is None:
                continue
            b=v["P185"]
            a=p21[ix]["P21"]
            require(v["runtime_status"]=="EXACT_MORPH" and v["source_label_resolved"] and
                    v["raw"]==p21[ix]["raw"]==q["raw"] and v["gold_key"]==p21[ix]["gold_key"]==q["reference"]
                    and v["a1"]==q["A1"] and v["reachable"]==(v["a1"]=="present") and
                    not a["split_source_token"] and not a["accepted"] and b["route"]=="MORPH"
                    and a["selected_key"]==q["proposal"]==b["key"] and b["reason"]==q["P185_reason"] and
                    q["P21"]=="bpe" and q["P185"]==b["state"] and
                    (q["group"]=="new_match")==(b["key"]==v["gold_key"]),str(ix)+" DEV")
            add("DEV",v["id"],v["document"],line["text"],v["start"],v["end"],v["raw"],q["group"],
                v["gold_key"],b["key"],b["ids"],token=v["token"],a1=v["a1"],reason=b["reason"],
                old_choice=pack(a["selected_key"]),gold_ids=None)
    docs={v["sentence"]:v for v in read(WEB/"panel.json")}
    reference=read(WEB/"reference.json")
    require(len(docs)==512 and docs.keys()==reference.keys(),"P225 belgeleri")
    with (W/"pairs.jsonl").open(encoding="utf8") as fp:
        for v in map(json.loads,fp):
            ix=v["sentence"],v["start"],v["end"]
            q=byweb.pop(ix,None)
            if q is None:
                continue
            sid,lo,hi=ix
            d=docs[sid]
            base=[t for t in reference[sid] if t["start"]==lo and t["end"]==hi]
            a,b=v["P21"],v["P185"]
            require(len(base)==1 and all(v[k]==val for k,val in base[0].items()) and v["document"]==d["document"]
                    and q["raw"]==v["raw"] and v["full_ids"] and v["reason"]=="mapped"
                    and a["route"]=="BPE" and b["route"]=="MORPH" and pack(q["reference"])==pack(v["key"])
                    and pack(q["emitted_P185"])==pack(b["key"]) and v["full_pair"]==[q["P21"],q["P185"]]
                    and v["root_pair"][1]==q["root_P185"] and
                    (q["group"]=="new_match")==(b["ids"]==v["full_ids"] and b["key"]==v["key"]),sid+" P225")
            add("P225",sid,v["document"],d["text"],lo,hi,v["raw"],q["group"],v["key"],b["key"],
                b["ids"],gold_ids=v["full_ids"],root_key=v["root_key"],root_id=v["root_id"],
                root_state=v["root_pair"][1],a1=None,reason=None,old_choice=None,token=None)
    require(not bydev and not byweb and len(raw)==515,"Eksik adres")
    check={(t["panel"],t["sentence"],t["token"] or t["span"]):t for t in table(PREV/"yeni_uyusmazlik_31.tsv")}
    require(len(check)==31,"31 adres")
    for code,t in raw.items():
        q=refs[code]
        if q["group"]!="new_mismatch":
            continue
        slot=str(q["token"]) if q["token"] is not None else str(t["start"])+".."+str(t["end"])
        old=check.pop((t["panel"],t["sentence"],slot))
        require(t["raw"]==old["raw"] and q["gold"]==pack(old["gold"]) and
                q["chosen"]==pack(old["P185"]),code+" P544 hedefi")
    require(not check,"Hedef listesi")
    return raw,refs


def design(raw,refs):
    groups={}
    for panel in PANELS:
        subset=[v for v in raw.values() if v["panel"]==panel]
        counts=Counter(refs[d["address"]]["group"] for d in subset)
        groups[panel]=dict(counts,sentences=len({v["sentence"] for v in subset}),
                           documents=len({v["document"] for v in subset}),n=len(subset))
    require(groups=={"DEV":dict(new_match=388,new_mismatch=24,sentences=332,documents=35,n=412),
                    "P225":dict(new_match=96,new_mismatch=7,sentences=90,documents=90,n=103)},"Panel dağılımı")
    prior=Counter(t["a1"] for t in refs.values() if t["group"]=="new_mismatch" and t["a1"])
    require(prior=={"present":12,"absent":12},"DEV aday arşivi")
    return dict(phase="P545",reference_run=OLD.name,a1_contract_id=A1,panels=groups,
                models=read(PREV/"p185_taban.json")["components"],historical_dev=prior,
                p21="turktokenizer.load_selected",p185="experiments.p185_plural_owner.model.tokenizer",
                development_only=True,selection="P21_BPE_to_P185_MORPH",controls=484,targets=31,
                training=False,calibration=False,threshold_search=False,production=False,sealed_test=False)


def manifest(raw):
    return [{k:v for k,v in raw[key].items() if k!="text"} for key in sorted(raw)]


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    pins=inputs()
    raw,refs=cases()
    plan=design(raw,refs)
    save(HERE/"plan.json",plan)
    save(HERE/"konumlar.json",manifest(raw))
    for f in HERE.glob("*.py"):
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    tests=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(tests and len(tests)==len(set(tests)),"Kontrol adları")
    files=[*(HERE/k for k in FILES),ROOT/"DEVAM-NOKTASI-P545.md"]
    save(HERE/"preparation.json",dict(phase="P545",a1_contract_id=A1,source_run=OLD.name,
         sources=pins,package={rel(p):digest(p) for p in files},checks=len(tests),experiment_started=False,
         training_applied=False,production_changed=False,sealed_test_used=False))
    save(HERE/"status.json",dict(phase="P545",state="READY",preparation=digest(HERE/"preparation.json"),
         experiment_started=False,run=None,training_applied=False,message="P185 kabul denetimi hazır."))
    print(len(pins),len(files),len(tests),plan["panels"])


if __name__=="__main__":
    build()
