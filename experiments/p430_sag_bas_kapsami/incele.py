"""P424 bağlantıları üzerinde P429'u dondurulmuş biçimiyle gözle."""
from collections import Counter,defaultdict
import csv
import gzip
import json

from context_p21 import source_view, signature
from experiments.p418_tamlayan_tamlanan.bag import THIRD, Word
from experiments.p419_bas_ve_fiilimsi.kapsam import witnesses
from experiments.p424_train_kapsam.tarama import load_cache, roots
from experiments.p425_baglac_kapsami.incele import clean
from experiments.p427_icin_kalan.baglam import window, finite
from experiments.p428_yuklem_kaniti.yuklem import inspect as predicate
from experiments.p429_sag_bas.bas import inspect as head, MODES
from .hazirla import HERE, RUN, TRAIN, REF, CONTROLS, selected, pair, require, read


def save(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def observe(plan,mapping,words,sid,i,j,cache,reserved):
    paths, stops = window(plan,mapping,words,sid,i,j,cache,reserved)
    def keys(n):
        return [p.key for p in paths.get(n,())]
    require(i in paths and j in paths,(sid,i,j))
    pairs = [(a.key,b.key) for a in paths[i] for b in paths[j] if b.poss in a.owners]
    require(pairs, (sid,i,j,"eşleşme"))
    # P425 ile aynı tanık kümesi. P424 kök karşılaştırması tam çiftlerde kalır.
    addresses = [f"{sid}/{n}" for n in range(i,j+1)]
    units = {pos:Word(pos,words[n],tuple(keys(n)),True) for n,pos in enumerate(addresses,i)}
    joint,_,gap = witnesses(dict(owner=addresses[0],head=addresses[-1],between=addresses[1:-1],
                                 support_pairs=pairs),units)
    linked = {b for a,b in (joint or pairs)}
    people = sorted({p.poss for p in paths[j] if p.key in linked})
    sites = []
    for n in range(j+1,max(paths)+1):
        hits = [p.key for p in paths[n] if finite(p)]
        if not hits:
            continue
        proof = predicate(keys(n),hits,keys(n-1),keys(n-2) if n-1>j else [])
        sites.append(dict(index=n,raw=words[n],kept=proof["kept"]["BAGLAM"]))
    distances = [s["index"]-j for s in sites if s["kept"]]
    evidence = head(keys(j),linked,[keys(n) for n in range(j+1,max(paths)+1)],distances)
    require(bool(set(people)&THIRD)==bool(evidence["possessive"]),sid)
    return dict(evidence=evidence,people=people,sites=sites,stops=stops,end=max(paths),
                linked=sorted(linked),pairs=len(pairs),joint_pairs=len(joint),gap=gap),roots(pairs)


def scan(out,tick):
    old = read(RUN/"karsilastirma.json")
    c = read(CONTROLS)["controls"]
    blocked = set(c["spelling"]+c["no_native_path"])
    require(c==old["reserved"] and len(blocked)==55,"P417")
    todo = defaultdict(list)
    for s,e in selected():
        todo[s["sid"]].append((s,e))
    for r in old["targets"]:
        todo[r["sid"]].append((r,None))
    cache,_ = load_cache(read(REF/"preparation.json")["inventory"],tick)
    regression = []
    seen = set()
    count = 0
    with gzip.open(TRAIN,"rb") as src, (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for line in src:
            sentence = json.loads(line)
            sid = sentence["id"]
            if sid not in todo:
                continue
            require(sid not in seen,sid)
            seen.add(sid)
            words = [t["raw"] for t in sentence["tokens"]]
            plan,_,mapping = source_view([dict(raw=w) for w in words])
            sig = signature(plan)
            for s,e in todo[sid]:
                require(sig==s["signature"] and sentence["document"]==s["document"],sid)
                r = e if e is not None else s
                i,j = r["i"],r["j"]
                item,labels = observe(plan,mapping,words,sid,i,j,cache,blocked)
                if e is None:
                    prev = [(v["index"],v["kept"]["BAGLAM"]) for v in s["retained_sites"]]
                    now = [(v["index"],v["kept"]) for v in item["sites"] if v["kept"]]
                    require(prev==now and s["evidence"]==item["evidence"] and s["end"]==item["end"]
                            and s["words"]==words, (sid,"P429 regresyonu"))
                    regression.append(dict(addresses=s["addresses"],evidence=item["evidence"],verbs=now))
                    continue
                require(labels==(e["gen"],e["heads"]), (sid,i,j,"P424 kökleri"))
                item.update(sid=sid,document=s["document"],signature=sig,slot=e["slot"],i=i,j=j,
                            addresses=pair(s,e), gen=e["gen"], heads=e["heads"], previous=e["ek"],
                            owner=words[i],head=words[j],words=words,applied=False)
                f.write(json.dumps(item,ensure_ascii=False,separators=(",",":"))+"\n")
                count += 1
                if count%500==0:
                    tick(f"P424 · {count}/3532 bağlantı")
    require(count==3532 and len(regression)==29 and seen==set(todo),"Kapsam")
    controls = read(RUN/"kontroller.json")
    controls["regression"] = regression
    save(out/"kontroller.json",controls)


def stats(rows):
    return dict(n=len(rows),unique=len({(r["signature"],*r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}),documents=len({r["document"] for r in rows}))


def summarize(out,checks):
    with (out/"baglar.jsonl").open(encoding="utf8") as f:
        rows = [json.loads(line) for line in f]
    ids = read(HERE/"adresler.json")
    require(len(rows)==3532 and sorted(r["addresses"] for r in rows)==sorted(ids["targets"]),"Adres")
    require(stats(rows)==read(HERE/"preparation.json")["inventory"]["targets"],"Dağılım")
    old = read(RUN/"karsilastirma.json")["targets"]
    seen_heads = {r["words"][r["j"]] for r in old}
    seen_roots = {json.loads(k)[0] for r in old for k in r["evidence"]["possessive"]}
    seen_sig = {r["signature"] for r in old}
    eligible = [r for r in rows if r["evidence"]["possessive"]]
    candidates = [r for r in rows if r["evidence"]["flags"]["ANY"]]
    strong = [r for r in rows if r["evidence"]["flags"]["JOINT"]]
    matched = {json.loads(k)[0] for r in strong for k in r["evidence"]["possessive"]}
    groups = {}
    for r in rows:
        token = (r["signature"],*r["slot"])
        require(groups.setdefault(token,r["evidence"]["role"]) == r["evidence"]["role"],"Yinelenen içerik")
    roles = Counter(r["evidence"]["role"] for r in rows)
    methods = {m:stats([r for r in rows if r["evidence"]["flags"][m]]) for m in MODES}
    controls = read(out/"kontroller.json")
    save(out/"karsilastirma.json",dict(candidates=candidates,regression=controls["regression"],
         supported=[r for r in rows if r["previous"]=="supported"]))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["sol","baş","belge","imza","önceki","tamlayan","tamlanan","iyelik","rakip",*MODES,"kesit"])
        for r in rows:
            e = r["evidence"]
            t.writerow([clean(v) for v in [*r["addresses"],r["document"],r["signature"],r["previous"],
                r["owner"],r["head"],",".join(r["people"]),e["role"],*(e["flags"][m] for m in MODES),
                " ".join(r["words"][r["i"]:r["end"]+1])]])
    return dict(phase="P430",totals=stats(rows),eligible=stats(eligible),roles=roles,methods=methods,
                previous=Counter(r["previous"] for r in rows), checks=checks, regression=len(controls["regression"]),
                supported_marked=sum(r["previous"]=="supported" for r in strong),
                forms=Counter(r["head"] for r in strong), new_forms=sorted({r["head"] for r in strong}-seen_heads),
                matched_roots=sorted(matched), new_roots=sorted(matched-seen_roots),
                overlap_contents=len({r["signature"] for r in rows}&seen_sig),
                strong_overlap_contents=len({r["signature"] for r in strong}&seen_sig),
                agent_draft=True, independent_evaluation=False,applied=False,training_applied=False,sealed_test_used=False)
