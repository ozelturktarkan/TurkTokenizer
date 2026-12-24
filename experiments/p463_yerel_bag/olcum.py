"""Tamamlanmış izleri sabit beklentilerle karşılaştır. Bağ ile yolu ayrı say."""
import csv
import io
from .dosya import atomic, save
from .hazirla import HERE, RUN, read, lines, require

MODES = ("ilk", "yerel", "ortak")


def score(item, q):
    k = item["modifier"]
    source = {v["position"]:v["source"] for v in item["positions"]}
    head = item["local_head"]
    peer = next(v for v in item["heads"] if v != head)
    first = q.get("first") if q else None
    scores = {}
    for m in MODES:
        if m == "ilk":
            addr = first["position"] if first else None
            keys = first["keys"] if first else []
            matched = addr == head
        else:
            addr = q["head"] if q else None
            keys = (q["finite_keys"] + (q["participle_keys"] if m == "ortak" else [])) if q else []
            matched = bool(addr == head and q["conjunction"] == item["conjunction"]
                           and q["peer"] == peer and q["side"] == item["side"] and q["branch"] == "K18.1")
        adv_ok = bool(addr and source[k] in q["adverb_keys"])
        head_ok = bool(addr == head and source[head] in keys)
        scores[m] = dict(proposed=bool(addr),match=matched,conflict=bool(addr) and not matched,
                         found=addr,adverb=adv_ok,head=head_ok,pair=matched and adv_ok and head_ok,
                         count=len(keys),unique=bool(addr) and len(keys)==1)
    return dict(**item,peer=peer,relation=q,scores=scores,applied=False,
                peer_supported=bool(scores["ortak"]["match"] and source[peer] in q["peer_keys"]))


def summarize_group(rows):
    stages = {}
    for m in MODES:
        v = {f:sum(r["scores"][m][f] for r in rows)
             for f in ("proposed","match","conflict","adverb","head","pair","unique")}
        stages[m] = dict(total=len(rows),deferred=len(rows)-v["proposed"],**v)
    return stages


