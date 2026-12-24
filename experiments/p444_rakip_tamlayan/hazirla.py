"""P444. Yalnız hazırlık, makbuz ve veri yapısı denetimleri."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p443_sen_se_uzak_bas"
RUN=PREV/"runs/20261218T171412472617Z"
P442=HERE.parent/"p442_iyelik_hal_obek/runs/20261218T165856715747Z"
P438=HERE.parent/"p438_dal_denetimi_archive"
P416=HERE.parent/"p416_ortak_morfolojik_kurallar_archive"
P441=HERE.parent/"p441_ad_zamir_ayrimi/runs/20261218T164107372462Z"
P440=HERE.parent/"p440_ozel_ad_iyelik/runs/20261218T162351519193Z"
P439=HERE.parent/"p439_iyelik_kisi/runs/20261218T160529126873Z"
SCOPE=HERE.parent/"p424_train_kapsam/runs/20261217T231946693232Z/tarama.jsonl"
CONTROLS=HERE.parent/"p417_baglam_isaretleri_archive/summary.json"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
CACHE=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
PIN="ab4e439c63c1b4ec96fe6476863096e23b52460bbc680ded200447d652e510ad"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT="P443 regresyonları ve rakip tamlayan tasarımları · geliştirme"
FILES=("__init__.py","hazirla.py","run.py","BASLAT.cmd","bag.py","izler.py","olcum.py",
       "kontrol.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","beklentiler.json","girdiler.json",
       "sayim.py","KALAN.md","dallar.tsv","sayim.json")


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P443" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==31
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P443 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P443 durumu")
    for folder,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),
                         (RUN,rc["outputs"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(folder/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (SCOPE,LEDGER,CACHE,DELTA,CONTROLS,lock,ROOT/"context_p21.py",P441/"odak.json",
              P439/"tasarim.jsonl",P440/"tasarim.jsonl",P441/"tasarim.jsonl",PREV/"izler.py",PREV/"bas.py",P438/"dallar.json",P438/"summary.json",
              P416/"summary.json",P439/"result.json",P440/"result.json",P441/"result.json",P442/"result.json",
              HERE.parent/"p418_tamlayan_tamlanan/bag.py",
              HERE.parent/"p417_baglam_isaretleri_archive/gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources,prep["inventory"]["cache"]


# Önceki adaylar saklanır. Yeni tümcelerdeki bütün sözcükler aramaya açıktır.
# Her soru (tamlayan, baş, kök, iyelik, dış hâl) biçiminde. None, açık baş beklenmediğini belirtir.
P2,P3,P1="POSS_2_SING","POSS_3_SING","POSS_1_SING"
ACC,GEN="CASE_ACC","CASE_GEN"
FRESH={
    "D1":("Senin değil onun evini gördüm",[(0,None),(2,3,"ev",P3,ACC)]),
    "D2":("Senin arkadaşın onun evini gördü",[(0,1,"arkadaş",P2,None),(2,3,"ev",P3,ACC)]),
    "D3":("Onun değil senin evini gördüm",[(0,None),(2,3,"ev",P2,ACC)]),
    "D4":("Senin evini değil onun evini gördüm",[(0,1,"ev",P2,ACC),(3,4,"ev",P3,ACC)]),
    "D5":("Senin arkadaşın Ali'nin evini gördü",[(0,1,"arkadaş",P2,None),(2,3,"ev",P3,ACC)]),
    "D6":("Senin arkadaşının evini gördüm",[(0,1,"arkadaş",P2,GEN),(1,2,"ev",P3,ACC)]),
    "D7":("Senin için rahat ama benim içim değil",[(0,1,"iç",P2,None),(4,5,"iç",P1,None)]),
}


def question(i,j,lemma=None,person=None,case=None):
    return dict(owner=i,head=j,lemma=lemma,person=person,case=case)


def inputs():
    rev=read(PREV/"kosu_incelemesi.json")
    require(rev["run"]==RUN.name and rev["next_proposed"]["phase"]=="P444","P443 kapsamı")
    archive={r["code"]:r for r in rev["cases"]}
    old={r["id"]:r for r in read(RUN/"result.json")["rows"]}
    rows=[]
    specs={}
    for v in lines(RUN/"izler.jsonl"):
        code=v["id"]
        r=archive[code]
        require(v["aligned"] and all(u["complete"] and u["keys"] for u in v["units"]) and
                v["words"]==r["words"] and v["trace"]["modes"]["full"]==r["final"],code)
        rows.append(dict(id=code,words=v["words"],saved=v["units"]))
        stage=old[code]["spec"]
        q=question(0,r["expected"])
        q["prior"]=r["final"]
        specs[code]=dict(group="prior",questions=[q],text=stage["text"],source=stage["target_source"],
                         open_pairs=r["prior_rivals"] if r["active"] else [])
    open_cases={k for k,v in specs.items() if v["open_pairs"]}
    require(len(rows)==len(specs)==17 and open_cases=={"N2","G07","T08","T33"}
            and all(len(specs[k]["open_pairs"])==2 for k in open_cases),"Sekiz eski çift")
    for r in lines(P439/"tasarim.jsonl"):
        code=r["case"]
        if code not in ("G34","G39"):
            continue
        require(r["aligned"] and all(u["search_complete"] and u["candidate_keys"] for u in r["units"]),code)
        saved=[dict(origin="P439",keys=u["candidate_keys"],complete=True) for u in r["units"]]
        rows.append(dict(id=code,words=[u["raw"] for u in r["units"]],saved=saved))
        q=question(0,1,"ev",P3,ACC) if code=="G34" else question(0,None)
        specs[code]=dict(group="contrast",questions=[q],text=r["text"],open_pairs=[],source=None)
    for code,(text,items) in FRESH.items():
        rows.append(dict(id=code,words=text.split(),saved=None))
        specs[code]=dict(group="design",questions=[question(*q) for q in items],text=text+".",
                         open_pairs=[],source=None)
    require(len(rows)==len(specs)==26 and len({r["id"] for r in rows})==26,"26 metin")
    for row in rows:
        spec=specs[row["id"]]
        for q in spec["questions"]:
            require(0<=q["owner"]<len(row["words"])-1 and
                    (q["head"] is None or q["owner"]<q["head"]<len(row["words"])),row["id"])
    return rows,dict(phase="P444",items=specs,agent_draft=True,applied=False)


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
    import sys
    if __package__:
        from .sayim import inventory
    else:
        from sayim import inventory
    for name,blob in inventory(sys.modules[__name__]).items():
        if started:
            require((HERE/name).read_bytes()==blob,name)
        else:
            (HERE/name).write_bytes(blob)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P444.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(cases=len(rows),questions=sum(len(s["questions"]) for s in expectations["items"].values()),
             previous=17,contrasts=2,designs=7,old_rivals=8,cache=sizes)
    obj=dict(phase="P444",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P444",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P444",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
