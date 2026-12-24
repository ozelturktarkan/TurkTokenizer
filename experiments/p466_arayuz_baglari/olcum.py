"""Tarama bittikten sonra bağ ve yol desteğini her dal için ayrı say."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE, RUN, read, lines, require
from .dosya import save


def score(ref, v):
    require(v["raw"]==ref["raw"],ref["position"])
    link = v["relation"]
    branch = link["branch"] if link else None
    valid = bool(link and branch==ref["branch"] and link["anchor"]==ref["anchor"] and
                 link["span"]==ref["span"] and link["members"]==ref["members"])
    available = v["complete"] and ref["preferred"] in v["kept"]
    source = v["complete"] and ref["source"] in v["kept"]
    return dict(**ref, relation=link, found=branch, status=v["status"], paths=v["supported"],
        proposed=bool(link), match=valid, conflict=bool(link and not valid),
        supported=bool(valid and v["supported"]), missing=not v["kept"], complete=v["complete"],
        same_candidates=ref["archived_keys"]==v["kept"], eligible=available, original_eligible=source,
        original_pair=(valid and ref["source"] in v["supported"]) if source else None,
        preferred_pair=(valid and ref["preferred"] in v["supported"]) if available else None,
        unique=valid and len(v["supported"])==1, applied=False)


def aggregate(rows):
    counts = {key:sum(v[key] is True for v in rows) for key in
              ("proposed","match","conflict","supported","missing","eligible","original_eligible",
               "original_pair","preferred_pair","unique","same_candidates")}
    return dict(total=len(rows), deferred=len(rows)-counts["proposed"], **counts)


def summarize(out, checks):
    goal = read(HERE/"hedefler.json")
    traces = {v["position"]:v for v in lines(out/"izler.jsonl")}
    results = [score(v,traces[k]) for k,v in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    other = [r for r in results if r["group"]!="ana"]
    controls = [r for r in other if r["group"]=="karsit"]
    transfer = [r for r in other if r["group"]=="ek"]
    unique = {}
    for r in main:
        unique.setdefault((r["text_sha256"],r["branch"],r["position"].split("/")[-1]),r)
    by = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    grouped = {b:aggregate([r for r in unique.values() if r["branch"]==b]) for b in by}
    totals = dict(targets=len(main),traces=len(traces),main=aggregate(main),branches=by,
                  distinct=aggregate(list(unique.values())),distinct_branches=grouped,
                  negative=len(controls),false_clicks=sum(r["found"]=="K07.1" for r in controls),
                  other_control_links=sum(r["found"] not in (None,"K07.1") for r in controls),
                  transfer=aggregate(transfer),additional=sum(k not in goal["items"] and bool(v["relation"])
                  for k,v in traces.items()))
    compare = dict(totals=totals,changed_candidates=[r["position"] for r in results if not r["same_candidates"]],
                   source_difference=[r["position"] for r in results if r["source"]!=r["preferred"]],
                   additional={k:v["relation"] for k,v in traces.items() if k not in goal["items"] and v["relation"]},
                   applied=False)
    control = dict(rows=other,checks=checks,applied=False)
    columns = ["dal","konum","grup","sözcük","ad","beklenen_bağ","önerilen_dal","önerilen_bağ","sınır_ve_bağ",
               "durum","yol_sayısı","kaynak_var","kaynak_uyumu","tercih_var","tercih_uyumu","adaylar_aynı"]
    def cells(r):
        return [r["branch"],r["position"],r["group"],r["raw"],r["name"],r["anchor"],r["found"],
                (r["relation"] or {}).get("anchor"),r["match"] if r["group"]!="karsit" else None,
                r["status"],len(r["paths"]),r["original_eligible"],r["original_pair"] if r["group"]!="karsit" else None,
                r["eligible"],r["preferred_pair"] if r["group"]!="karsit" else None,r["same_candidates"]]
    tsv(out/"inceleme.tsv",columns,[cells(r) for r in main])
    tsv(out/"kontroller.tsv",columns,[cells(r) for r in other])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[ [b,*v.values()] for b,v in by.items()])
    save(out/"kontroller.json",control)
    save(out/"karsilastirma.json",compare)
    return dict(phase="P466",source_run=RUN.name,totals=totals,rows=main,controls=other,checks=checks,
                comparison=compare,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
