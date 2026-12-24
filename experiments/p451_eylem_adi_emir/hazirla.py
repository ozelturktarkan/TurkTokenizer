"""P451 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p450_maksizin_eylem.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p450_maksizin_eylem"
RUN=PREV/"runs/20261218T203436860797Z"
PIN="ba8b75656ad113d0f3459ddbd5225044f399d898396d5ae40824726e127b4bee"
SPLIT="P405, P415, P342 · 33 TRAIN konumu ve 16 ayrı tasarım · geliştirme"
NAMES=HERE.parent/"p405_tanimlama_desen_kontrolu_archive"
CONTEXT=HERE.parent/"p415_tanimlama_ikinci_inceleme_archive"
NEG=HERE.parent/"p342_maksizin_archive"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","bag.py","izler.py","kontrol.py",
       "olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
       "girdiler.json","hedefler.json")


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P450" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==41
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P450 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P450 durumu")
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
    require(rel(HERE.parent/"p448_genis_zaman_ikileme/izler.py") in sources,"Aday okuyucu")
    for folder,phase,checksum,files in (
        (NAMES,"P405","b5f357032b61085fae3245abee068b9e0ca5da681339d16a4487b88e2accee1c",
         ("inceleme.json","kaynak.jsonl","SONUC.md")),
        (CONTEXT,"P415","f7c3196866aaa07a38279f5d798e8f6dc937a8e05c48ae01964ebacebddb46c2",
         ("inceleme.json","cevre.json","karsitlik.json","tarama.json","kaynak.jsonl","SONUC.md")),
        (NEG,"P342","4e3349229b3b853c71ba8aed10bef1af3db0aeb37bd2a00995f7810790ec755b",
         ("kaynak.jsonl",))):
        pin(folder/"receipt.json",checksum)
        tag=read(folder/"receipt.json")
        require(tag["phase"]==phase and tag["a1_contract_id"]==A1 and not tag["training_applied"]
                and not tag["production_changed"] and not tag["sealed_test_used"],phase)
        for name in files:
            pin(folder/name,tag["output_sha256"][rel(folder/name)])
    return sources


# Beklentiler taramaya verilmez. Her tasarım kendi belgesinde kalır.
DESIGNS=(
 ("Açık uyarı","Sakın bu dosyayı silme !","silme","K08.3",None),
 ("Tek başına belirsiz","Bu dosyayı silme .","silme","defer",None),
 ("Ad tamlaması","Dosya silme işlemi başladı .","silme","K08.2",None),
 ("Çoğul emir","Bu dosyayı silmeyin .","silmeyin","K08.3",None),
 ("Olumsuz fiilimsi","Çocuğun görmemesi için kapıyı kapattı .","görmemesi","K08.4",None),
 ("Olumlu fiilimsi","Çocuğun görmesi için kapıyı açtı .","görmesi","defer",None),
 ("Destek fiili","Bir açıklama yapıyor .","açıklama","object",None),
 ("Bağlam yok","Kimin üye olmadığını tanımlama .","tanımlama","defer",None),
 ("Olumsuz yan cümle ve emir","Kimin üye olmadığını açıklamayın .","açıklamayın","K08.3",None),
 ("Satır sınırı","Dosya silme\nişlemi başladı .","silme","defer",None),
 ("Virgül","Dosya silme , işlemi bekle .","silme","defer",None),
 ("Olumlu emir","Bilgileri tanımlayın .","tanımlayın","outside",None),
 ("Paralel başlık","Dosyaları koruma .","koruma","K08.1","Dosyaları yedekleme ."),
 ("İlgisiz devam","Dosyaları koruma .","koruma","defer","Kullanıcı okuldan çıktı ."),
 ("Tekil emir","Sakın bu bilgileri tanımlama !","tanımlama","K08.3",None),
 ("Noktalı virgül","Dosyaları koruma ; dosyayı seçin .","koruma","defer",None),
)


def inputs():
    plan=read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P451" and plan["unique_positions"]==33 and
            plan["branches"]==["K08.1","K08.2","K08.3","K08.4"],"P450 planı")
    panel={r["position"]:r for r in read(NAMES/"inceleme.json")["rows"]}
    review={r["position"]:r for r in read(CONTEXT/"inceleme.json")["rows"]}
    controls=read(CONTEXT/"karsitlik.json")["negative_controls"]
    require(list(panel)==plan["nominal"] and list(review)==plan["second_reviews"] and
            set(review)<=set(panel) and controls==plan["negative_controls"],"Arşiv adresleri")
    all_ids=list(panel)+controls+[plan["negative_nominal"]]
    require(len(set(all_ids))==len(all_ids)==33 and len(panel)==6 and len(review)==2,"Tekil konumlar")
    cmd={r["position"]:r for r in read(CONTEXT/"tarama.json")["negative_imperatives"]}
    env=read(CONTEXT/"cevre.json")
    source={}
    for directory in (NAMES,CONTEXT,NEG):
        for v in lines(directory/"kaynak.jsonl"):
            source[v["position"]]=v
    for v in env["rows"]:
        source[v["position"]]=v
    blocked=read(CONTROLS)["controls"]
    reserved=set(blocked["spelling"]+blocked["no_native_path"])
    excluded={pos.split("/")[0] for pos in reserved}
    sids={source[k]["sid"] for k in all_ids}
    require(len(reserved)==55 and len(sids)==33 and not sids & excluded,"P416 ayrı kontrol kaydı")
    context=[s for s in env["complete_context_ids"] if s not in excluded and s not in sids]
    require(len(context)==8,"Tam bağlamlar")
    ledger={x["address"]:x for x in subset(LEDGER,sids|set(context))}
    data={}
    spec={}
    def add(c,v):
        sid=v["sid"]
        doc,n=sid.rsplit(".",1)
        require(doc==v["document"] and c not in data and sid not in excluded,sid)
        data[c]=dict(text=v["text"],doc=doc,order=int(n))
    for i,sid in enumerate(context,1):
        add(f"C{i:02}",source[sid+"/0"])
    for i,addr in enumerate(all_ids,1):
        v=source[addr]
        ref=ledger[addr]
        c=f"T{i:02}"
        add(c,v)
        raw=v["raw"]
        text=v["text"]
        start=v["start"]
        original=ref["gold_key"]
        require(ref["role"]=="ranker_fit" and ref["eligible"] and ref["complete"] and
                raw==ref["raw"]==text[start:start+len(raw)] and original,addr)
        pref=original
        alt=None
        negation=None
        gen=None
        if addr in panel:
            group="ad"
            first=panel[addr]
            last=review.get(addr,first)
            require(first["text"]==last["text"]==text and first["original_key"]==last["original_key"]==original
                    and first["preferred_key"]==last["preferred_key"] and not last["applied"],addr)
            pref=last["preferred_key"]
            alt=first["alternate_derivation"]
            require("VN_MA" in pref and "VN_MA" in alt and "TAM_IMP" in original,addr)
            if addr in review:
                role="K08.1"
                anchor=last["anchor"]
                negation=last["links"].get("negation")
            else:
                anchor=v["sid"]+"/"+str(v["token"]+1)
                role="object" if first["relation"].endswith("yapıyor") else "K08.2"
        elif addr in controls:
            group="emir"
            role="K08.3"
            anchor=addr
            require(raw==cmd[addr]["raw"] and cmd[addr]["gold"]==v["source"]["gold"]
                    and cmd[addr]["person"]=="A2pl" and not cmd[addr]["main"] and
                    [k for k,_ in json.loads(original)[2]][-3:]==["POLARITY_NEG","TAM_IMP","AGR_2_PLUR"],addr)
        else:
            group="olumsuz_ad"
            role="K08.4"
            anchor=v["sid"]+"/"+str(v["token"]+1)
            gen=v["sid"]+"/"+str(v["token"]-1)
            require(text==read(PREV/"girdiler.json")["M10"] and
                    [k for k,_ in json.loads(original)[2]][:2]==["POLARITY_NEG","VN_MA"],addr)
        def evidence(pos):
            if not pos:
                return None
            u=source[pos]
            code=next(k for k,d in data.items() if d["text"]==u["text"] and d["doc"]==u["document"])
            require(u["raw"]==ledger[pos]["raw"] and ledger[pos]["gold_key"] and
                    u["text"][u["start"]:u["start"]+len(u["raw"])]==u["raw"],pos)
            return dict(position=pos,code=code,start=u["start"],raw=u["raw"],key=ledger[pos]["gold_key"])
        spec[c]=dict(position=addr,raw=raw,start=start,original=original,preferred=pref,alternate=alt,
                     group=group,role=role,anchor=evidence(anchor),negation=evidence(negation),
                     genitive=evidence(gen),second_review=addr in review)
    require(Counter(q["role"] for q in spec.values())==
            {"K08.1":2,"K08.2":3,"K08.3":26,"K08.4":1,"object":1},"Dal beklentileri")
    designs={}
    for i,(label,text,word,expected,neighbor) in enumerate(DESIGNS,1):
        c=f"D{i:02}"
        require(text.split().count(word)==1,c)
        data[c]=dict(text=text,doc=c,order=1)
        if neighbor:
            data[c+"B"]=dict(text=neighbor,doc=c,order=2)
        designs[c]=dict(label=label,raw=word,start=text.index(word),role=expected)
    require(len({(u["doc"],u["order"]) for u in data.values()})==len(data)==59,"Belge sıraları")
    return data,dict(phase="P451",items=spec,controls=designs,agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P451.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),forms=len({r["raw"] for r in rows}),contexts=8,controls=len(notes["controls"]),
             groups=dict(Counter(r["group"] for r in rows)),roles=dict(Counter(r["role"] for r in rows)),
             records=len(data),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P451",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P451",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P451",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
