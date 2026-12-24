"""P594'ün sabit 16 bağlamında aynı başlangıç ve aynı adaylarla rol denetimi."""
import json
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p594_karsit_baglam.karsit import pairs, carries, word
from .hazirla import require, ARMS, SCOPE, LOSSES, read
from experiments.p595_ad_ve_sahip_cogulu.karsit import frozen
from .kural import Word, decide, evidence_for, admitted, poss, same_head, PL, REVIEW, PERSON


def probe(t,ids,paths,left,right):
    # Bu işlev beklentiye ve kaynak anahtarına erişmez.
    near = left[::-1]
    votes,proof = decide(t,ids,paths,near,right,near,right,"")
    signal = evidence_for(t,near,right)
    return votes,proof,signal


def compare_pairs(focus,candidates,previous,comparison):
    archived = {(z["address"],z["variant"]):z for z in comparison}
    prior = {(z["address"],z["variant"]):z for z in previous}
    require(archived.keys()==prior.keys() and len(prior)==len(previous)==len(comparison)==SCOPE["contrasts"],"P594 karşıt çiftleri")
    designs = pairs()
    require(len(focus)==len(designs)==8 and {r["raw"] for r in focus}==set(designs),"Karşıt bağlam kapsamı")
    records,items = [],[]
    for row in focus:
        a,raw = row["address"],row["raw"]
        t = Word(raw,row["p593_choice"])
        paths = {c["key"]:c["paths"] for c in candidates if c["address"]==a}
        require(len(paths)==row["candidate_count"] and all(len(v)==1 for v in paths.values())
                and pack(paths[t.key][0])==row["p593_ids"],a+" aynı aday havuzu")
        for n,(left,right,expected) in enumerate(designs[raw],1):
            votes,proof,signal = probe(t,paths[t.key][0],paths,left,right)
            score,role,why = signal
            context = " ".join([w.raw for w in left]+["["+raw+"]"]+[w.raw for w in right])
            keys = {k for k in paths if carries(Word(raw,k),expected)}
            require(keys and all(k in paths for k in proof),a+" karşıt rol havuzu")
            rec = dict(address=a,raw=raw,variant=n,synthetic=True,context=context,expected=expected,role=role,
                       role_found=role==expected and bool(score),reason=why,strength=score,
                       candidates=len(paths),compatible=len(keys),base=t.key,base_match=t.key in keys)
            old = prior[a,n]
            require(all(old[k]==rec[k] for k in ("context","raw","expected","base","base_match","compatible","candidates"))
                    and old["synthetic"] and old["genis_choice"] in paths,a+" P594 yapay karşılaştırma")
            rec.update(owner_test=expected in PERSON,base_plural=t.has(PL),
                       p594_choice=old["genis_choice"],p594_match=old["genis_match"],p594_mode=old["genis_mode"])
            prev = archived[a,n]
            require(all(prev[k]==rec[k] for k in ("context","raw","expected","base","base_match","compatible","candidates","p594_choice"))
                    and prev["genis_choice"] in paths,a+" P595 yapay karşılaştırma")
            rec.update(p595_choice=prev["genis_choice"],p595_match=prev["genis_match"],
                       rival=old["genis_mode"]=="rakip" and not old["genis_match"])
            for arm,v in votes.items():
                k = v["alt"] if v["arms"] else t.key
                require(k in paths and (not v["arms"] or (score>0 and v["ids"]==paths[k][0] and
                        admitted(t,paths[t.key][0],paths,arm,v))),a+" yapay yol")
                q = Word(raw,k)
                expected_choice = v["alt"] if v["proposed"] else t.key
                require(expected_choice==prev[arm+"_choice"],a+" P595 ilk öneri")
                rec.update({arm+"_basis":v["basis"],arm+"_same_path":k==rec["p595_choice"] and
                            paths[k]==paths[rec["p595_choice"]],arm+"_plural":q.has(PL),arm+"_poss":poss(q),
                            arm+"_head_preserved":same_head(t,q) if expected in PERSON else None,
                            arm+"_choice":k,arm+"_match":k in keys,arm+"_mode":v["mode"],
                            arm+"_reason":v["reason"],arm+"_changed":k!=t.key})
            records.append(rec)
            for k,seq in paths.items():
                vote = proof.get(k,[(0,"","")])[0]
                items.append(dict(address=a,raw=raw,variant=n,synthetic=True,key=k,paths=seq,
                                  expected_role=expected,compatible=k in keys,base=k==t.key,
                                  poss=poss(Word(raw,k)),plural=Word(raw,k).has(PL),same_head=same_head(t,Word(raw,k)),
                                  dar=k==rec["dar_choice"],genis=k==rec["genis_choice"],
                                  support=vote[0],reason=vote[2],review_only=vote[0]==REVIEW))
    require(len(records)==SCOPE["contrasts"] and len(items)==SCOPE["contrast_candidates"]
            and len({(x["address"],x["variant"],x["key"]) for x in items})==len(items),
            "Karşıt bağlam ve aday sayısı")
    summary = dict(cases=len(records),candidates=len(items),signals=sum(r["role_found"] for r in records),
                   pairs=sum(all(z["role_found"] for z in records if z["raw"]==raw) for raw in designs))
    for arm in ("base","p594","p595",*ARMS):
        summary[arm] = sum(r[arm+"_match"] for r in records)
    summary["owner_cases"] = sum(r["owner_test"] for r in records)
    summary["rivals"] = sum(r["p594_mode"]=="rakip" and not r["p594_match"] for r in records)
    for arm in ARMS:
        summary[arm+"_head"] = sum(r[arm+"_head_preserved"] is True for r in records)
        summary[arm+"_owner"] = sum(r["owner_test"] and r[arm+"_match"] for r in records)
        summary[arm+"_prior_gain"] = sum(not r["p594_match"] and r[arm+"_match"] for r in records)
        summary[arm+"_prior_loss"] = sum(r["p594_match"] and not r[arm+"_match"] for r in records)
        summary[arm+"_rivals"] = sum(r["p594_mode"]=="rakip" and not r["p594_match"] and r[arm+"_match"] for r in records)
        summary[arm+"_exact4"] = sum(r["rival"] and r[arm+"_same_path"] and r[arm+"_match"] for r in records)
        summary[arm+"_lost595"] = sum(r["p595_match"] and not r[arm+"_match"] for r in records)
        summary[arm+"_loss"] = sum(r["base_match"] and not r[arm+"_match"] for r in records)
    return records,items,summary


def controls():
    return compare_pairs(*frozen(),read(LOSSES/"sonuclar.json")["contrasts"])
