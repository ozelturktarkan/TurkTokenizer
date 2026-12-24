"""Kapanmış kararları eski koşular ve TRAIN kaynak yollarıyla aynı adreslerde karşılaştır."""
import json
from collections import Counter
from time import perf_counter
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from .hazirla import HERE, LEDGER, STAGES, OBS, FORM, BASE, RUN, read, require, table
from .bag import CONFIGS, CLASH
from .dosya import save

PRESENT = {"unique","multiple"}
GAP = {"empty","root_gap","pos_gap","path_gap"}
BRANCH = "linked single present hit wrong_single".split()
FIELDS = "active single multi conflict silent present hit single_hit wrong_single gap outside selector corrected harmed".split()
CHANGE = "gain loss new_wrong fixed_wrong".split()
PROTECT = "persons person_loss adverbs adv_loss old_panel old_risk".split()


def score(c, paths, ref):
    if tuple(paths)==CLASH:
        c["conflict"]+=1
        return False,False
    if not paths:
        c["silent"]+=1
        return False,False
    known = ref["status"] in PRESENT
    gap = ref["status"] in GAP
    one = len(paths)==1
    hit = known and ref["gold_key"] in paths
    right,bad = one and hit, one and known and not hit
    old = ref["selector"]
    tracked = known and one and old in ("match","different")
    c.update(dict(active=1,single=int(one),multi=int(not one),present=int(known),hit=int(hit),
                  single_hit=int(right),wrong_single=int(bad),gap=int(gap),outside=int(not known and not gap),
                  selector=int(tracked),corrected=int(tracked and right and old=="different"),
                  harmed=int(tracked and bad and old=="match")))
    return right,bad


def compare_old(rows,prior):
    """P502 arşivi indeksleri kendi anahtarlarına çevirir. Karar üretmez."""
    saved = {r["i"]:r for r in prior["records"] if r["context"]}
    require(saved.keys()=={i for i,r in rows.items() if r["votes"]},prior["sid"]+" P502 bağlantı")
    for i,s in saved.items():
        row,keys = rows[i],s["keys"]
        votes = {k:{keys[j] for j in v["ix"]} for k,v in s["context"].items()}
        require(s["raw"]==row["raw"] and votes=={k:set(v) for k,v in row["votes"].items()},"P502 dal yolları")
        for field in ("ortak","yol"):
            vote = s["modes"][field]
            old = list(CLASH) if vote["conflict"] else sorted(keys[j] for j in vote["paths"])
            require(old==row[field],prior["sid"]+" P502 "+field)


def compare_stages(row,a,old,b):
    require(row["raw"]==b["raw"] and all(x["address"]==a and x["raw"]==row["raw"] for x in old),a)
    require([x["person"] for x in old[:4]]==row["persons"],a+" P514–P517")
    p,q = old[4:]
    require(p["panel"]==q["panel"]==row["panel"] and
            p["previous"]==q["previous"]==row["persons"][-1],a+" panel")
    if row["panel"]:
        require((p["adv"] if p["local"] else "")==q["local"]==row["local"]
                and q["joint"]==row["joint"],a+" P518 ve P519")


