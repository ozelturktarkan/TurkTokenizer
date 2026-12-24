"""Tek TRAIN geçişi. Kaynakla karşılaştırmadan önce altı karar dizisini kapat."""
import gzip
import json
from hashlib import sha256
from time import perf_counter, process_time
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p501_isaret_erisimi.bag import FLAGS
from experiments.p502_ortak_isaret_maliyeti.izler import units
from experiments.p502_ortak_isaret_maliyeti.bag import Forms, anchors, compare
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired, scope, infer
from experiments.p515_iyelik_uzak_bag import bag as b15
from experiments.p516_iyelik_obek_siniri import bag as b16
from experiments.p517_tamlayan_tek_yol import bag as b17
from experiments.p518_iyelik_zarf_ayrimi import bag as b18
from experiments.p519_obek_yuklem_bagi import bag as b19
from .hazirla import HERE, TRAIN, CACHE, OBS, BASE, RULES, A1, require, read
from .bag import CLASH, cycle
from .dosya import save


def stages(words,i,ps,lex):
    keys = lex[words[i]]
    p14 = infer(words,i,ps,lex)["person"]
    distant = b15.examine(words,i,ps,lex)
    p15 = b15.combine(p14,distant["signal"])["person"]
    span = b16.examine(words,i,ps,lex)
    p16 = b16.combine(p15,span)["person"]
    hint,gap = span["raw_hint"],span["gap"]
    j = i-1-gap if hint==b17.SECOND and gap>0 else i-1
    left = lex.get(words[j],[]) if j>=0 else []
    note = b17.examine(left,hint,gap,ps,keys,span["target_keys"])
    p17 = b17.combine(p16,note["signal"])["person"]
    require(p17 in ("",b17.SECOND,b17.THIRD),"Kişi")
    allowed = sorted({pair[int(p17==b17.THIRD)] for pair in ps}) if p17 else []
    local = joint = ""
    panel = bool(b18.bare_adverbs(keys))
    if panel:
        facts = b18.facts(words,i,lex,ps)
        flag = b18.decide(facts,p17,"","")["local"]
        local = facts["adv"] if flag else ""
        joint = b19.examine(words,i,lex,ps,p17,flag)["joint"]
        require(not joint or joint in keys,"P519 aday yolu")
    return dict(persons=[p14,p15,p16,p17],allowed=allowed,panel=panel,local=local,joint=joint)


def convert(keys,ctx,modes):
    row = {"votes":{k:[keys[j] for j in v["ix"]] for k,v in ctx.items() if v["ix"]}}
    for name in ("ortak","yol"):
        m = modes[name]
        row[name] = list(CLASH) if m["conflict"] else sorted(keys[j] for j in m["paths"])
    return row


def scan(out,lock,tick):
    started,cpu = perf_counter(),process_time()
    require(lock["a1_contract_id"]==A1,"P21")
    goal = read(HERE/"hedefler.json")
    exp = goal["expected"]
    base = read(BASE/"girdiler.json")
    held = read(BASE.parents[1]/"hedefler.json")["samples"]
    lex = {r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    cache = {w:dict(candidate_keys=tuple(ks),search_complete=True) for w,ks in lex.items()}
    pairs = {w:ps for w,ks in lex.items() if (ps:=[list(p) for p in paired(ks) if scope(p[0])])}
    require(pairs==base["pairs"] and len(lex)==base["complete"],"P514 çiftleri")
    forms = Forms(read(RULES)["branches"])
    rules = Rules()
    require(sorted(forms.specs)==goal["branches"] and list(FLAGS)==goal["flags"],"P501 işaretleri")
    cache_s = perf_counter()-started
    order = sha256()
    skipped = {}
    batches,rows = [],[]
    totals = dict(tokens=0,eligible=0,traced=0,panel=0,overlap=0,outside_mask=0,linked=0,shared=0)
    branch_s = person_s = 0.0
    tick("P502 ortak dalları ve P514–P519 kişi ve zarf aşamaları")
    with (OBS/"izler.jsonl").open(encoding="utf-8-sig") as marks:
        for n,(doc,v) in enumerate(zip(stream(TRAIN),map(json.loads,marks),strict=True),1):
            sid = doc["id"]
            words = [t["raw"] for t in doc["tokens"]]
            fingerprint(order,sid,words)
            require(sid==v["sid"] and doc["document"]==v["document"],sid)
            seq = units(sid,words,v,cache)
            totals["tokens"] += len(words)
            records = []
            for i,u in enumerate(seq):
                raw,a,ok = words[i],u["address"],u["word"]
                if a in held:
                    skipped[a] = raw
                personal = raw in pairs and a not in held
                branch = None
                if ok:
                    totals["eligible"] += 1
                    t = perf_counter()
                    full,possible = forms.collect(seq,i,v["positions"][i][0])
                    if full or possible:
                        ctx = anchors(seq,i,possible,rules)
                        if ctx:
                            branch = convert(u["keys"],ctx,compare(full,ctx))
                    branch_s += perf_counter()-t
                if not personal and not branch:
                    if ok:
                        rows.append(None)
                    continue
                row = dict(i=i,raw=raw,eligible=ok,votes={},ortak=[],yol=[],persons=[],
                           allowed=[],panel=False,local="",joint="")
                if branch:
                    totals["linked"] += 1
                    row.update(branch)
                if personal:
                    t = perf_counter()
                    row.update(stages(words,i,pairs[raw],lex))
                    person_s += perf_counter()-t
                    totals["traced"] += 1
                    totals["panel"] += int(row["panel"])
                    totals["overlap"] += int(ok)
                    totals["outside_mask"] += int(not ok)
                    totals["shared"] += int(bool(branch))
                records.append(row)
                if ok:
                    rows.append(row)
            batches.append(dict(sid=sid,records=records))
            if n%5000==0 or n==exp["sentences"]:
                tick(f"TRAIN · {n}/{exp['sentences']} cümle · {len(rows)} uygun konum")
    totals.update(sentences=n,excluded=len(skipped))
    require(all(totals[k]==exp[k] for k in totals if k in exp) and skipped==held and
            len(rows)==exp["eligible"] and order.hexdigest()==base["order"],"Tarama kapsamı")
    shared_s = perf_counter()-started
    tick("Altı koşul, tam ve artımlı karşılaştırma, başlangıca dönüş")
    timing = cycle(rows)
    t = perf_counter()
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n",compresslevel=3) as f:
        for batch in batches:
            f.write(json.dumps(batch,ensure_ascii=False,separators=(",",":"))+"\n")
    timing.update(shared_s=shared_s,cache_s=cache_s,branch_s=branch_s,person_s=person_s,
                  write_s=perf_counter()-t,wall_s=perf_counter()-started,cpu_s=process_time()-cpu)
    save(out/"girdiler.json",dict(phase="P520",source_run=BASE.name,**totals,timing=timing,
                                  applied=False,model_scored=False))
