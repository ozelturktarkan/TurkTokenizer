"""Tamamlanmış P427 kayıtlarının çapraz denetimi. Deney kodu çağrılmaz."""
from collections import Counter
from hashlib import file_digest
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261218T001142206125Z"
PIN = "df7ff052638618aecf30b1d46475863a9a97a7013e5de1486fea4def29bd95a5"
PREV = HERE.parent / "p426_icin_baglari"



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
    check(receipt["checks"] == len(set(result["checks"])) == len(result["checks"]) == 24,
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
    check(prep["source_run"] == read(RUN/"receipt.json")["source_run"] == "20261217T235255293585Z",
          "P426 koşusu")
    old = read(PREV/"runs"/prep["source_run"]/"karsilastirma.json")
    base = {addr(r):r for r in old["targets"]}
    prior = {k:v for k,v in base.items() if v["states"]["COMMON"] == "defer"}
    group = {addr(r):r["group"] for r in read(PREV/"kosu_incelemesi.json")["queue"]}
    guards = {addr(r):r for r in old["retained"]}
    current = read(RUN/"karsilastirma.json")
    check(result["cases"] == current["targets"], "Karar satırları")
    rows = current["targets"]
    specs = read(HERE/"adresler.json")
    check(len(rows) == len(group) == 30 and set(map(addr,rows)) == set(group) ==
          set(map(tuple,specs["targets"])) == base.keys()-prior.keys(), "30 adres")
    check(len(guards) == len(current["retained"]) == 2 and set(guards) ==
          set(map(addr,current["retained"])) == set(map(tuple,specs["controls"])), "İki doğal kontrol")
    modes = ("COMMON","SOL","IKI_YAN","BIRLIKTE")
    held = dict.fromkeys(modes,"defer")
    open_states = dict.fromkeys(modes,"hypothesis")
    carried = current["carried"]
    check(len(base) == 143 and len(prior) == len(carried) == 113 and
          set(map(addr,carried)) == set(prior) and all(r["states"] == held and
          r["baseline"] == prior[addr(r)]["states"]["EK"] for r in carried), "Önceki askılar")
    check(Counter(r["baseline"] for r in carried) == result["prior"] == {"defer":15,"hypothesis":98},
          "15 + 98")
    check(current["anchors"] == result["anchors"] == [r for r in carried if r["addresses"][0] in
          {"1.2.775/4","1.3.142/13","1.4.428/4","1.8.386/7"}] and len(result["anchors"]) == 4, "Örnekler")
    traces = list(records(RUN/"baglar.jsonl"))
    index = {addr(r):r for r in traces}
    check(len(index) == len(traces) == 32 and set(index) == set(group)|set(guards), "İzler")
    pairs = {addr(r):r["pairs"] for r in records(HERE.parent /
             "p425_baglac_kapsami/runs/20261217T234057424292Z/baglar.jsonl") if addr(r) in index}
    controls = read(RUN/"kontroller.json")
    reserved = controls["reserved"]
    protected = set(reserved["spelling"] + reserved["no_native_path"])
    check(reserved == read(HERE.parent/"p417_baglam_isaretleri_archive/summary.json")["controls"]
          and len(protected) == 55 and len(reserved["spelling"]) == 3, "P417")
    check(controls["source"] == specs["source"] == [["3.149.36/1","3.149.36/3"]], "Kaynak adresi")
    probes = current["constructed"]
    check(probes == controls["constructed"] and len(probes) == result["constructed"] == 5, "Kurma")
    for new, former in zip(probes, old["constructed"], strict=True):
        check(all(new[k] == former[k] for k in ("tag","words","expected","present")) and new["present"]
              and new["info"]["roles"] == former["info"]["roles"] and
              new["info"]["roles"][new["expected"]] and not new["info"]["selected"], new["tag"])
    cache = read(HERE/"onbellek.json")
    for r in rows+current["retained"]:
        p, info = addr(r), r["info"]
        old_row = guards[p] if p in guards else base[p]
        check(all(r[k] == old_row[k] for k in ("words","i","j","signature","slot","sid","document","phrase"))
              and r["previous"] == old_row["states"] and r["group"] == group.get(p,"control")
              and r["pairs"] == pairs[p] and all(r[k] == v for k,v in index[p].items()), p)
        check(not r["applied"] and not info["selected"] and info["roles"] == old_row["info"]["roles"]
              and not protected.intersection(p), p)
        check(r["source_review"] == (list(p) in controls["source"]), p)
        if p in guards or r["source_review"]:
            check(r["states"] == open_states, p)
        if p in guards:
            check(not info["roles"]["adposition"], p)
            continue
        w, i, j = r["words"], r["i"], r["j"]
        check(w[i] == "için" and info["left_keys"] == cache[w[i-1]]["candidate_keys"] and
              info["active"] and info["roles"]["adposition"] and info["linked"], p)
        check(set(info["linked"]) <= {b for a,b in pairs[p] if a in info["roles"]["genitive"]}, p)
        for n in info["indices"]:
            check(f"{r['sid']}/{n}" not in protected and cache[w[n]]["search_complete"], p)
        for hit in info["predicates"]:
            n = hit["index"]
            check(j < n <= j+5 and n in info["indices"] and hit["keys"] and
                  set(hit["keys"]) <= set(cache[w[n]]["candidate_keys"]) and
                  hit["total"] == len(cache[w[n]]["candidate_keys"]), p)
        check(all(set(pair) <= set(info["left_keys"]) for pair in info["personal"]+info["imperatives"]), p)
        if not r["source_review"]:
            check(tuple(r["states"][m] for m in modes) ==
                  {"left":("hypothesis",)*4, "predicate":("hypothesis","defer","defer","hypothesis"),
                   "joint":("hypothesis","defer","defer","defer")}[info["reason"]], p)
    with (RUN/"inceleme.tsv").open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f, delimiter="\t"))
    for t,r in zip(table,rows,strict=True):
        check((t["sol"],t["baş"]) == addr(r) and t["imza"] == r["signature"] and
              t["grup"] == r["group"] and t["durma"] == r["info"]["reason"] and
              all(t[m] == r["states"][m] for m in modes) and
              t["yüklem_adayları"] == ", ".join(r["words"][a["index"]] for a in r["info"]["predicates"]), addr(r))
    eligible = [r for r in rows if not r["source_review"]]
    check(stats(rows) == result["totals"] and stats(eligible) == result["eligible"] and
          len(eligible) == 29 and Counter(r["info"]["reason"] for r in eligible) ==
          result["reasons"] == {"joint":22,"predicate":6,"left":1}, "Kapsam")
    comparison = {}
    for m in modes:
        new = [r for r in eligible if r["states"][m] == "defer"]
        rest = [r for r in eligible if r["states"][m] == "hypothesis"]
        comparison[m] = dict(new=stats(new), remaining=stats(rest), total_hold=113+len(new),
                             open_with_source=len(rest)+1, addresses=[r["addresses"] for r in new])
    check(comparison == result["methods"] and comparison["SOL"] == comparison["IKI_YAN"], "Dört sütun")
    for key, field, sample in [("by_group","group",rows),("by_document","document",eligible)]:
        for name in {r[field] for r in sample}:
            sub = [r for r in sample if r[field] == name]
            check(result[key][name] == dict(size=len(sub),
                  **{m:sum(r["states"][m] == "defer" for r in sub) for m in modes}), name)
    repeated = [r for r in rows if r["addresses"][0] in {"2.1.4382/7","2.1.4987/7"}]
    check(len(repeated) == 2 and stats(repeated)["unique"] == 1 and all(
          r["states"]["BIRLIKTE"] == "defer" for r in repeated), "Tekrar")
    check((HERE/"SONUC.md").read_text(encoding="utf8") == (RUN/"SONUC.md").read_text(
          encoding="utf8").replace("](", "](runs/"+RUN.name+"/"), "Rapor kopyası")

    # Aşağıdaki gözlemler yalnız bu koşunun elle okunan izlerini belgeler.
    reviews = {"2.1.6422/5": ["için"], "3.321.29/22": ["projeler"],
               "3.5.159/4": ["şeyler","istiyorum"], "2.1.4419/11": ["seçin"]}
    head_review = {"2.1.2550/3":"aynı","3.5.159/4":"bazı","3.42.16/12":"yeni",
                   "3.321.29/22":"altı","3.307.72/7":"bunu"}
    listing = []
    for r in rows:
        a, b = r["addresses"]
        info = r["info"]
        verbs = [r["words"][k["index"]] for k in info["predicates"]]
        if a in reviews:
            check(verbs == reviews[a] and info["reason"] == "joint", a)
        if a in head_review:
            check(r["words"][r["j"]] == head_review[a], a)
        stop = info["stops"].get("right")
        kind = "source_review" if r["source_review"] else info["reason"]
        if kind == "predicate":
            if stop:
                check(r["words"][stop[0]] in {",","-"}, a)
                kind = "punctuation"
            else:
                check(r["j"]+5 in info["indices"], a)
                kind = "window"
        listing.append(dict(addresses=[a,b], document=r["document"], signature=r["signature"],
                            phrase=r["phrase"], left=r["words"][r["i"]-1], group=r["group"],
                            status=kind, predicates=verbs, head_review=a in head_review,
                            predicate_review=a in reviews))
    counts = Counter(x["status"] for x in listing)
    check(counts == {"joint":22,"punctuation":3,"window":3,"left":1,"source_review":1}, "İz dökümü")
    note = dict(phase="P427", run=RUN.name, agent_draft=True, independent_evaluation=False, applied=False,
                rerun=False, sources=len(prep["sources"]), package=len(prep["package"]),
                checks=len(result["checks"]), totals=stats(rows), eligible=stats(eligible),
                methods=comparison, previous=result["prior"], observations=listing, counts=counts,
                queue=[x for x in listing if x["status"] in {"punctuation","window","left"}],
                source=controls["source"], weak_sole_predicate=["2.1.6422/5","3.321.29/22"],
                predicate_examples=reviews, head_examples=head_review, by_document=result["by_document"],
                retained=[r["addresses"] for r in current["retained"]], constructed=[r["tag"] for r in probes])
    write("kosu_incelemesi.json", note)
    write("kosu_inceleme_makbuzu.json", dict(phase="P427", run=RUN.name, receipt_sha256=PIN,
          preparation_sha256=digest(HERE/"preparation.json"), rerun=False,
          outputs={n:digest(HERE/n) for n in ("KOSU-INCELEMESI.md","kosu_incelemesi.json","kosu_denetimi.py")}))
    print("P427 kayıt denetimi", counts, len(prep["sources"]), len(prep["package"]), len(traces))


if __name__ == "__main__":
    audit()
