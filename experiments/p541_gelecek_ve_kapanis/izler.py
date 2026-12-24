"""P540 kararlarını TRAIN üzerinde yeniden üret, koşulları kaynaklar açılmadan kaydet."""
from hashlib import sha256
import gzip
import json
from time import perf_counter
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p502_ortak_isaret_maliyeti.izler import units
from experiments.p502_ortak_isaret_maliyeti.bag import Forms
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired, scope
from experiments.p520_yinelemeli_denetim.bag import route, CLASH
from .hazirla import HERE, RUN, BASE, CACHE, OBS, RULES, TRAIN, A1, require, read
from experiments.p521_dort_dal_uyumu.bag import FOUR, inspect as previous
from experiments.p521_dort_dal_uyumu.izler import replay
from experiments.p522_dar_baglam_denetimi.bag import inspect as structural
from experiments.p523_kayip_ve_koruma.bag import inspect as evidence
from experiments.p524_baglam_ve_kaynak.bag import inspect as prior_rule
from experiments.p525_dort_dal_koruma.bag import inspect, paradigms
from experiments.p526_obek_ve_rakip_yol.bag import refine
from experiments.p527_gelecek_sifat_fiil.bag import eligible, decide
from experiments.p528_gelecek_yol_denetimi.bag import refine_change
from experiments.p529_gelecek_obek_bagi.bag import decide_future, MODES as PREVIOUS_MODES
from experiments.p530_gelecek_bas_siniri.bag import decide as inspect_head, MODES as M30, active_rule
from experiments.p531_gelecek_kaynak_ayrimi.bag import MODES as M31, GROUPS, decide_group
from experiments.p532_gelecek_karar_denetimi.bag import evaluate_sentence
from experiments.p533_kok_tur_ve_hal.bag import MODES, applicable, choose
from experiments.p534_kok_ve_bag_secimi.bag import NEW, witnesses, decide as decide34
from experiments.p536_dort_grup_aday_secimi.bag import BASE as OLD, NEW as NEW36, decide as decide36
from experiments.p539_karar_ve_erteleme.bag import BASE as REF39, NEW as NEW39, decide as decide39, signals as signals39
from experiments.p538_dort_grup_kaynak_denetimi.bag import BASE as CURRENT, NEW as NEW38, decide as decide38
from experiments.p537_kok_siniri_ve_ek_fiil.bag import BASE as START, NEW as NEW37, decide as decide37
from experiments.p535_aday_yolu_ve_baglam.bag import NEW as NEW35, decide as decide35
from .dosya import save
from .bag import compare, NEW as NEW41
from experiments.p540_gelecek_riski_ve_bpe.bag import inspect_future, applicable40, MODES as M40