def tsv(path, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf,delimiter="\t",lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    atomic(path,buf.getvalue().encode("utf-8-sig"))


def tables(out, rows, negatives, kept):
    def cells(r):
        q, s = r["relation"] or {}, r["scores"]
        return [r["modifier"],r["raw"],r["conjunction"],r["side"],r["local_head"],r["peer"],
                s["ilk"]["found"],q.get("head"),q.get("peer"),q.get("side"),q.get("branch"),q.get("reason"),
                r["source_ending"],s["ortak"]["match"],s["yerel"]["pair"],s["ortak"]["pair"],
                r["peer_supported"],s["yerel"]["count"],s["ortak"]["count"]]
    tsv(out/"inceleme.tsv",["zarf","bağlam","bağlaç","beklenen_yan","beklenen_baş","karşı_baş",
        "ilk","yerel","karşı","yan","dal","gerekçe","kaynak_türü","uyum","çekimli_çift","geniş_çift",
        "karşı_kaynak","çekimli_sayı","geniş_sayı"],[cells(r) for r in rows])
    tsv(out/"olumsuzluk.tsv",["konum","biçim","önce","sonra","eski_yol_kaybı","kaynak"],
        [[k,r["raw"],r["before"],r["after"],r["lost"],r["source"]] for k,r in negatives.items()])
    tsv(out/"koruma.tsv",["bağlaç","sol","sağ","baş","görev","aynı_ilişki","üç_kaynak_yolu","P317"],
        [[k,r["left"],r["right"],r["head"],r["role"],r["same"],r["triple"],r["p317"]] for k,r in kept.items()])


def summarize(out, checks):
    goal = read(HERE/"hedefler.json")
    traces = {t["position"]:t for t in lines(out/"izler.jsonl")}
    previous = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    previous_rows = {r["conjunction"]:r for r in read(RUN/"result.json")["rows"]}
    require(len(traces)==len(previous)==1220 and traces.keys()==previous.keys(), "Konum sayısı")
    for k,t in traces.items():
        require(all(t[f]==v for f,v in previous[k].items() if f not in ("shared","extension")), k)
    rows = [score(r,traces[k]["local"]) for k,r in goal["items"].items()]
    patterns = {raw:summarize_group([r for r in rows if r["raw"]==raw]) for raw in goal["patterns"]}
    matched = {m:sum(g[m]["match"]==g[m]["total"] for g in patterns.values()) for m in MODES}
    locals_found = {k:t["local"] for k,t in traces.items() if t["local"] and t["local"]["branch"]}
    extra_local = sorted(set(locals_found)-set(goal["items"]))
    other = {k:traces[k]["local"] for k in goal["other_repeats"]}
    changed = {}
    lost = []
    for k,t in traces.items():
        v = t["polarity"]
        if v and v["before"] != v["after"]:
            changed[k] = dict(added=sorted(set(v["after"])-set(v["before"])),
                              lost=sorted(set(v["before"])-set(v["after"])))
            if changed[k]["lost"]:
                lost.append(k)
    negatives = {}
    for k,info in goal["negative_items"].items():
        v = traces[k]["polarity"]
        require(v is not None, k)
        negatives[k] = dict(**info,before=info["source"] in v["before"],after=info["source"] in v["after"],
                            lost=k in lost,paths=v)
    pairs = [*goal["connections"],goal["negative_control"]]
    negative_pairs = {r["conjunction"]:dict(raw=r["raw"],heads=r["heads"],
                    both=all(negatives[k]["after"] for k in r["heads"]),
                    false_shared=bool(traces[r["conjunction"]]["shared"])) for r in pairs
                    if all(k in negatives for k in r["heads"])}
    triples, echo, kept = [], [], {}
    for k,old in goal["keep_shared"].items():
        q = traces[k]["shared"]
        src = previous_rows[k]["sources"]
        triple = bool(q and all(q[f]==old[f] and src[old[f]] in q[f+"_keys"] for f in ("left","right","head")))
        if triple:
            triples.append(k)
        p317 = None
        if k in goal["keep_317"]:
            p317 = bool(q and q["left_keys"]==old["left_keys"] and q["detail"].get("echo")
                        and q["detail"]["echo"]==old["detail"]["echo"])
            if p317:
                echo.append(k)
        kept[k] = dict(left=old["left"],right=old["right"],head=old["head"],role=old["role"],
                       same=q==old==previous[k]["shared"],triple=triple,p317=p317)
    joins = {k:t for k,t in traces.items() if t["relation"]}
    require(len(joins)==38, "Bağlaç sayısı")
    extra_shared = [k for k,v in joins.items() if v["shared"] and k not in kept]
    extensions = [k for k,v in joins.items() if v["extension"]!=previous[k]["extension"]]
    neg, count = goal["negative"],goal["counted"]
    separate = not traces[neg]["shared"] and traces[neg]["relation"]["reason"]=="ayri_eylem"
    counted = not traces[count]["shared"] and traces[count]["context"]["kind"]=="sayilan_ad"
    retained = sum(r["same"] for r in kept.values())
    preserved = (retained==7 and set(triples)==set(goal["prior_triples"]) and set(echo)==set(goal["keep_317"])
                 and separate and counted)
    totals = dict(targets=len(rows),patterns=len(patterns),stages=summarize_group(rows),matched_patterns=matched,
                  peer_supported=sum(r["peer_supported"] for r in rows), traces=len(traces),conjunctions=len(joins),
                  negatives=len(negatives),before=sum(r["before"] for r in negatives.values()),
                  after=sum(r["after"] for r in negatives.values()),lost=len(lost),changed=len(changed),
                  negative_pairs=sum(r["both"] for r in negative_pairs.values()),
                  false_shared=sum(r["false_shared"] for r in negative_pairs.values()),
                  retained=retained,prior_triples=len(triples),echo_317=len(echo),preserved=preserved,
                  separate=separate,counted=counted,extra_shared=len(extra_shared),extra_local=len(extra_local),
                  other_repeats=len(other),other_linked=sum(bool(t and t["branch"]) for t in other.values()))
    compare = dict(totals=totals,patterns=patterns,negatives=negatives,negative_pairs=negative_pairs,
                   changes=changed,lost=lost,extra_changes=sorted(set(changed)-set(negatives)),
                   added_source_pairs=[r["modifier"] for r in rows if r["scores"]["ortak"]["pair"]
                                       and not r["scores"]["yerel"]["pair"]],applied=False)
    controls = dict(checks=checks,previous=read(RUN/"kontroller.json"),retained=kept,triples=triples,echo_317=echo,
                    separate=neg,counted=count,other_repeats=other,extra_local=extra_local,extra_shared=extra_shared,
                    extension_changes=extensions,remaining=goal["other_conjunctions"],applied=False)
    tables(out,rows,negatives,kept)
    save(out/"kontroller.json",controls)
    save(out/"karsilastirma.json",compare)
    return dict(phase="P463",source_run=RUN.name,totals=totals,rows=rows,checks=checks,agent_draft=True,
                relation_gold=False,role_only=True,independent_evaluation=False,applied=False,
                sealed_test_used=False,training_applied=False,calibration_applied=False,production_changed=False,
                comparison=compare,extra_local=extra_local,extra_shared=extra_shared)
