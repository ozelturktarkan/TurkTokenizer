"""Yalnız tamamlanan izlere etiket ekler. Uç doğruluğu, ilişki doğruluğunu göstermez."""
from collections import Counter
import csv
import json
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import reading
from .hazirla import BASE, HERE, lines, read, run, require
from .kisi import LIVE


def profile(k, spec, left):
    lemma,root,seq,final = _parse(k)
    if left:
        return ([lemma,root,final]==spec["left"] and list(seq)==spec.get("left_events",["CASE_GEN"]))
    if "chains" in spec:
        return (final==root=="NOUN" and lemma==spec["head_lemma"] and list(seq) in spec["chains"])
    tail = tuple(spec["suffix"])
    return final=="NOUN" and seq[-len(tail):] == tail


def evaluate_case(row, spec):
    i,j = spec["owner"],spec["head"]
    good = spec["positive"]
    edge = next((e for e in row["edges"] if (e["i"],e["j"])==(i,j)),None)
    trial = edge["trial"] if edge else {}
    result = dict(case=row["case"], kind=spec.get("kind","prior"), text=row["text"], positive=good,
                  slot=[i,j], gate=edge["gate"] if edge else "no_link", active=trial.get("active",False),
                  old=False,new=False,conditional_old=False,conditional_new=False,
                  old_size=len(trial.get("old",[])),new_size=len(trial.get("new",[])))
    if not row["aligned"]:
        result["stage"]="alignment"
        return result
    a,b = row["units"][i],row["units"][j]
    result["phrase"] = a["raw"]+" → "+b["raw"]
    if "phrase" in spec:
        require(result["phrase"]==spec["phrase"],spec)
    aa = {k for k in a["candidate_keys"] if profile(k,spec,True)}
    bb = {k for k in b["candidate_keys"] if profile(k,spec,False)}
    result.update(owner_available=bool(aa),head_available=bool(bb))
    def hit(pairs):
        return any(l in aa and h in bb for l,h in pairs)
    for arm in ("old","new"):
        opts = trial.get(arm,[])
        # Olumsuz bağlantıda aynı adresi başka bir kökle sürdürmek de risktir.
        keep = hit(opts) if good else bool(opts)
        result["conditional_"+arm] = keep
        result[arm] = keep and result["gate"] in LIVE
    if not a["search_complete"] or not b["search_complete"]:
        stage="incomplete"
    elif not aa or not bb:
        stage="candidate_gap"
    elif not edge:
        stage="no_link"
    elif edge["rf"] not in LIVE:
        stage="scope"
    elif result["gate"] not in LIVE:
        stage="defer"
    elif not good:
        stage="negative_risk" if result["new"] else "negative_rejected"
    elif not hit(edge["original"]):
        stage="pair_missing"
    elif not hit(trial["pairs"]):
        stage="pair_filtered"
    elif not hit(trial["before_person"]):
        stage="prior_rule"
    elif not result["new"]:
        stage="rule_loss"
    elif result["new_size"]>1:
        stage="retained_multiple"
    else:
        stage="retained_single"
    result["stage"]=stage
    return result


def cases(out):
    specs = read(BASE[421]/"beklentiler.json")+read(HERE/"beklentiler.json")
    traces = {r["case"]:r for r in lines(out/"tasarim.jsonl")}
    require(len(traces)==44 and set(traces)=={s["case"] for s in specs},"Cümleler")
    return [evaluate_case(traces[s["case"]],s) for s in specs]


def pilot_records():
    refs = read(BASE[418]/"karsilastirma.json")
    prior = {}
    for r in read(run(419)/"hedefler.json"):
        rf = r["modes"]["RF"]
        if rf["state"]=="hypothesis":
            a, = rf["owners"]
            prior[a,r["position"]]=refs[r["position"]]["preferred_key"]
    require(len(prior)==22, "P419 RF")
    return prior


