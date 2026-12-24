"""P430 kararlarını değiştirmeden karşı kanıtların dağılımını kaydeder."""
from collections import Counter
import json
import csv

from experiments.p420_tamlayan_turu_kisi.uyum import parse
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p425_baglac_kapsami.incele import clean
from .hazirla import HERE, RUN, P429, REF, require, read, lines
from .kanit import evidence


def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def observe(r,cache,regression=False):
    owner,head = (r["words"][r[k]] for k in ("i","j"))
    def keys(w):
        item = cache[w]
        require(item["search_complete"],w)
        return item["candidate_keys"]
    linked = r["evidence"]["possessive"] if regression else r["linked"]
    require(set(linked)<=set(keys(head)),head)
    use_joint = not regression and bool(r["joint_pairs"])
    pairs = [(a,b) for a in keys(owner) for b in linked if parse(b).poss in parse(a).owners
             and not (use_joint and (parse(a).embedded or parse(b).embedded))]
    if not regression:
        require(len(pairs)==(r["joint_pairs"] or r["pairs"]) and {b for a,b in pairs}==set(linked),
                (r["addresses"],"P430 çiftleri"))
    flags = r["evidence"]["flags"]
    x = evidence(pairs,flags["JOINT"])
    require(x["heads"]==sorted(r["evidence"]["possessive"]),r["addresses"])
    data = {k:r[k] for k in ("sid","i","j","document","signature","addresses","slot","previous")}
    data.update(owner=owner,head=head,old_role=r["evidence"]["role"],flagged=flags["JOINT"],
                any_rival=flags["ANY"],pairs=pairs,proof=x,applied=False)
    return data


def scan(out,tick):
    cache,_ = load_cache(read(REF)["inventory"],tick)
    controls = read(RUN/"kontroller.json")
    extra = [observe(r,cache,True) for r in read(P429)["targets"]]
    require(sum(r["flagged"] for r in extra)==7 and len(extra)==29,"P429")
    reserved = set(controls["reserved"]["spelling"]+controls["reserved"]["no_native_path"])
    require(len(reserved)==55,"P417")
    save(out/"kontroller.json",dict(inherited=controls,comparison=extra))
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for i,r in enumerate(lines(RUN/"baglar.jsonl"),1):
            require(not reserved.intersection(r["addresses"]),r["addresses"])
            f.write(json.dumps(observe(r,cache),ensure_ascii=False,separators=(",",":"))+"\n")
            if i%1000==0 or i==3532:
                tick(f"P430 · {i}/3532")


def stats(rows):
    return dict(n=len(rows),unique=len({(r["signature"],*r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}),documents=len({r["document"] for r in rows}))


def summary(rows):
    out = {}
    for k in ("case_any","case_all","quantifier","joint"):
        matching = [r for r in rows if r["proof"]["signal"][k]]
        hit = [r for r in matching if r["flagged"]]
        out[k] = dict(all=stats(matching),alerts=stats(hit),addresses=[r["addresses"] for r in hit])
    return out


def summarize(out,checks):
    rows = list(lines(out/"baglar.jsonl"))
    ids = read(HERE/"adresler.json")
    alerts = [r for r in rows if r["flagged"]]
    controls = read(out/"kontroller.json")["comparison"]
    require(len(rows)==3532 and sum(r["proof"]["eligible"] for r in rows)==3428 and
            [r["addresses"] for r in alerts]==ids["alerts"] and
            [r["addresses"] for r in controls]==ids["controls"],"Sayımlar")
    require(all(not r["applied"] and not r["proof"]["selected"] for r in rows+controls),"Uygulama")
    signatures = {}
    for r in rows:
        k = (r["signature"],*r["slot"])
        require(signatures.setdefault(k,r["proof"]["review"])==r["proof"]["review"],k)
    guarded = [r for r in alerts if r["proof"]["signal"]["joint"]]
    remaining = [r for r in alerts if not r["proof"]["signal"]["joint"]]
    save(out/"karsilastirma.json",dict(alerts=alerts,counter=guarded,remaining=remaining,regression=controls))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["sol","baş","tamlayan","tamlanan","belge","imza","P430","rakip","dış_hâl_var",
                    "dış_hâl_ortak","çoğul_adıl","karşı_kanıt","inceleme"])
        for r in rows:
            x = r["proof"]
            vals = [*r["addresses"],r["owner"],r["head"],r["document"],r["signature"],r["previous"],
                    r["old_role"],*(x["signal"][k] for k in ("case_any","case_all","quantifier","joint")),x["review"]]
            t.writerow(list(map(clean,vals)))
    return dict(phase="P431",totals=stats(rows),methods=summary(rows),regression=summary(controls),
                alerts=stats(alerts),counter=stats(guarded),remaining=stats(remaining),
                review=Counter(r["proof"]["review"] for r in rows),checks=checks,
                residual_roles=Counter(r["old_role"] for r in remaining),
                residual_forms=Counter(r["head"] for r in remaining),counter_forms=Counter(r["head"] for r in guarded),
                independent_evaluation=False,agent_draft=True,applied=False,training_applied=False,sealed_test_used=False)
