"""Tarama kapandıktan sonra görev, kaynak yolu ve eksik adayları ayrı ölç."""
from collections import Counter
from .bag import MODES, NOMINAL
from .dosya import save
from .hazirla import HERE, RUN, REF, read, lines, require
from experiments.p463_yerel_bag.olcum import tsv


def score(item,t):
    pos = item["position"]
    sid = pos.split("/")[0]
    keys = {z["position"]:z["source"] for z in item["positions"]}
    scores = {}
    for m in MODES:
        v = (t["action_name"] or {}).get(m,dict(role="outside",links=[],supported=[]))
        active = v["role"] not in ("outside","defer")
        link = v["links"][0] if active and len(v["links"])==1 else None
        anchor = link["anchor"] if link else None
        at = sid+"/"+str(anchor["index"]) if anchor else None
        noun = v["role"] in NOMINAL and bool(set(v["supported"]) & set(item["nominal"]))
        command = v["role"]=="K08.3" or bool(set(v["supported"]) & set(item["imperative"]))
        match = noun and not command and at==item["anchor"]
        source = (item["source"] in v["supported"]) if item["score_exact_source"] else None
        proof = bool(match and keys[at] in anchor["keys"])
        scores[m] = dict(role=v["role"], proposed=active, name=noun, imperative=command, match=match,
                         conflict=active and not match, anchor=at, anchor_source=proof, source=source,
                         joint=(match and proof and source) if source is not None else None,
                         count=len(v["supported"]), reason=link["reason"] if link else None,
                         unique=match and len(v["supported"])==1)
    return dict(**item, scores=scores, analyses=t["action_name"], applied=False)


def aggregate(rows):
    collected = {}
    for m in MODES:
        ss = [r["scores"][m] for r in rows]
        counts = {f:sum(v[f] is True for v in ss) for f in
                  ("proposed","name","imperative","match","conflict","anchor_source","source","joint","unique")}
        collected[m] = dict(total=len(rows), deferred=len(rows)-counts["proposed"],
                            eligible=sum(v["source"] is not None for v in ss), **counts)
    return collected


def review451(out):
    prior = read(REF/"result.json")
    old = {r["code"]:r for r in lines(REF/"izler.jsonl")}
    now = {r["code"]:r for r in lines(out/"p451_izler.jsonl")}
    require(len(now)==len(old)==59 and now.keys()==old.keys(),"P451 kapsamı")
    def at(d,code,start,mode):
        v = next((t for t in d[code]["traces"] if t["start"]==start),None)
        return v["modes"][mode] if v else None
    reports = {}
    for r in [*prior["rows"],*prior["controls"]]:
        c,q = r["code"],r["question"]
        old_v = at(old,c,q["start"],"joint")
        v = at(now,c,q["start"],"ortak")
        role = v["role"] if v else "outside"
        same = role==q["role"]
        supported = (bool(v and q["preferred"] in v["supported"]) if "preferred" in q else None)
        reports[c] = dict(raw=q["raw"], start=q["start"], expected=q["role"], role=role,
                          same_role=same, preferred=supported, exact=v==old_v,
                          match=same and supported is not False, design="preferred" not in q)
    require(len(reports)==49, "P451 konumları")
    return reports


def controls(out,goal,traces):
    old = {r["position"]:r for r in lines(RUN/"izler.jsonl")}
    require(len(old)==len(traces)==1220 and old.keys()==traces.keys() and
            all({f:t[f] for f in old[k]}==old[k] for k,t in traces.items()),"P463 izleri")
    ref = review451(out)
    retained = {}
    for k,q in goal["keep_local"].items():
        z = traces[k]["local_review"]["ortak"]
        retained[k] = (z["kind"]=="cekimli" and z["head"]==q["head"] and z["peer"]==q["peer"]
                       and z["head_keys"]==q["finite_keys"]+q["participle_keys"] and z["peer_keys"]==q["peer_keys"])
    neg = {k:r["source"] in traces[k]["polarity"]["after"] and r["source"] not in traces[k]["polarity"]["before"]
           for k,r in goal["prior_negative_items"].items()}
    shared = {k:traces[k]["shared"]==v for k,v in goal["keep_shared"].items()}
    issue = goal["extra_local"]
    rows = traces[issue["modifier"]]["local_review"]
    require(traces[issue["modifier"]]["local"]==issue["prior"] and rows, "P463 ek önerisi")
    local = {}
    for m,v in rows.items():
        address = v["head"]==issue["head"] and v["peer"]==issue["peer"] and v["conjunction"]==issue["conjunction"]
        nominal = all(bool(v[f+"_keys"]) and set(v[f+"_keys"])<=set(goal["items"][issue[f]]["nominal"])
                      for f in ("head","peer"))
        command = any(set(v[f+"_keys"]) & set(goal["items"][issue[f]]["imperative"]) for f in ("head","peer"))
        local[m] = dict(**v,address_retained=address and v["kind"]!="ertele",imperative=command,
                        resolved=address and v["kind"]=="eylem_adi" and v["anchor"]==issue["nominal_anchor"]
                        and nominal and not command)
    extras = {k:dict(raw=t["raw"],role=t["action_name"]["ortak"]["role"]) for k,t in traces.items()
              if k not in goal["items"] and t["action_name"] and t["action_name"]["ortak"]["role"]!="defer"}
    side = read(RUN/"kontroller.json")
    return dict(previous=side, local=retained, shared=shared, negative=neg, p451=ref, special=local,
                extra=extras, triples=side["triples"], echo_317=side["echo_317"],
                separate=not traces[side["separate"]]["shared"],
                counted=traces[side["counted"]]["context"]["kind"]=="sayilan_ad", applied=False)