def summarize(out,checks,tick):
    t = perf_counter()
    meta,goal = read(out/"girdiler.json"),read(HERE/"hedefler.json")
    exp = goal["expected"]
    people = {r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    prior = [iter(stream(s/"izler.jsonl.gz")) for s in STAGES]
    ledger = iter(stream(LEDGER))
    branches = {k:Counter() for k in goal["branches"]}
    metrics = {k:Counter() for k in CONFIGS}
    protect = {k:Counter() for k in CONFIGS}
    raw_modes = {k:Counter() for k in ("ortak","yol")}
    stages = [Counter() for _ in range(4)]
    restored,counts = Counter(),Counter()
    changes = []
    tick("P502 dal izleri, P514–P519 kararları ve kaynaklar karşılaştırılıyor")
    with (OBS/"izler.jsonl").open(encoding="utf-8-sig") as marks:
        for batch,v,archive in zip(stream(out/"izler.jsonl.gz"),map(json.loads,marks),
                                   stream(FORM/"izler.jsonl.gz"),strict=True):
            sid = batch["sid"]
            require(v["sid"]==sid==archive["sid"],sid)
            counts["sentences"]+=1
            rows = {r["i"]:r for r in batch["records"]}
            require(len(rows)==len(batch["records"]),sid+" tekrar")
            compare_old(rows,archive)
            for i,mark in enumerate(v["positions"]):
                a = f"{sid}/{i}"
                ref = next(ledger)
                require(ref["address"]==a and ref["document"]==v["document"] and ref["signature"]==v["signature"],a)
                counts["tokens"]+=1
                ok = isinstance(mark,list)
                if ok:
                    counts["eligible"]+=1
                    counts["present" if ref["status"] in PRESENT else "gap" if ref["status"] in GAP else "outside"]+=1
                row = rows.pop(i,None)
                if row is None:
                    require(a not in people,a+" eksik kişi")
                    if ok:
                        counts["empty"]+=1
                    continue
                require(row["raw"]==ref["raw"] and row["eligible"]==ok and bool(row["persons"])==(a in people),a)
                kept = adv = matched = False
                if row["persons"]:
                    b = people.pop(a)
                    compare_stages(row,a,[next(x) for x in prior],b)
                    counts["traced"]+=1
                    pair = b["support"]=="eş çift"
                    counts["paired"]+=int(pair)
                    for person,c in zip(row["persons"],stages,strict=True):
                        if pair:
                            c["right" if person==b["reference"] else "wrong" if person else "silent"]+=1
                            c["second_to_third"]+=int(b["reference"]=="POSS_2_SING" and person=="POSS_3_SING")
                    kept = pair and bool(row["persons"][-1]) and row["persons"][-1]==b["reference"]
                    counts["protected"]+=int(kept)
                    if row["panel"]:
                        counts["panel"]+=1
                        adv = bool(row["local"]) and row["local"]==b["gold"]
                        matched = b["selector"]=="match"
                        counts["adverbs"]+=int(adv)
                        counts["matched_panel"]+=int(matched)
                        for k in ("local","joint"):
                            if row[k]:
                                restored[k+"_active"]+=1
                                restored[k+"_right"]+=int(row[k]==b["gold"])
                                restored[k+"_risk"]+=int(matched and row[k]!=b["gold"])
                                restored[k+"_lost"]+=int(kept and row[k] not in row["allowed"])
                if not ok:
                    require("results" not in row and not row["votes"],a+" kapsam dışı")
                    continue
                counts["records"]+=1
                counts["linked"]+=int(bool(row["votes"]))
                counts["shared"]+=int(bool(row["votes"] and row["persons"]))
                for k,keys in row["votes"].items():
                    c = branches[k]
                    c["linked"]+=1
                    c["single"]+=int(len(keys)==1)
                    if ref["status"] in PRESENT:
                        hit = ref["gold_key"] in keys
                        c.update(dict(present=1,hit=int(hit),wrong_single=int(len(keys)==1 and not hit)))
                for k,c in raw_modes.items():
                    score(c,row[k],ref)
                results = row["results"]
                require(list(results)==list(CONFIGS),a+" koşullar")
                for k,c in metrics.items():
                    paths = results[k]
                    right,bad = score(c,paths,ref)
                    if k=="A":
                        old_right,old_bad = right,bad
                    c.update(dict(gain=int(right and not old_right),loss=int(old_right and not right),
                                  new_wrong=int(bad and not old_bad),fixed_wrong=int(old_bad and not bad)))
                    # Çekimserlikte kişi ipucu yerinde kalır. Tam yol ile kişi başarısı ayrı.
                    single = len(paths)==1 and tuple(paths)!=CLASH
                    protect[k].update(dict(persons=int(kept),adverbs=int(adv),old_panel=int(matched),
                        person_loss=int(kept and single and paths[0] not in row["allowed"]),
                        adv_loss=int(adv and paths!=[row["local"]]),
                        old_risk=int(matched and single and paths[0]!=b["gold"])))
                if any(p!=results["A"] for p in results.values()):
                    changes.append(dict(address=a,raw=ref["raw"],status=ref["status"],selector=ref["selector"],
                        gold=ref.get("gold_key",""),protected=kept,adverb=adv,branches=" ".join(sorted(row["votes"])),
                        **{k:json.dumps(p,ensure_ascii=False,separators=(",",":")) for k,p in results.items()}))
            require(not rows,sid+" fazla konum")
            if counts["sentences"]%9000==0:
                tick(f"Kaynak denetimi · {counts['sentences']} cümle")
    require(not people and all(next(it,None) is None for it in [ledger,*prior]),"Kalan kaynak kaydı")
    for k in ("sentences","tokens","eligible","present","gap","outside","traced","paired","panel",
              "protected","adverbs","matched_panel"):
        require(counts[k]==exp[k],k)
    require(counts["linked"]==meta["linked"] and counts["shared"]==meta["shared"] and
            counts["records"]+counts["empty"]==counts["eligible"],"Birleşim")
    expected = dict(local_active=42,local_right=41,local_risk=0,local_lost=0,
                    joint_active=89,joint_right=58,joint_risk=4,joint_lost=19)
    require(all(restored[k]==v for k,v in expected.items()),"P519 kaynak karşılaştırması")
    for r in table(FORM/"kosullar.tsv"):
        if r["mode"] in raw_modes:
            require(all(raw_modes[r["mode"]][k]==int(r[k]) for k in FIELDS if k!="silent"),r["mode"])
    for r in table(FORM/"dallar_18.tsv"):
        require(all(branches[r["branch"]][k]==int(r[k]) for k in BRANCH),r["branch"])
    def grid(name,records):
        export(out/name,records,list(records[0]))
    grid("dallar_18.tsv",[dict(branch=k,**{f:c[f] for f in BRANCH}) for k,c in branches.items()])
    stage_rows = [dict(stage="P"+str(514+i),**{f:c[f] for f in ("right","wrong","silent","second_to_third")})
                  for i,c in enumerate(stages)]
    grid("kisi.tsv",stage_rows)
    comparisons,guards = [],[]
    for k,c in metrics.items():
        c["silent"]+=counts["empty"]
        require(c["active"]+c["conflict"]+c["silent"]==exp["eligible"] and
                c["single"]+c["multi"]==c["active"],k)
        q = protect[k]
        blocked = any(c[f] for f in ("loss","new_wrong","harmed")) or any(q[f] for f in ("person_loss","adv_loss","old_risk"))
        comparisons.append(dict(mode=k,**{f:c[f] for f in FIELDS+CHANGE},
                                decision="temel" if k=="A" else "gerileme" if blocked else
                                "incele" if c["gain"] or c["fixed_wrong"] else "kazanç yok"))
        guards.append(dict(mode=k,**{f:q[f] for f in PROTECT}))
    grid("turlar.tsv",comparisons)
    grid("koruma.tsv",guards)
    export(out/"degisimler.tsv",changes,["address","raw","status","selector","gold","protected","adverb","branches",*CONFIGS])
    timing = meta["timing"]
    steps = timing["steps"]
    grid("sureler.tsv",[{k:v for k,v in s.items() if not k.endswith("_samples")} for s in steps])
    full = sum(s["full_s"] for s in steps)
    delta = sum(s["delta_s"] for s in steps)
    common = timing["shared_s"]+timing["first_s"]
    speed = dict(full=full,delta=delta,index=timing["index_s"],shared=timing["shared_s"],
                 first=timing["first_s"],saving=full-(delta+timing["index_s"]),
                 total_full=common+full,total_delta=common+delta+timing["index_s"],
                 scan_wall=timing["wall_s"],scoring=perf_counter()-t)
    totals = dict(counts,changes=len(changes),branches=len(branches),stages=6,configs=len(CONFIGS),
                  outside_mask=meta["outside_mask"],excluded=meta["excluded"])
    save(out/"kontroller.json",dict(checks=checks,restored=restored,raw_modes=raw_modes,
            traces_equal=True,rollback=timing["rollback"],applied=False,labels_changed=False))
    return dict(phase="P520",source_run=RUN.name,checks=checks,totals=totals,groups=comparisons,
                protection=guards,persons=stage_rows,speed=speed,agent_draft=True,applied=False,
                production_changed=False,training_applied=False,calibration_applied=False,model_scored=False,
                independent_evaluation=False,labels_changed=False,sealed_test_used=False)
