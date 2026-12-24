"""Tam TRAIN taraması. Etiket, önceki tercih ve bağ sonucu kullanmaz."""
import gzip
import json
from collections import Counter
from context_p21 import source_view,prepare_text,signature
from boundary_p21 import boundaries
from pipeline_p21 import propose
from experiments.p417_baglam_isaretleri_archive.gozlem import observe
from experiments.p424_train_kapsam.tarama import load_cache
from .bag import FLAGS,EMPTY,words,prepare,mask,InputCheck,CachedProvider
from .dosya import save
from .hazirla import HERE,A1,TRAIN,require,read


def reason(j,mapped,edges,raw,cache):
    if j is None:
        return "eşlenmedi"
    if not mapped:
        return "sözcük dışı"
    if not edges[j]["allowed"]:
        return "sınır"
    if raw not in cache:
        return "önbellek yok"
    if not cache[raw]["search_complete"]:
        return "arama yarım"
    if not cache[raw]["candidate_keys"]:
        return "aday yok"
    return None


def sentence(sid,doc,raw,cache,excluded,checker,provider):
    plan,bounds,mapping=source_view([{"raw":w} for w in raw])
    replay=prepare_text(plan.text)
    require(plan==replay,sid)
    edges=boundaries(plan)
    values=[]
    positions={}
    for i,w in enumerate(raw):
        j=bounds[i][2]
        addr=f"{sid}/{i}"
        why="kontrol" if addr in excluded else reason(j,j in mapping,edges,w,cache)
        values.append(why)
        if why is None:
            require(mapping[j]==i,addr)
            positions[j]=addr
    # Aynı değerlendirme alanı, bütün kanallarda. Kontroller komşu olarak da kullanılamaz.
    offline={j:cache[raw[mapping[j]]] for j in positions}
    replay_words=words(replay)
    unscored={j:cache.get(w,EMPTY) for j,w in replay_words.items() if j in positions}
    pre=prepare(replay,unscored)
    checker.observations.clear()
    proposals=propose(replay,checker,provider,None)
    require(list(proposals)==list(replay_words) and len(proposals)==len(checker.observations),sid)
    after={}
    visible={}
    for (j,w),(word,b,keys) in zip(replay_words.items(),checker.observations):
        if j not in positions:
            continue
        v=proposals[j]
        require(w==word and b is not None and keys==tuple(v["candidate_keys"])==offline[j]["candidate_keys"]
                and v["search_complete"] and v["boundary"]["allowed"] and v["decision"] is None,sid)
        after[j]=dict(candidate_keys=v["candidate_keys"],search_complete=v["search_complete"])
        visible[j]=b
    post=prepare(replay,after)
    for j in positions:
        train=mask(observe(plan,offline,positions,j))
        values[mapping[j]]=[train,pre[j],post[j],visible[j]]
    require(None not in values,sid)
    return dict(sid=sid,document=doc,signature=signature(plan),positions=values)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    expected=goal["train"]
    excluded=set(goal["excluded"])
    cache,sizes=load_cache(expected,tick)
    checker=InputCheck()
    provider=CachedProvider(cache)
    seen=set()
    counts=Counter()
    held=[]
    with gzip.open(TRAIN,"rb") as source,(out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as dest:
        for n,line in enumerate(source,1):
            item=json.loads(line)
            sid=item["id"]
            require(sid and sid not in seen,sid)
            seen.add(sid)
            row=sentence(sid,item["document"],[t["raw"]for t in item["tokens"]],cache,excluded,checker,provider)
            for i,v in enumerate(row["positions"]):
                counts[v if isinstance(v,str) else "uygun"]+=1
                if v=="kontrol":
                    held.append(f"{sid}/{i}")
            dest.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")
            if n%2500==0 or n==expected["sentences"]:
                dest.flush()
                tick(f"TRAIN · {n}/{expected['sentences']} cümle · {counts['uygun']} karşılaştırılabilir konum")
    require(len(seen)==expected["sentences"] and sum(counts.values())==expected["tokens"],"TRAIN sayıları")
    save(out/"girdiler.json",dict(cache=sizes,counts=dict(counts),held=sorted(held),flags=FLAGS,
          fields=["train","pre","post","a3"],model_scored=False,applied=False))