def tables(out,rows,control):
    def cells(r):
        v = r["scores"]["ortak"]
        return [r["position"],r["raw"],r["context"],r["anchor"],v["anchor"],
                *(r["scores"][m]["role"] for m in MODES),v["reason"],v["name"],v["match"],v["imperative"],
                v["anchor_source"],r["source_available"],v["source"],v["joint"],v["count"]]
    tsv(out/"inceleme.tsv",["konum","yazım","bağlam","beklenen_baş","bulunan_baş",*MODES,"kanıt",
        "eylem_adı","görev_ve_baş","emir","baş_kaynağı","kaynak_mevcut","kaynak_yolu","birlikte","yol_sayısı"],
        [cells(r) for r in rows])
    tsv(out/"eksik_aday.tsv",["konum","yazım","kaynak_anahtarı","kaynak_mevcut","görev_ve_baş","eylem_adı_yolları",
        "olumsuz_emir_yolları","öneri_yolları"],
        [[r["position"],r["raw"],r["source"],r["source_available"],r["scores"]["ortak"]["match"],
          " | ".join(r["nominal"])," | ".join(r["imperative"]),
          " | ".join(r["analyses"]["ortak"]["supported"]) if r["analyses"] else ""]
         for r in rows if not r["score_exact_source"]])
    keep = [[field,k,ok,None,None,None] for field in ("local","negative","shared") for k,ok in control[field].items()]
    keep.extend([["P451",k,r["match"],r["expected"],r["role"],r["exact"]] for k,r in control["p451"].items()])
    tsv(out/"koruma.tsv",["grup","konum","uyum","beklenen","bulunan","tam_iz_aynı"],keep)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    traces = {v["position"]:v for v in lines(out/"izler.jsonl")}
    rows = [score(item,traces[k]) for k,item in goal["items"].items()]
    c = controls(out,goal,traces)
    c["checks"] = checks
    ref = list(c["p451"].values())
    natural = [v for v in ref if not v["design"]]
    design = [v for v in ref if v["design"]]
    commands = [v for v in natural if v["expected"]=="K08.3"]
    require((len(natural),len(design),len(commands))==(33,16,26),"P451 ayrımı")
    missing = [r for r in rows if not r["score_exact_source"]]
    exact = [r for r in rows if r["score_exact_source"]]
    totals = dict(targets=len(rows), traces=len(traces), stages=aggregate(rows), eligible=len(exact),
                  unavailable=len(missing), missing_roles=sum(r["scores"]["ortak"]["match"] for r in missing),
                  special=c["special"]["ortak"]["resolved"], other_proposals=len(c["extra"]),
                  retained={f:sum(c[f].values()) for f in ("local","negative","shared")},
                  natural=sum(v["match"] for v in natural), designs=sum(v["match"] for v in design),
                  commands=sum(v["match"] for v in commands), unchanged=sum(v["exact"] for v in ref),
                  triples=len(c["triples"]), echo=len(c["echo_317"]), separate=c["separate"], counted=c["counted"])
    compare = dict(totals=totals,special=c["special"],available=aggregate(exact),missing=aggregate(missing),
                   matched={m:[r["position"] for r in rows if r["scores"][m]["match"]] for m in MODES},
                   outside=dict(Counter(v["role"] for v in c["extra"].values())),
                   p451_changed=[k for k,v in c["p451"].items() if not v["exact"]],applied=False)
    tables(out,rows,c)
    save(out/"kontroller.json",c)
    save(out/"karsilastirma.json",compare)
    return dict(phase="P464",source_run=RUN.name,control_run=REF.name,totals=totals,rows=rows,checks=checks,
                comparison=compare,agent_draft=True,relation_gold=False,independent_evaluation=False,applied=False,
                training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
