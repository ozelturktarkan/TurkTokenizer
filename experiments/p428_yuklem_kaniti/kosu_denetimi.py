"""Tamamlanmış P428 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261218T003224277151Z"
PIN = "63b917406a02e619e9f9731ee8c78e36fd315a739e145fe097ebbd3458bb8211"
PREV = HERE.parent / "p427_icin_kalan"



def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    with path.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def write(name, data):
    (HERE / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def verify():
    check(digest(RUN / "receipt.json") == PIN, "Koşu kimliği")
    receipt = read(RUN / "receipt.json")
    prep = read(HERE / "preparation.json")
    state = read(RUN / "status.json")
    check(state["state"] == "COMPLETE" and state["run"] == "runs/" + RUN.name and
          state == read(HERE / "status.json") and
          (HERE / "LATEST_COMPLETE.txt").read_text().strip() == RUN.name, "Tamamlanma")
    check(receipt["preparation"] == digest(HERE / "preparation.json") == state["preparation"]
          == read(RUN / "run.json")["preparation"], "Hazırlık")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for path, value in table.items():
            check(digest(base / path) == value, path)
    check(receipt["a1_contract_id"] == prep["a1_contract_id"] ==
          read(ROOT / "releases/p21-stable/lock.json")["a1_contract_id"], "P21")
    check(not any(receipt[k] for k in ("sealed_test_used", "applied", "production_changed",
                                       "training_applied")), "Kapsam")
    result = read(RUN / "result.json")
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 25,
          "Kaydedilmiş sınamalar")
    check(receipt["split_counts"] == result["totals"], "Veri kapsamı")
    return prep, result


def stats(rows):
    return dict(n=len(rows), unique=len({(r["signature"], *r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}),
                documents=len({r["document"] for r in rows}))


def addr(r):
    return tuple(r["addresses"])


def audit():
    prep, result = verify()
    check((HERE/"LATEST_RUN.txt").read_text().strip() == RUN.name, "Son koşu")
    check(prep["source_run"] == read(RUN/"receipt.json")["source_run"] == "20261218T001142206125Z",
          "P427 koşusu")
    old = read(PREV/"runs"/prep["source_run"]/"karsilastirma.json")
    detail = read(RUN/"karsilastirma.json")
    rows = detail["targets"]
    spec = read(HERE/"adresler.json")
    baseline = {addr(r):r for r in old["targets"] if not r["source_review"]}
    traces = list(records(RUN/"baglar.jsonl"))
    modes = ("P427","KABA","EMIR","COGUL","BAGLAM")
    check(result["cases"] == rows and len(rows) == len(baseline) == 29 and
          [addr(r) for r in rows] == list(baseline) == list(map(tuple,spec["targets"])), "29 adres")
    check(stats(rows) == result["totals"] == dict(n=29,unique=28,contents=28,documents=8), "İçerik")
    check(not any(result[k] for k in ("selected","applied","training_applied","independent_evaluation",
                                     "sealed_test_used")), "Kapsam")
    controls = read(RUN/"kontroller.json")
    check(not controls["rescored"] and all(detail[k] == v for k,v in controls.items()), "Kontroller")
    for k,n in (("carried",113),("anchors",4),("retained",2),("constructed",5)):
        check(controls[k] == old[k] and len(controls[k]) == n, k)
    check(Counter(r["baseline"] for r in controls["carried"]) == {"defer":15,"hypothesis":98}
          and all(set(r["states"].values()) == {"defer"} for r in controls["carried"]) and
          all(set(r["states"].values()) == {"hypothesis"} for r in controls["retained"]) and
          all(r["present"] for r in controls["constructed"]), "Taşınan kayıtlar")
    check(controls["source"] == [r for r in old["targets"] if r["source_review"]] and
          spec["source"] == [result["source"]] == [controls["source"][0]["addresses"]] ==
          [["3.149.36/1","3.149.36/3"]], "Kaynak kontrolü")
    reserved = controls["reserved"]
    blocked = set(reserved["spelling"]+reserved["no_native_path"])
    check(reserved == read(HERE.parent/"p417_baglam_isaretleri_archive/summary.json")["controls"]
          and len(blocked) == 55 and len(reserved["spelling"]) == 3, "P417")
    with (RUN/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table = list(csv.DictReader(f,delimiter="\t"))
    cache = read(PREV/"onbellek.json")
    sites, changes, inventory = [], [], []
    for r,t,b in zip(rows,table,traces,strict=True):
        p = addr(r)
        v = baseline[p]
        check(p == (t["sol"],t["baş"]) == addr(b) and all(r[k] == value for k,value in b.items())
              and not r["applied"] and not blocked.intersection(p), p)
        check(all(r[k] == v[k] for k in ("words","signature","slot","i","j","sid","document","phrase","group"))
              and r["previous"] == v["states"] and v["info"]["reason"] == r["previous_reason"] == t["önceki_neden"]
              and r["stops"] == v["info"]["stops"] and r["signature"] == t["imza"], p)
        check(r["states"]["P427"] == v["states"]["BIRLIKTE"] and
              all(t[m] == r["states"][m] for m in modes), p)
        words = r["words"]
        for site,hit in zip(r["sites"],v["info"]["predicates"],strict=True):
            n = hit["index"]
            check(n == site["index"] and n in v["info"]["indices"] and r["j"] < n <= r["j"]+5 and
                  site["raw"] == words[n] and site["before"] == words[n-1] and not site["selected"], p)
            inventory.append(dict(addresses=list(p), index=n, paths=len(hit["keys"])))
            available = cache[words[n]]["candidate_keys"]
            check(len(available) == site["total"] == hit["total"] and
                  site["kept"]["P427"] == hit["keys"] == [k["key"] for k in site["paths"]] and
                  set(hit["keys"]+site["adp"]+site["plurals"]) <= set(available), p)
            check(set(site["infinitives"]+[q["key"] for q in site["modifiers"]])
                  <= set(cache[words[n-1]]["candidate_keys"]), p)
            for mod in site["modifiers"]:
                if mod["genitive"]:
                    check(n-2 >= r["j"] and set(mod["genitive"]) <= set(cache[words[n-2]]["candidate_keys"]), p)
            for path in site["paths"]:
                check(set(path["same_stem"]) <= set(site["plurals"]), p)
            for m in modes:
                check(site["kept"][m] == [k["key"] for k in site["paths"] if m not in k["discounted"]]
                      and site["evidence"][m] == bool(site["kept"][m]), p)
            sets = {m:set(site["kept"][m]) for m in modes}
            check(sets["KABA"] <= sets["BAGLAM"] == (sets["EMIR"] & sets["COGUL"]), p)
            sites.append(site)
            if sets["BAGLAM"] != sets["P427"]:
                changes.append(dict(addresses=list(p), index=n, word=site["raw"], before=site["before"],
                               lost_paths=len(sets["P427"]-sets["BAGLAM"]), site_lost=not sets["BAGLAM"],
                               initial=r["states"]["P427"], final=r["states"]["BAGLAM"]))
        for m in modes:
            support = any(s["evidence"][m] for s in r["sites"])
            check((r["states"][m] == "defer") == (support and v["states"]["IKI_YAN"] == "defer"), p)
        for m in ("P427","BAGLAM"):
            check(t[m+"_tanık"] == ", ".join(s["raw"] for s in r["sites"] if s["evidence"][m])
                  and int(t[m+"_yol"]) == sum(len(s["kept"][m]) for s in r["sites"]), p)
        check(t["BAGLAM_zayıf_konum"] == ", ".join(s["raw"] for s in r["sites"]
                                                   if not s["evidence"]["BAGLAM"]), p)
    check(inventory == spec["sites"] and len(sites) == 26 and sum(k["paths"] for k in inventory) == 41,
          "Yüklem envanteri")
    check(len(changes) == 5 and sum(c["lost_paths"] for c in changes) == 6 and
          all(c["site_lost"] for c in changes) and len({addr(c) for c in changes}) == 4, "Değişimler")
    duplicate = [r for r in rows if r["addresses"][0] in {"2.1.4382/7","2.1.4987/7"}]
    check(len(duplicate) == 2 and stats(duplicate)["unique"] == 1 and
          duplicate[0]["sites"] == duplicate[1]["sites"] and duplicate[0]["states"] == duplicate[1]["states"],
          "Tekrarlanan içerik")
    probes = read(HERE/"ornekler.json")
    examples = []
    for r in rows:
        a = r["addresses"][0]
        if a in probes:
            for s in r["sites"]:
                examples.append(dict(address=a,raw=s["raw"],before=s["before"],expected=probes[a][s["raw"]],
                                     observed=s["evidence"],states=r["states"]))
    check(result["examples"] == detail["examples"] == examples and len(examples) == 8 and len(probes) == 6,
          "Beklentiler")
    agreement = {m:sum(e["observed"][m] == e["expected"] for e in examples) for m in modes}
    comparison = {}
    for m in modes:
        held = [r for r in rows if r["states"][m] == "defer"]
        opened = [r for r in rows if r["states"][m] == "hypothesis"]
        released = [r for r in opened if r["states"]["P427"] == "defer"]
        check(len(held)+len(opened) == 29 and len(held)+len(released) == 22, m)
        comparison[m] = dict(held=stats(held), opened=stats(opened), changed=stats(released),
                             changed_addresses=[r["addresses"] for r in released],
                             paths=sum(len(s["kept"][m]) for s in sites),
                             sites=sum(s["evidence"][m] for s in sites),
                             total_hold=113+len(held),open_with_source=len(opened)+1)
    check(result["methods"] == comparison, "Beş sütun")
    for doc in {r["document"] for r in rows}:
        group = [r for r in rows if r["document"] == doc]
        check(result["by_document"][doc] == dict(n=len(group), held={
            m:sum(r["states"][m]=="defer" for r in group) for m in modes}), doc)
    check((HERE/"SONUC.md").read_text(encoding="utf8") ==
          (RUN/"SONUC.md").read_text(encoding="utf8").replace("](", "](runs/"+RUN.name+"/"), "Rapor")

    prior = read(PREV/"kosu_incelemesi.json")
    reasons = {addr(r):r["status"] for r in prior["queue"]}
    head_examples = prior["head_examples"]
    queue, heads = [], []
    for r in rows:
        a = r["addresses"][0]
        item = dict(addresses=r["addresses"], phrase=r["phrase"], document=r["document"],
                    signature=r["signature"], state=r["states"]["BAGLAM"])
        if item["state"] == "hypothesis":
            reason = reasons.get(addr(r),"lost_predicate")
            check((reason == "lost_predicate") == (r["states"]["P427"] == "defer"), a)
            queue.append(dict(**item, reason=reason))
        if a in head_examples:
            w = r["words"][r["j"]]
            check(w == head_examples[a], a)
            heads.append(dict(**item, head=w, right=baseline[addr(r)]["info"]["right"]))
    counts = Counter(r["reason"] for r in queue)
    check(counts == {"punctuation":3,"window":3,"left":1,"lost_predicate":2} and len(heads)==5, "İzleme")
    write("kosu_incelemesi.json",dict(phase="P428", run=RUN.name, rerun=False, applied=False, agent_draft=True,
          independent_evaluation=False, sources=len(prep["sources"]), package=len(prep["package"]),
          checks=len(result["checks"]), totals=stats(rows), methods=comparison, site_changes=changes,
          examples=examples, agreement=agreement, by_document=result["by_document"], queue=queue,
          queue_counts=counts, head_review=heads, source=spec["source"], controls=spec["controls"]))
    write("kosu_inceleme_makbuzu.json",dict(phase="P428", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE/"preparation.json"), rerun=False,
          outputs={n:digest(HERE/n) for n in ("KOSU-INCELEMESI.md","kosu_incelemesi.json","kosu_denetimi.py")}))
    print("P428 kayıt denetimi", len(prep["sources"]), len(prep["package"]), agreement, counts)


if __name__ == "__main__":
    audit()
