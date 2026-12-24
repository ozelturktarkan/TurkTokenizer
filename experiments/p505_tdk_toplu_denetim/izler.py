"""Adayları değiştirmeden P21 sözlüğü ile sınırlı yazım karşılaştırması."""
import gzip
import json
from collections import defaultdict
from .hazirla import HERE, A1, TRAIN, read, require
from .bag import compact, context, nominal, variants, fold
from .dosya import save


def scan(out,lock,tick):
    import bootstrap
    from typed_candidates_p21 import Analyzer,normal
    require(lock["a1_contract_id"]==A1,"P21")
    plan=read(HERE/"hedefler.json")
    entries=read(HERE/"inceleme.json")["entries"]
    samples={**plan["focus"],**plan["contrast"]}
    wanted=defaultdict(list)
    for addr in samples:
        sid,i=addr.split("/")
        wanted[sid].append(int(i))
    words=set(plan["queries"])|{v["query"] for v in entries}
    types={k:set() for k in words}
    analyzer=Analyzer()
    for lex in analyzer.replay_lexemes.values():
        lemma=fold(lex.lemma)
        if lemma in types:
            types[lemma].add(normal(lex.pos))
    tick(f"P21 · {len(types)} madde başı ve {len(samples)} doğal konum")
    probes={}
    seen=set()
    with gzip.open(TRAIN,"rb") as src,gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8") as dst:
        for line in src:
            row=json.loads(line)
            sid=row["id"]
            if sid not in wanted:
                continue
            sent=[v["raw"] for v in row["tokens"]]
            for i in wanted.pop(sid):
                addr=f"{sid}/{i}"
                raw=sent[i]
                require(raw==samples[addr] and addr not in seen,addr)
                seen.add(addr)
                forms=variants(raw,entries)
                for form in forms.values():
                    if form not in probes:
                        item=analyzer.candidates(form)
                        probes[form]=dict(complete=item["search_complete"],keys=sorted({p["key"] for p in item["paths"]}))
                dst.write(compact(dict(address=addr,raw=raw,forms=forms,nominal=nominal(raw,entries),
                                       **context(sent,i)))+"\n")
            if not wanted:
                break
    require(seen==set(samples) and not wanted,"Doğal konumlar")
    save(out/"girdiler.json",dict(lexicon={w:sorted(types[w]) for w in sorted(words)},
         probes=probes,applied=False))
