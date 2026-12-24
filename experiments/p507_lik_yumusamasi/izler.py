"""Etiket ve kontrol gruplarını açmadan aynı 71 yazımın fiziksel yollarını oku."""
import gzip
from collections import Counter
from .hazirla import HERE,RUN,A1,REGISTRY,read,require
from .bag import key,catalog,inspect_path
from .dosya import save


def scan(out,lock,tick):
    import bootstrap
    from typed_candidates_p21 import Analyzer
    require(lock["a1_contract_id"]==A1,"P21")
    samples=read(HERE/"hedefler.json")["samples"]
    cache=read(RUN/"girdiler.json")
    entries={(e["root"],e["pos"]):e for e in cache["lexicon"]}
    pairs=catalog(read(REGISTRY)["records"])
    require(len(pairs)==8,"Ek sayısı")
    engine=Analyzer()
    records={v[k] for v in pairs.values() for k in ("hard_id","soft_id")}
    require(len(records)==16 and catalog([engine.rows[i] for i in sorted(records)])==pairs,
            "Yüklü P21 ile kilitli ek kayıtları farklı")
    tick("Sekiz ek çifti doğrulandı. P21 yüzey parçaları ve kayıt kimlikleri")
    forms={}
    for i,raw in enumerate(sorted(set(samples.values())),1):
        stored=cache["forms"][raw]
        fresh=engine.candidates(raw)
        counts=Counter(p["key"] for p in fresh["paths"])
        require(fresh["raw"]==raw and fresh["search_complete"] and stored["complete"] and
                dict(counts)=={k:v["routes"] for k,v in stored["nodes"].items()},
                "P506 ile aday veya fiziksel yol sayısı farklı · "+raw)
        traces=[]
        for path in fresh["paths"]:
            traces.extend(inspect_path(raw,path,pairs,entries))
        forms[raw]=dict(routes=dict(counts),traces=traces)
        if i%20==0 or i==len(set(samples.values())):
            tick(f"Ek yüzeyleri · {i}/71 yazım")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8") as f:
        for addr,raw in samples.items():
            f.write(key(dict(address=addr,raw=raw))+"\n")
    save(out/"girdiler.json",dict(phase="P507",pairs=pairs,forms=forms,queries=cache["queries"],applied=False))
