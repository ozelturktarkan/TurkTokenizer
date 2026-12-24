"""P450 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p449_ikileme_yargi.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p449_ikileme_yargi"
RUN=PREV/"runs/20261218T201429749668Z"
PIN="a779a51d0596c6434ecffc671dd09e2d7d96acf4386cbadb0c395317315a1d0b"
SPLIT="P342 · 22 TRAIN (INNER 0), iki ayrı TRAIN (INNER 1) ve 14 tasarım · geliştirme"
ARCH=HERE.parent/"p342_maksizin_archive"
ROOTS=HERE.parent/"p353_maksizin_roots_archive"
VOICE=HERE.parent/"p414_cati_sayi_kapsam_archive"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P449" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==53
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P449 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P449 durumu")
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
    for folder,phase,checksum in (
        (ARCH,"P342","4e3349229b3b853c71ba8aed10bef1af3db0aeb37bd2a00995f7810790ec755b"),
        (ROOTS,"P353","05f9b17f7099807d1b8dcff0fd3ae80a8a639f565b546fb179768dad904fb523"),
        (VOICE,"P414","ea0aeb5335a5090cb3d36956fc5639ff20677affe95c0dfd81b98a033e43e26a")):
        pin(folder/"receipt.json",checksum)
        tag=read(folder/"receipt.json")
        require(tag["phase"]==phase and tag["a1_contract_id"]==A1 and not tag["training_applied"]
                and not tag["production_changed"] and not tag["sealed_test_used"],phase)
        extra=("onbellek.jsonl","kaynak.jsonl","taslak.json") if folder==ARCH else ()
        for name in ("inceleme.json","SONUC.md",*extra):
            pin(folder/name,tag["output_sha256"][rel(folder/name)])
    return sources


# Yapay beklentiler ana panelin paydasına girmez. Son iki satır farklı zarf-fiil ekleri.
DESIGNS=(
 ("Çekimli baş","Gregor kapıyı kapatmaksızın yattı .","kapatmaksızın","yattı"),
 ("Ara zarf-fiil","Gregor hiç durmaksızın yürüyerek eve gitti .","durmaksızın","gitti"),
 ("Adı niteleyen ara fiil","Gregor düşünmeksizin açık duran kapıdan çıktı .","düşünmeksizin","çıktı"),
 ("Emir","İzinlere bakmaksızın dosyayı seçin .","bakmaksızın","seçin"),
 ("Mastar","Hiç durmaksızın yürümek için erkenden çıktı .","durmaksızın","yürümek"),
 ("Yan cümle","Üye olmaksızın kulübe girmesinin zor olduğunu anlattı .","olmaksızın","girmesinin"),
 ("Sıfat-fiil","Durmaksızın koşan çocuk yoruldu .","Durmaksızın","koşan"),
 ("Sıralanan eylemler","Gregor elinde olmaksızın güldü , sonra çıktı .","olmaksızın","güldü"),
 ("Noktalı virgül","İzinlere bakılmaksızın ; dosyayı seçin .","bakılmaksızın",None),
 ("Yeni cümle","Hiç durmaksızın . Gregor yattı .","durmaksızın",None),
 ("Satır sınırı","Kapıyı kapatmaksızın\nGregor yattı .","kapatmaksızın",None),
 ("Baş yok","Hiç kıpırdanmaksızın .","kıpırdanmaksızın",None),
 ("Farklı ek","Gregor hiç düşünmeden çıktı .","düşünmeden",None),
 ("Farklı ek ve çatı","Gregor hiç kıpırdamadan yattı .","kıpırdamadan",None),
)


def inputs():
    plan=read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P450" and plan["branches"]==["K13.6"] and plan["positions"]==24,"P449 planı")
    panel=read(ARCH/"inceleme.json")["rows"]
    drafts={u["position"]:u for u in read(ARCH/"taslak.json")["rows"]}
    cache={x["raw"]:x["record"] for x in lines(ARCH/"onbellek.jsonl")}
    tokens={u["position"]:u for u in lines(ARCH/"kaynak.jsonl")}
    lex={u["position"]:u for u in read(ROOTS/"inceleme.json")["rows"]}
    voice=next(u for u in read(VOICE/"inceleme.json")["rows"] if u["position"] in drafts)
    ids={r["sid"] for r in panel}
    ledger={u["address"]:u for u in subset(LEDGER,ids)}
    control=read(CONTROLS)["controls"]
    blocked=set(control["spelling"]+control["no_native_path"])
    require(len(blocked)==55 and blocked.isdisjoint(tokens),"Ayrı P416 kontrolleri")
    require(len(panel)==len(ids)==len(drafts)==24 and len(cache)==14 and len(lex)==3,"P342 envanteri")
    prior=next(r for r in read(RUN/"result.json")["rows"] if r["id"]=="S15")
    s15=prior["modes"]["joint"]["witness"]
    prior_text=read(PREV/"girdiler.json")["S15"]
    data={}
    items={}
    shared={}
    for r in panel:
        c=f"M{r['number']:02}"
        addr=r["position"]
        t=tokens[addr]
        raw=r["raw"]
        head=tokens[r["anchor"]]
        ref=ledger[r["anchor"]]
        old=r["original_key"]
        preserved=r["preserving_path"]["key"]
        stem,root,events,end=json.loads(old)
        require(events[-1]==["CONV_MADAN","ADV"] and
                json.loads(preserved)==[stem,root,events[:-1]+[["CONV_MAKSIZIN","ADV"]],end],addr)
        require(t["text"]==r["text"]==head["text"] and t["start"]==r["start"] and
                r["text"][t["start"]:t["start"]+len(raw)]==raw==t["raw"] and
                head["start"]>t["start"] and head["position"] in r["predicate_positions"] and
                r["text"][head["start"]:head["start"]+len(head["raw"])]==head["raw"]==ref["raw"],addr)
        require(ledger[addr]["gold_key"]==old and ref["gold_key"] and
                ledger[addr]["role"]==("assessment" if r["inner_group"] else "ranker_fit"),addr)
        require(all(drafts[addr][k]==r[k] for k in ("action","original_key","preferred_key","available_converbs")),addr)
        conv=sorted(x["key"] for x in r["available_converbs"])
        keys=sorted({v["key"] for v in cache[raw]["paths"]})
        require(cache[raw]["search_complete"] and preserved in conv and old not in keys
                and set(conv)<=set(keys) and (r["preferred_key"] in conv or r["voice_open"]),addr)
        if addr in lex:
            require(lex[addr]["preferred_key"]==r["preferred_key"] and lex[addr]["anchor"]==r["anchor"],addr)
        gap=addr==voice["position"]
        require(r["voice_open"]==(addr in lex) and gap==lex.get(addr,r)["voice_open"],addr)
        if gap:
            require(not voice["applied"] and voice["preferred_key"]==preserved and
                    r["preferred_key"] is None and "VOICE_PASS" in preserved,addr)
        data[c]=r["text"]
        if data[c]==prior_text:
            require(head["start"]==s15["start"] and head["raw"]==s15["raw"] and
                    ref["gold_key"] in s15["keys"] and prior["modes"]["joint"]["pair_match"],"P449 S15")
            shared[addr]="S15"
        items[c]=dict(position=addr,raw=raw,start=r["start"],document=t["document"],inner=r["inner_group"],
            head=head["raw"],head_start=head["start"],head_address=r["anchor"],head_key=ref["gold_key"],
            finite=json.loads(ref["gold_key"])[-1]=="VERB",predicate=r["predicate"],action=r["action"],
            original=old,preserving=preserved,preferred=r["preferred_key"],converbs=conv,
            voice_gap=gap,shared=addr in shared,archived_keys=keys,suffix=r["suffix"])
    require(len(items)==len(set(data.values()))==24 and shared==plan["shared_text"],"Ortak cümle")
    require(sum(r["finite"] for r in items.values())==16 and sum(r["inner"] for r in items.values())==2
            and sum(r["voice_gap"] for r in items.values())==1,"Hedef dağılımı")
    controls={}
    for i,(label,text,word,target) in enumerate(DESIGNS,1):
        code=f"D{i:02}"
        require(text not in data.values() and text.count(word)==1 and
                (target is None or text.count(target)==1),code)
        data[code]=text
        controls[code]=dict(label=label,raw=word,start=text.index(word),head=target,
            head_start=None if target is None else text.index(target),other_suffix=word.endswith(("madan","meden")))
    require(len(controls)==14,"Tasarım sayısı")
    return data,dict(phase="P450",items=items,controls=controls,shared_witness=s15,
                     voice_preference=voice["preference"],agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P450.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),forms=len({r["raw"] for r in rows}),documents=len({r["document"] for r in rows}),
             finite=sum(r["finite"] for r in rows),other=8,design=len(notes["controls"]),
             inner0=22,inner1=2,shared=[c for c,q in notes["items"].items() if q["shared"]],
             suffix=dict(Counter(r["suffix"] for r in rows)),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P450",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P450",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P450",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