def clean(v):
    s = str(v).replace("\n"," ").replace("\t"," ").replace("\r"," ")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def evaluate_train(rows, lookup, pilot, writer):
    total, stages, person, old_pilot = Counter(),Counter(),{},Counter()
    people = [f"POSS_{i}_{n}" for n in ("SING","PLUR") for i in range(1,4)]
    for p in people+["OTHER"]:
        person[p] = Counter()
    unique, active, changed, seen = set(),set(),set(),set()
    details=[]
    for r in rows:
        ids=tuple(r["addresses"])
        require(ids not in seen, ids)
        seen.add(ids)
        tr=r["trial"]
        stages[tr["state"]]+=1
        if ids in pilot:
            old_pilot["found"]+=1
            for arm in ("old","new"):
                old_pilot[arm]+=int(any(k==pilot[ids] for _,k in tr[arm]))
        if tr["state"] not in LIVE:
            continue
        sig=(r["signature"],*r["slot"])
        unique.add(sig)
        total["open"]+=1
        a,b=(lookup[k] for k in ids)
        require([a["raw"],b["raw"]]==r["raw"] and a["signature"]==b["signature"]==sig[0],ids)
        gold=[a["gold_key"],b["gold_key"]]
        pair_ok=all(x["status"] in {"multiple","unique"} for x in (a,b))
        status=("source_present" if pair_ok else "candidate_gap" if any(
                x["status"] in {"empty","root_gap","path_gap","pos_gap"} for x in (a,b)) else "unscored")
        total[status]+=1
        total["multiple"]+=len(tr["new"])>1
        total["empty"]+=not tr["new"]
        total["same"]+=tr["new"]==tr["old"]
        if tr["active"]:
            active.add(sig)
            total["active"]+=1
            total["active_"+status]+=1
        if pair_ok:
            total["source_pair"]+=gold in tr["pairs"]
            total["source_outside_pair"]+=gold not in tr["pairs"]
            if gold in tr["pairs"]:
                total["lost_old"]+=gold not in tr["old"]
                total["lost_new"]+=gold not in tr["new"]
                if gold in tr["before_person"]:
                    total["person_loss_old"]+=gold not in tr["old"]
                    total["person_loss_new"]+=gold not in tr["new"]
                else:
                    total["other_rule_loss"]+=1
            for arm in ("old","new"):
                total[arm+"_kept"]+=gold in tr[arm]
            total["regression"]+=gold in tr["old"] and gold not in tr["new"]
        added=[pair for pair in tr["new"] if pair not in tr["old"]]
        if tr["active"]:
            group=reading(gold[1]).possessive if pair_ok else None
            if pair_ok:
                c=person[group if group in people else "OTHER"]
                c["source"]+=1
                c["pair"]+=gold in tr["pairs"]
                for arm in ("old","new"):
                    c[arm]+=gold in tr[arm]
        if added:
            changed.add(sig)
            total["changed"]+=1
            total["added_pairs"]+=len(added)
            total["changed_multiple"]+=len(tr["new"])>1
            outcome=("unscored_change" if not pair_ok else "recovered" if gold in added else "other_change")
            total[outcome]+=1
            if pair_ok:
                total["extra_nonref"]+=sum(pair!=gold for pair in added)
                total["risk_link"]+=any(pair!=gold for pair in added)
            for l,h in added:
                person[reading(h).possessive]["added_pairs"]+=1
            details.append(dict(addresses=list(ids),outcome=outcome,added=added,
                                source=gold if pair_ok else None))
        else:
            outcome="unchanged"
        writer.writerow(map(clean,[*ids,*r["raw"],tr["state"],int(tr["active"]),status,
            a["status"],b["status"],len(tr["pairs"]),len(tr["old"]),len(tr["new"]),
            int(gold in tr["old"]) if pair_ok else "",int(gold in tr["new"]) if pair_ok else "",
            outcome,",".join(tr["old_people"]),",".join(tr["new_people"])]))
    total.update(all=len(seen),unique_open=len(unique),unique_active=len(active),unique_changed=len(changed))
    old_pilot.update(expected=len(pilot),missing=len(set(pilot)-seen))
    return dict(totals=total,states=stages,people=person,pilot=old_pilot),details


def summarize(out, checks):
    designed=cases(out)
    rows=list(lines(out/"train.jsonl"))
    wanted={a for r in rows if r["trial"]["state"] in LIVE for a in r["addresses"]}
    refs={x["address"]:x for x in lines(run(435)/"konumlar.jsonl.gz") if x["address"] in wanted}
    require(set(refs)==wanted, "P435 konumları")
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f, delimiter="\t",lineterminator="\n")
        writer.writerow("Sol Sağ Tamlayan Baş Durum K04.2 Kaynak Sol_yol Sağ_yol Çift Önce Sonra Kaynak_önce Kaynak_sonra Fark Kişi_önce Kişi_sonra".split())
        metrics,details=evaluate_train(rows,refs,pilot_records(),writer)
    (out/"karsilastirma.json").write_text(json.dumps(dict(design=designed,changes=details),
                  ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return dict(phase="P439",checks=checks,design=designed,**metrics,
                controls=read(HERE/"preparation.json")["inventory"]["cache"]["controls"],
                agent_draft=True,training_applied=False,calibration_applied=False,
                sealed_test_used=False,applied=False,production_changed=False)
