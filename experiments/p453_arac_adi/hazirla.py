"""P453 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p452_fiil_tabani.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p452_fiil_tabani"
RUN=PREV/"runs/20261218T211104421840Z"
PIN="74cd94d2f33f324a902e4c7f0881a2f9428e0e20b828b3a0f0c596de3d2607e2"
SPLIT="P453 · 37 TRAIN hedefi ve 49 ayrı kontrol · geliştirme"
ARCHIVES=("p409_duzenleyicisi_desen_kontrolu_archive","p412_ekran_okuyucusu_desen_kontrolu_archive",
          "p313_olay_goruntuleyicisi_archive","p314_olay_izleyicisi_archive","p315_performans_guvenilirlik_archive")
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P452" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==42
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P452 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P452 durumu")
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
    for folder in ARCHIVES:
        require(rel(HERE.parent/folder/"inceleme.json") in sources,folder)
    for filename in ("kontrol_yazim.json","kontrol_aday_eksigi.json"):
        require(rel(P416/filename) in sources,filename)
    return sources


def inputs():
    plan=read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P453" and plan["branches"]==["K19.1"],"P452 önerisi")
    selected={q["position"]:q for g in ("positions","empty","root_gap") for q in plan[g]}
    require([len(plan[k]) for k in ("positions","empty","root_gap")]==[37,47,2]
            and len(selected)==plan["total"]==86,"Kapsam")
    refs={}
    for folder in ARCHIVES:
        for r in read(HERE.parent/folder/"inceleme.json")["rows"]:
            pos=r["position"]
            require(pos in selected and pos not in refs and selected[pos]["phase"]==folder[:4].upper(),pos)
            refs[pos]=r
    reserved={r["position"] for g in ("yazim","aday_eksigi")
              for r in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(refs.keys()==selected.keys() and len(reserved)==55 and reserved.isdisjoint(refs),"Ayrı kontroller")
    sids=sorted({p.split("/")[0] for p in selected})
    by_sentence={sid:[] for sid in sids}
    ledger={}
    for row in subset(LEDGER,set(sids)):
        pos=row["address"]
        sid,slot=pos.split("/")
        require(pos not in ledger and int(slot)==row["slot"]==len(by_sentence[sid]) and
                row["role"]=="ranker_fit" and row["alignment"] in ("exact","non_morph"),pos)
        by_sentence[sid].append(row["raw"])
        ledger[pos]=row
    data={sid:" ".join(words) for sid,words in by_sentence.items()}
    require(len(data)==plan["sentence_ids"]==84 and len(ledger)==1356,"Cümle kayıtları")
    require(reserved.intersection(ledger)=={plan["separate_controls"]["nearby_spelling"]},"Komşu yazım")
    items={}
    controls={}
    for pos,r in refs.items():
        sid,slot=pos.split("/")
        u,entry=ledger[pos],selected[pos]
        kind=u["status"]
        raw=u["raw"]
        text=data[sid]
        start=sum(len(w)+1 for w in by_sentence[sid][:int(slot)])
        require(u["eligible"] and u["complete"] and u["word"] and raw==r["raw"]==entry["raw"]
                and kind==entry["status"] and u["gold_key"]==r["source_key"]
                and text[start:start+len(raw)]==raw and text[slice(*r["name_span"])]==r["name"]
                and r["name_positions"][-1]==pos and r["name_span"][1]<=start+len(raw),pos)
        key=json.loads(u["gold_key"])
        require(key[1]=="VERB" and key[2][:2]==[["V_AGENT","NOUN"],["POSS_3_SING","-"]],pos)
        entry=dict(position=pos,sid=sid,start=start,raw=raw,phase=entry["phase"],status=kind,
                   name=r["name"],span=r["name_span"],members=r["name_positions"],signature=u["signature"],
                   source=u["gold_key"],segments=r["source_segments"],candidates=u["candidates"])
        (items if kind=="multiple" else controls)[pos]=entry
    require(len(items)==37 and set(items)=={r["position"] for r in plan["positions"]}
            and Counter(c["status"] for c in controls.values())=={"empty":47,"root_gap":2}
            and len({v["signature"] for v in ledger.values()})==plan["signatures"]==82,"Hedef bölümleri")
    return data,dict(phase="P453",items=items,controls=controls,agent_draft=True,applied=False,
                     nearby=plan["separate_controls"]["nearby_spelling"])


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P453.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             separate=dict(Counter(r["status"] for r in notes["controls"].values())),
             records=len(data),signatures=len({r["signature"] for r in rows+list(notes["controls"].values())}),
             main_signatures=len({r["signature"] for r in rows}),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P453",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P453",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P453",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
