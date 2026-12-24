"""Kararlar sabitlendikten sonra ayrı TRAIN belgelerinde kaynak etiketini say."""
from collections import Counter
import gzip
import json
from .hazirla import RAW,RUN,lines,require
from .bag import family


def norm(s):
    return s.translate(str.maketrans("Iİ","ıi")).lower()


def survey(excluded,forms):
    from morphology_p21 import source_path
    docs=set()
    texts=set()
    for r in lines(RUN/"birimler.jsonl"):
        docs.add(r["code"].rpartition(".")[0])
        texts.add(tuple(norm(w["raw"]) for w in r["units"]))
    blocked={k.rsplit("/",1)[0] for k in excluded}
    used=set()
    counts=Counter()
    rows=[]
    with gzip.open(RAW,"rb") as fp:
        for line in fp:
            r=json.loads(line)
            sid,doc=r["id"],r["document"]
            tokens=r["tokens"]
            counts["sentences"]+=1
            counts["tokens"]+=len(tokens)
            if sid in blocked or doc in docs:
                continue
            text=tuple(norm(t["raw"]) for t in tokens)
            if text in texts or text in used:
                continue
            used.add(text)
            for i,t in enumerate(tokens):
                if not text[i].endswith("ken"):
                    continue
                counts["suffix"]+=1
                label=t.get("gold")
                value=source_path(label) if isinstance(label,str) else None
                entry=family(value["key"]) if value else None
                if not entry:
                    counts["other"]+=1
                    continue
                shape,tag=entry
                rows.append(dict(position=sid+"/"+str(i),document=doc,raw=t["raw"],
                    spelling="ortak" if text[i] in forms else "diğer",kind=shape[0],
                    terminal=tag,source=value["key"]))
    require(counts["sentences"]==27512 and counts["tokens"]==364498 and
            len(rows)+counts["other"]==counts["suffix"],"Ek TRAIN kapsamı")
    return dict(counts=dict(counts),rows=rows,documents=len({v["document"] for v in rows}),applied=False)
