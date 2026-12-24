"""Hedefleri taramadan sonra aç. Bağı, tek anahtarı ve seçenekler arasındaki desteği ayır."""
from experiments.p453_arac_adi.bag import unpack
from experiments.p463_yerel_bag.olcum import tsv
from .dosya import save
from .hazirla import HERE, RUN, REF, read, lines, require
from .bag import MODES


def paired(v, k, source, head):
    if not v["alternatives"]:
        return source in v["supported"] and head in v["heads"]
    return any(p["position"] == k and source in p["keys"] and head in p["heads"]
               for p in v["alternatives"])


def score(item, trace):
    k = item["position"]
    analyses = trace["compound"]
    prev = analyses["p464"]
    stages = {}
    for mode, v in analyses.items():
        active = v["role"] != "defer"
        ban = v["role"]=="K08.3" or any("TAM_IMP" in unpack(key)[2] for key in v["supported"])
        match = bool(v["supported"] and v["role"] in ("K08.1","K08.2") and not ban
                     and v["anchor"] == item["anchor"])
        available = item["source_available"]
        source = item["source"] in v["supported"] if available else None
        head = match and item["anchor_source"] in v["heads"]
        joint = match and paired(v,k,item["source"],item["anchor_source"]) if available else None
        paths = [p for p in v["alternatives"] if p["position"]==k]
        peer = v["peer"]
        sides = {z["position"]:z["source"] for z in item.get("positions",[])}
        peer_support = None
        if peer:
            peer_support = (sides.get(peer["position"]) in peer["keys"] and
                            sides.get(peer["outer"]) in peer["outer_keys"] and
                            paired(v,peer["position"],sides.get(peer["position"]),item["anchor_source"]))
        stages[mode] = dict(role=v["role"], proposed=active, match=match, conflict=active and not match,
            anchor=v["anchor"], reason=v["reason"], source=source, head=head, joint=joint, imperative=ban,
            count=len(v["supported"]), head_count=len(v["heads"]), scope_open=v["scope_open"],
            unique=match and len(v["supported"])==1,
            unique_pair=match and len(v["supported"])==len(v["heads"])==1 and not v["scope_open"],
            exact=v==prev, peer_support=peer_support,
            preserved=prev["role"]!="defer" and v["role"]==prev["role"] and v["anchor"]==prev["anchor"]
                      and set(prev["supported"])<=set(v["supported"]) and set(prev["heads"])<=set(v["heads"]),
            both=({p["branch"] for p in paths}=={"K08.2","K03.3"}),
            lexical_pair=any(p["branch"]=="K03.3" and item["source"] in p["keys"]
                             and item["anchor_source"] in p["heads"] for p in paths),
            derived_pair=bool(joint and "VN_MA" in unpack(item["source"])[2]),
            plain=any(unpack(a)[1:]==("NOUN",(),"NOUN") for a in v["supported"]),
            derived=any("VN_MA" in unpack(a)[2] for a in v["supported"]))
    return dict(**item, scores=stages, analyses=analyses, applied=False)


def aggregate(rows):
    summary = {}
    for m in MODES:
        ss = [r["scores"][m] for r in rows]
        counts = {k:sum(s[k] is True for s in ss) for k in
                  ("proposed","match","conflict","source","head","joint","imperative","scope_open",
                   "unique","unique_pair","exact","preserved","both","plain","derived","peer_support",
                   "lexical_pair","derived_pair")}
        summary[m] = dict(total=len(rows), eligible=sum(s["source"] is not None for s in ss),
                          deferred=len(rows)-counts["proposed"], **counts)
    return summary


def review451(out):
    source = read(REF/"result.json")
    old = {v["code"]:v["traces"] for v in lines(RUN/"p451_izler.jsonl")}
    new = {v["code"]:v["traces"] for v in lines(out/"p451_izler.jsonl")}
    require(len(new)==len(old)==59 and old.keys()==new.keys(), "P451 kapsamı")
    results = {}
    for row in source["rows"]+source["controls"]:
        code, q = row["code"], row["question"]
        def at(bank):
            return next((r["modes"] for r in bank[code] if r["start"]==q["start"]), None)
        v, past = at(new), at(old)
        require(bool(v)==bool(past),code)
        if v:
            require(all(v["p464"][k]==past["ortak"][k] for k in ("role","supported")),code)
        now = v["ortak"] if v else None
        role = now["role"] if now else "outside"
        supported = bool(now and q["preferred"] in now["supported"]) if "preferred" in q else None
        results[code] = dict(raw=q["raw"], start=q["start"], expected=q["role"], role=role,
            match=role==q["role"] and supported is not False, preferred=supported,
            exact=not v or now==v["p464"], design="preferred" not in q)
    require(len(results)==49, "P451 hedefleri")
    return results


