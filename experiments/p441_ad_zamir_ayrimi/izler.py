"""İlk geçiş. P440 çiftleri ve kayıtlı P21 adayları. Kaynak tercihlerini açmaz."""
from collections import defaultdict
import json
from .hazirla import HERE, RUN, OLD_RUN, CACHE, DELTA, REGISTRY, lines, read, require
from .ayrim import decide


def write(f,obj):
    f.write(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n")


def load_owners(needed,tick):
    # Sınırlı ilgi kaydı, hem ad hem zamir için kayıtlı. Sözlük türünü zorla değiştirme.
    restricted={r["id"]:rule["value"] for r in read(REGISTRY)["records"]
                if r.get("template_kind")=="SUPPLETIVE" and r.get("morpheme_ids")==["CASE_GEN"]
                and {"NOUN","PRON"}<=set(r.get("input_pos",[]))
                for rule in r.get("left_constraints",[])
                if rule.get("field")=="lexeme" and rule.get("op")=="in"}
    require(restricted,"Özel ilgi kaydı")
    sizes=read(HERE/"preparation.json")["inventory"]["cache"]
    cache={}
    for origin,path in (("parent",CACHE),("delta",DELTA)):
        count=0
        for row in lines(path):
            count+=1
            w=row["raw"]
            if w not in needed or (origin=="delta" and w not in cache):
                continue
            witnesses=defaultdict(list)
            for candidate in row["paths"]:
                k=candidate["key"]
                parts=candidate.get("parts") or []
                last=parts[-1] if parts else {}
                rid=last.get("record_id")
                ok=(last.get("morpheme_id")=="CASE_GEN" and rid in restricted
                    and json.loads(k)[0] in restricted[rid])
                witnesses[k].append((rid,ok))
            # Tek bir uygun fiziksel yorum yeterli değil. Alternatif lisans varsa ek kanıtı kullanma.
            special={k:sorted({v[0] for v in ws}) for k,ws in witnesses.items() if all(v[1] for v in ws)}
            cache[w]=dict(keys=set(witnesses),complete=row["search_complete"],special=special)
        require(count==sizes[origin],origin)
        tick(f"{origin} · {count} kayıt")
    return cache


def score(edge,raw,cache,unit=None):
    entry=cache.get(raw,{})
    if unit is None:
        keys=entry.get("keys",set())
        complete=entry.get("complete",False)
        require(not edge["live"] or complete and keys,"TRAIN tamlayan önbelleği")
    else:
        require(raw==unit["raw"],"Tasarım yazımı")
        keys=set(unit["keys"] if "keys" in unit else unit["candidate_keys"])
        complete=unit["complete"] if "complete" in unit else unit["search_complete"]
    special=entry.get("special",{}) if entry.get("complete") and entry["keys"]==keys else {}
    trace=decide(edge["after"],edge["gate"],keys,complete,special)
    trace["licenses"]={l:special[l] for l,_ in trace["special"]}
    return dict(gate=edge["gate"],**trace)


def scan(out,tick):
    needed={r["raw"][0] for r in lines(RUN/"train.jsonl") if r["live"]}
    old={r["case"]:r for r in lines(OLD_RUN/"tasarim.jsonl")}
    for row in old.values():
        needed.update(u["raw"] for u in row["units"])
    needed.update(r["raw"][0] for r in lines(RUN/"tasarim.jsonl"))
    cache=load_owners(needed,tick)
    controls=read(HERE.parent/"p417_baglam_isaretleri_archive/summary.json")["controls"]
    blocked=set(controls["spelling"]+controls["no_native_path"])
    require(len(blocked)==55,"Kontrol grupları")
    tick("TRAIN · bütün P440 bağlantıları")
    with (out/"train.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for r in lines(RUN/"train.jsonl"):
            require(blocked.isdisjoint(r["addresses"]),"Ayrılmış konum")
            trace=score(r,r["raw"][0],cache)
            write(f,dict(addresses=r["addresses"],raw=r["raw"],signature=r["signature"],slot=r["slot"],**trace))
    tick("P439 ve P440 · önceki tasarım çiftleri")
    with (out/"tasarim.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for r in lines(RUN/"onceki.jsonl"):
            prior=old[r["case"]]
            edges=[]
            for e in r["edges"]:
                u=prior["units"][e["i"]]
                scores=score(e,u["raw"],cache,u)
                edges.append(dict(slot=[e["i"],e["j"]],**scores))
            write(f,dict(case=r["case"],text=prior["text"],edges=edges))
        for r in lines(RUN/"tasarim.jsonl"):
            edges=[]
            if r["edge"]:
                scores=score(r["edge"],r["raw"][0],cache,r["units"][0])
                edges.append(dict(slot=[0,1],**scores))
            write(f,dict(case=r["id"],text=" ".join(r["raw"]),edges=edges))