def scan(out,lock,tick):
    start=perf_counter()
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    base=read(BASE/"girdiler.json")
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    cache={w:dict(candidate_keys=tuple(ks),search_complete=True) for w,ks in lex.items()}
    pairs={w:ps for w,ks in lex.items() if (ps:=[list(p) for p in paired(ks) if scope(p[0])])}
    require(pairs==base["pairs"] and len(lex)==base["complete"],"P514 çiftleri")
    support=paradigms(lex)
    index=witnesses(lex)
    forms=Forms(read(RULES)["branches"])
    rules=Rules()
    require(len(forms.specs)==18 and set(FOUR)<=forms.specs.keys(),"Dal sözleşmesi")
    order=sha256()
    counts=dict(tokens=0,eligible=0,primary=0,comparison=0,conflicts=0,overlap=0,records=0,baseline_active=0,prior_examined=0,future=0,revised=0,examined=0,prior_scope=0,previous_focus=0)
    split={k:0 for k in FOUR}
    tick("P540 yeniden üretimi, ad ve yüklem adayları")
    with (OBS/"izler.jsonl").open(encoding="utf-8-sig") as marks, gzip.open(
            out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n",compresslevel=3) as fp:
        batches=zip(stream(TRAIN),map(json.loads,marks),stream(RUN/"izler.jsonl.gz"),strict=True)
        for n,(doc,v,prior) in enumerate(batches,1):
            sid=doc["id"]
            words=[t["raw"] for t in doc["tokens"]]
            fingerprint(order,sid,words)
            require(sid==v["sid"]==prior["sid"] and doc["document"]==v["document"],sid)
            seq=units(sid,words,v,cache)
            addr={u["address"]:i for i,u in enumerate(seq)}
            before={r["i"]:r for r in prior["records"]}
            used,records=[],[]
            counts["tokens"]+=len(seq)
            for i,u in enumerate(seq):
                if not u["word"]:
                    continue
                used.append(i)
                a=u["address"]
                counts["eligible"]+=1
                row,ctx=replay(seq,i,words,v["positions"][i],forms,rules,pairs,held,lex)
                original=before.pop(i,None)
                baseline=list(route(row,"E"))
                code=next(iter(ctx)) if len(ctx)==1 else ""
                primary=code in FOUR
                counts["primary" if primary else "comparison"]+=1
                if row is None:
                    # Tüm koşullarda boş. Uygunluk dizininde konumu sakla.
                    require(not baseline and not primary and original is None,a)
                    continue
                counts["records"]+=1
                clash=tuple(baseline)==CLASH
                counts["conflicts"]+=int(clash)
                counts["overlap"]+=int(primary and clash)
                r=dict(i=i,raw=words[i],E=baseline,dar=baseline,genis=baseline,branch="",
                       allowed=row["allowed"],panel=row["panel"],local=row["local"],votes=list(ctx))
                if primary:
                    j=addr[ctx[code]["anchor"]]
                    r.update(previous(seq,i,j,code,baseline,row["votes"][code],row["allowed"]))
                    split[code]+=1
                    r["context"]=" ".join("["+words[k]+"]" if k==i else words[k]
                                         for k in range(max(0,i-4),min(len(words),i+6)))
                examined=r["dar"]!=baseline
                broad=r.pop("genis")
                notes=r.pop("notes",None)
                r.update(structural(seq,i,r["branch"],baseline,r["dar"],r["allowed"]))
                r.update(evidence(seq,i,r["branch"],baseline,r["dar"],r["yapi"],r["allowed"]))
                r.update(prior_rule(seq,i,r["branch"],baseline,r["dar"],r["yapi"],r["kanit"],r["allowed"]))
                if examined:
                    r["candidates"]=list(u["keys"])
                active=primary and not examined and not clash and len(baseline)==1
                counts["baseline_active"]+=int(active)
                r["genis"]=broad if active else r["ortak"]
                if active:
                    require(len(notes)==1 and notes[0]["key"]==baseline[0],a+" P521 kanıtları")
                    r["wide_reason"]=notes[0]["why"]
                    r["candidates"]=list(u["keys"])
                    r.update(inspect(seq,i,code,baseline,r["allowed"],support,r["facts"]))
                else:
                    r.update(dar25=r["ortak"],ek25=r["ortak"])
                if r["ortak"]!=r["ek25"]:
                    counts["prior_examined"]+=1
                    require(active and len(r["ek25"])==1 and r["rule25"]["selected"],a+" etkin yol")
                    r.update(refine(seq,i,code,r["ortak"],r["ek25"],r["allowed"]))
                    for name in ("dar26","ek26"):
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in u["keys"] and (keys==r["ek25"] or
                                not r["allowed"] or keys[0] in r["allowed"]),a+" "+name+" kararı")
                else:
                    r.update(dar26=r["ek25"],ek26=r["ek25"])
                if eligible(r["branch"],r["dar26"]):
                    counts["future"]+=1
                    require(r.get("candidates")==list(u["keys"]),a+" eski aday listesi")
                    r.update(decide(seq,i,r["dar26"],r["allowed"],support))
                    for name in ("dar27","ek27"):
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in u["keys"] and (keys==r["dar26"] or
                                not r["allowed"] or keys[0] in r["allowed"]),a+" "+name+" kararı")
                else:
                    r.update(dar27=r["dar26"],ek27=r["dar26"])
                if r["ek27"]!=r["dar26"]:
                    counts["revised"]+=1
                    require("rule27" in r and r["rule27"]["selected"],a+" P527 önerisi")
                    r.update(refine_change(seq,i,r["dar26"],r["ek27"],r["allowed"],r["rivals27"],r["facts27"]))
                    for name in ("dar28","ek28"):
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in u["keys"] and (not r["allowed"] or
                                keys[0] in r["allowed"]),a+" "+name+" kararı")
                else:
                    r.update(dar28=r["ek27"],ek28=r["ek27"])
                if "rule27" in r:
                    r.update(decide_future(seq,i,r["dar26"],r["ek27"],r["ek28"],r["allowed"],
                                           r["rivals27"],r["facts27"],r.get("rule28")))
                    for name in PREVIOUS_MODES[1:]:
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in u["keys"] and (keys==r["ek28"] or
                                not r["allowed"] or keys[0] in r["allowed"]),a+" "+name+" yolu")
                else:
                    r.update({name:r["ek28"] for name in PREVIOUS_MODES[1:]})
                code30=active_rule(r.get("rule29"),r["ek28"],r["ek29"])
                if code30:
                    r.update(inspect_head(seq,i,code30,r["ek28"],r["ek29"],r["allowed"]))
                    for name in M30[1:]:
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in u["keys"] and (keys==r["ek29"] or
                                not r["allowed"] or keys[0] in r["allowed"]),a+" "+name+" yolu")
                else:
                    r.update({name:r["ek29"] for name in M30[1:]})
                group=GROUPS.get(r.get("rule29",{}).get("reason"))
                if group:
                    counts["prior_scope"]+=1
                    r.update(decide_group(seq,i,group,r["dar26"],r["ek30"],r["allowed"],r["rivals27"],words))
                    for name in M31[1:]:
                        chosen=r[name]
                        require(len(chosen)==1 and chosen[0] in u["keys"] and
                                (chosen==r["ek30"] or not r["allowed"] or chosen[0] in r["allowed"]),a+" "+name)
                else:
                    r.update({name:r["ek30"] for name in M31[1:]})
                records.append(r)
            require(not before and used==prior["used"],sid+" eksik konum")
            evaluate_sentence(seq,records)
            for r in records:
                i=r["i"]
                old=r["ek32"]
                if not applicable(r["branch"],old):
                    r.update({name:old for name in MODES[1:]})
                    continue
                counts["examined"]+=1
                candidates=list(seq[i]["keys"])
                require(old[0] in candidates and r.get("candidates",candidates)==candidates,
                        f"{sid}/{i} P21 yolları")
                r["candidates"]=candidates
                r.update(choose(seq,i,old,r["allowed"],support))
                for name in MODES[1:]:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in candidates and
                            (keys==old or not r["allowed"] or keys[0] in r["allowed"]),f"{sid}/{i} "+name)
            for r in records:
                basis=r["ekli33"]
                proposals=r.get("facts33")
                if not proposals or not proposals["votes"]:
                    r.update({name:basis for name in NEW})
                    continue
                counts["previous_focus"]+=1
                i=r["i"]
                r.update(decide34(seq,i,r["ek32"],basis,proposals,support,index))
                for name in NEW:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in r["candidates"] and
                            (keys==basis or not r["allowed"] or keys[0] in r["allowed"]),f"{sid}/{i} "+name)
            for r in records:
                if "facts33" not in r:
                    r.update({name:r["ek34"] for name in NEW35})
                    continue
                i=r["i"]
                r.update(decide35(seq,i,r["ek32"],r["ekli33"],r["ek34"],r["allowed"],
                                  r["facts33"],r.get("facts34"),r.get("rule34"),index))
                for name in NEW35:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in r["candidates"] and
                            (keys==r["ek34"] or not r["allowed"] or keys[0] in r["allowed"]),f"{sid}/{i} "+name)
            for r in records:
                if "facts35" not in r:
                    r.update({name:r[OLD] for name in NEW36})
                    continue
                r.update(decide36(seq,r))
                for name in NEW36:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in r["candidates"] and
                            (keys==r[OLD] or not r["allowed"] or keys[0] in r["allowed"]),
                            f"{sid}/{r['i']} "+name)
            for r in records:
                if "facts36" not in r:
                    r.update({name:r[START] for name in NEW37})
                    continue
                r.update(decide37(seq,r))
                for name in NEW37:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in r["candidates"] and
                            (keys==r[START] or not r["allowed"] or keys[0] in r["allowed"]),
                            f"{sid}/{r['i']} "+name)
            for r in records:
                if "facts37" not in r:
                    r.update({name:r[CURRENT] for name in NEW38})
                    continue
                r.update(decide38(seq,r))
                for name in NEW38:
                    keys=r[name]
                    require(len(keys)==1 and keys[0] in r["candidates"] and
                            (keys==r[CURRENT] or not r["allowed"] or keys[0] in r["allowed"]),
                            f"{sid}/{r['i']} "+name)
            for r in records:
                if "facts38" in r:
                    r.update(decide39(seq,r))
                    for name in NEW39:
                        keys=r[name]
                        require(len(keys)==1 and keys[0] in r["candidates"] and
                                (keys==r[REF39] or not r["allowed"] or keys[0] in r["allowed"]),
                                f"{sid}/{r['i']} "+name)
                else:
                    r.update({name:r[REF39] for name in NEW39})
                # Erteleme işaretleri kaynaktan önce, her kayıt için saklanır.
                r["signals39"]=signals39(r)
            for r in records:
                current=r["ek39"]
                if applicable40(r["branch"],current):
                    i=r["i"]
                    counts["active40"]=counts.get("active40",0)+1
                    keys=list(seq[i]["keys"])
                    require(current[0] in keys and r.get("candidates",keys)==keys,f"{sid}/{i} P21")
                    r["candidates"]=keys
                    r.update(inspect_future(seq,i,current,r["allowed"]))
                    for k in M40:
                        choice=r[k]
                        require(len(choice)==1 and choice[0] in keys and
                                (choice==current or not r["allowed"] or choice[0] in r["allowed"]),
                                f"{sid}/{i} "+k)
                else:
                    r.update({k:current for k in M40[1:]})
            require(records==prior["records"],sid+" P540 izinde fark")
            for r in records:
                if "facts40" not in r:
                    r.update({k:r["ek39"] for k in NEW41})
                    continue
                i=r["i"]
                r.update(compare(seq,i,r["ek39"],r["ek40"],r["facts40"],r["allowed"]))
                for k in NEW41:
                    choice=r[k]
                    require(choice in (r["ek39"],r["ek40"]) and len(choice)==1 and
                            choice[0] in r["candidates"] and (choice==r["ek39"] or
                            not r["allowed"] or choice[0] in r["allowed"]),f"{sid}/{i} "+k)
            fp.write(json.dumps(dict(sid=sid,used=used,records=records),ensure_ascii=False,separators=(",",":"))+"\n")
            if n%5000==0 or n==goal["expected"]["sentences"]:
                tick(f"TRAIN · {n} cümle · {counts['eligible']} uygun konum · {counts['primary']} ana konum")
    counts["sentences"]=n
    require(order.hexdigest()==base["order"] and counts["records"]==31936 and
            all(counts[k]==v for k,v in goal["expected"].items() if k in counts) and
            split=={r["branch"]:r["linked_only"] for r in goal["branches"]},"Kapsam ve sıra")
    save(out/"girdiler.json",dict(phase="P541",source_run=RUN.name,**counts,split=split,
                                  paradigms=len(support),seconds=perf_counter()-start,baseline_differences=0,applied=False))