def controls(out, goal, traces):
    previous = {v["position"]:v for v in lines(RUN/"izler.jsonl")}
    require(len(traces)==len(previous)==1220 and previous.keys()==traces.keys() and
            all({f:traces[k][f] for f in v}==v for k,v in previous.items()), "P464 fiziksel yolları")
    ref = review451(out)
    local = {k:traces[k]["local"]==v and traces[k]["local_review"]["ortak"]["kind"]=="cekimli"
             for k,v in goal["keep_local"].items()}
    negative = {k:v["source"] in traces[k]["polarity"]["after"] and
                v["source"] not in traces[k]["polarity"]["before"] for k,v in goal["prior_negative_items"].items()}
    shared = {k:traces[k]["shared"]==v for k,v in goal["keep_shared"].items()}
    issue = goal["prior_special"]
    q = traces[issue["modifier"]]["local_review"]["ortak"]
    joint = q["kind"]=="eylem_adi" and all(q[f]==issue[f] for f in ("head","peer","anchor","conjunction"))
    for f in ("head","peer"):
        m = traces[issue[f]]["compound"]["ortak"]
        joint = joint and m["role"]=="K08.2" and m["anchor"]==issue["anchor"] and m["supported"]==issue[f+"_keys"]
    extra = [k for k,v in traces.items() if v["compound"] and k not in goal["items"] and
             k not in goal["comparison"] and v["compound"]["p464"]!=v["compound"]["ortak"]]
    about = {k:traces[k]["compound"]["ortak"]["anchor"]==b for k,b in goal["about_controls"].items()}
    return dict(local=local,negative=negative,shared=shared,special=joint,about=about,
                p451=ref,extra=extra,applied=False)


def tables(out, rows, side, c):
    header = ["konum","yazım","bağlam","grup","beklenen_baş","önerilen_baş",*MODES,"dayanak",
              "bağ","yalın_ad","türetilmiş_ad","emir","kaynak_mevcut","kaynak","baş_kaynağı","aynı_bağda",
              "hedef_yolu","baş_yolu","tek_çift","kapsam_açık","eş_ve_dış_ad","korundu","aynı","rakipler"]
    def cells(r):
        s = r["scores"]["ortak"]
        return [r["position"],r["raw"],r["context"],r["group"],r["anchor"],s["anchor"],
                *(r["scores"][m]["role"] for m in MODES),s["reason"],s["match"],s["plain"],s["derived"],
                s["imperative"],r["source_available"],s["source"],s["head"],s["joint"],s["count"],
                s["head_count"],s["unique_pair"],s["scope_open"],s["peer_support"],s["preserved"],s["exact"],
                " / ".join(r["analyses"]["ortak"]["risks"])]
    for name, records in (("inceleme", rows),("karsilastirma",side)):
        tsv(out/(name+".tsv"),header,[cells(r) for r in records])
    keep = [[group,k,ok,None,None,None] for group in ("local","negative","shared","about")
            for k,ok in c[group].items()]
    keep.append(["yerel_eylem_adi","zarf ve iki işlem",c["special"],None,None,None])
    keep.extend([["P451",k,v["match"],v["expected"],v["role"],v["exact"]] for k,v in c["p451"].items()])
    tsv(out/"koruma.tsv",["grup","konum","uyum","beklenen","bulunan","aynı"],keep)


def summarize(out, checks):
    goal = read(HERE/"hedefler.json")
    traces = {v["position"]:v for v in lines(out/"izler.jsonl")}
    rows = [score(v,traces[k]) for k,v in goal["items"].items()]
    side = [score(v,traces[k]) for k,v in goal["comparison"].items()]
    c = controls(out,goal,traces)
    c["checks"] = checks
    bank = list(c["p451"].values())
    natural = [v for v in bank if not v["design"]]
    design = [v for v in bank if v["design"]]
    commands = [v for v in natural if v["expected"]=="K08.3"]
    require((len(natural),len(design),len(commands))==(33,16,26),"P451 grupları")
    totals = dict(targets=len(rows), comparison=len(side), traces=len(traces), stages=aggregate(rows),
                  controls=aggregate(side), special=c["special"], extra=len(c["extra"]),
                  retained={f:sum(c[f].values()) for f in ("local","negative","shared","about")},
                  natural=sum(v["match"] for v in natural), designs=sum(v["match"] for v in design),
                  commands=sum(v["match"] for v in commands), unchanged=sum(v["exact"] for v in bank))
    compare = dict(totals=totals, rivals=aggregate([r for r in rows if r["position"] in goal["rivals"]]),
                   deferred=aggregate([r for r in rows if r["position"] in goal["deferred"]]),
                   changed=[r["position"] for r in side if not r["scores"]["ortak"]["exact"]],
                   lost=[r["position"] for r in side if not r["scores"]["ortak"]["preserved"]],
                   p451_changed=[k for k,v in c["p451"].items() if not v["exact"]], applied=False)
    tables(out,rows,side,c)
    save(out/"kontroller.json",c)
    save(out/"karsilastirma.json",compare)
    return dict(phase="P465",source_run=RUN.name,control_run=REF.name,totals=totals,rows=rows,side=side,
                checks=checks,comparison=compare,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
