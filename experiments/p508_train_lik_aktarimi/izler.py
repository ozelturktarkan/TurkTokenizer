"""P21 önbelleğindeki fiziksel yollar. Konum, seçim, hedef veya kart okunmaz."""
import gzip
import json
from .bag import fold,key,catalog,lexicons,old_index,trace_form
from .hazirla import A1,HERE,REGISTRY,CACHE,QUERIES,PARENT,DELTA,read,table,require
from .dosya import save


def lines(path):
    with gzip.open(path,"rb") as f:
        for line in f:
            yield json.loads(line)


def scan(out,lock,tick):
    import bootstrap
    from typed_candidates_p21 import Analyzer
    require(lock["a1_contract_id"]==A1,"P21")
    inv=read(HERE/"preparation.json")["inventory"]
    queries={fold(r["root"]) for r in table(QUERIES)}
    entries=read(CACHE)["lexicon"]
    require(len(queries)==inv["queries"] and all(r["root"] in queries for r in entries),"Sorgu alanı")
    pairs=catalog(read(REGISTRY)["records"])
    engine=Analyzer()
    records={v[k] for v in pairs.values() for k in ("hard_id","soft_id")}
    require(len(pairs)==inv["registry_pairs"] and len(records)==16 and
            catalog([engine.rows[i] for i in sorted(records)])==pairs,"Ek kayıtları")
    # Bağlı gövdeleri veya adlaşmış kullanımları bağımsız ad kanıtına dönüştürme.
    typed,extra=lexicons(entries,queries,((e.lemma,e.pos,e.id) for e in engine.lexicon.entries))
    del engine
    require(not typed.keys() & extra.keys() and len(typed)==len(entries),"Ayrık kanıt")
    lexicon=typed|extra
    prior=old_index(lexicon)
    # P424 ile aynı birleşim. Farkta olup ana TRAIN yazımlarında bulunmayan satır kullanılmaz.
    delta={}
    for row in lines(DELTA):
        w=row["raw"]
        require(w not in delta and type(row["search_complete"]) is bool,"Fark kaydı")
        delta[w]=row
    require(len(delta)==inv["delta"],"P21 farkı")
    seen=set()
    replaced=0
    tick(f"{len(delta)} fark satırı. TRAIN ana önbelleği ve sekiz ek çifti")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n",compresslevel=3) as f:
        for row in lines(PARENT):
            w=row["raw"]
            require(w not in seen and type(row["search_complete"]) is bool,"Ana kayıt")
            seen.add(w)
            if w in delta:
                row=delta.pop(w)
                replaced+=1
            info=trace_form(row,pairs,queries,lexicon,prior)
            f.write(key(info)+"\n")
            if len(seen)%15000==0:
                tick(f"{len(seen)}/{inv['parent']} TRAIN yazımı")
    require(len(seen)==inv["parent"] and replaced+len(delta)==inv["delta"],"Yazım sayımı")
    save(out/"girdiler.json",dict(phase="P508",pairs=pairs,queries=sorted(queries),typed=len(typed),
              p21_nouns=len(extra),parent=len(seen),replaced=replaced,unused_delta=len(delta),applied=False))
