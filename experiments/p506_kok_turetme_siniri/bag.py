"""TDK eşlemesini yalnız P21 üzerindeki fiziksel türetme sınırlarında kur."""
import json
from collections import defaultdict
from experiments.p504_tdk_on_sozluk_istem.bag import fold
from experiments.p504_tdk_on_sozluk_istem.sozluk import POS

CORE={"N_AGENT":"NOUN","N_NESS_PLACE":"NOUN","A_NESS":"NOUN","RELATED":"ADJ",
      "WITH":"ADJ","WITHOUT":"ADJ"}
EXTENDED={"VN_MA":{"NOUN"},"PART_AN":{"ADJ","NOUN"},"PART_AOR":{"ADJ","NOUN"},"ZERO_NOUN":{"NOUN"}}
VOWELS="aeıioöuü"


def key(path):
    return json.dumps(path,ensure_ascii=False,separators=(",",":"))


def dictionary(entries):
    index=defaultdict(list)
    for row in entries:
        w=fold(row["query"])
        for h in row["headwords"]:
            if fold(h["headword"])!=w:
                continue
            for tag in h["tags"]:
                if tag in POS:
                    index[w,POS[tag]].append((str(h["id"]),h.get("ozel_mi","?")))
    return dict(index)


def spelling(stem,rest,rules):
    stem=fold(stem)
    yield stem,"doğrudan"
    if stem.endswith("ğ") and rest and fold(rest)[0] in VOWELS and rules:
        yield stem[:-1]+"k","k → ğ"


def boundaries(raw,path,index):
    """Çekim başlarsa kesmeyi durdur. Her kayıt özgün aday anahtarını saklar."""
    root,kind,events,end=json.loads(path["key"])
    pieces=path["parts"]
    if not pieces or pieces[0]["kind"]!="ROOT" or path.get("inherited_events"):
        return []
    if any(p["kind"]!="AFFIX" for p in pieces[1:]) or kind=="PROPN":
        return []
    if "".join(p["surface"] for p in pieces)!=raw:
        return []
    i=1
    stem=pieces[0]["surface"]
    rules=()
    marks=[]
    extended=False
    hits=[]
    for n,(mid,out) in enumerate(events):
        if mid in CORE:
            if out!=CORE[mid]:
                break
        elif out in EXTENDED.get(mid,set()):
            extended=True
        else:
            break
        if mid=="ZERO_NOUN":
            if not marks or events[n-1][1]!="ADJ":
                break
        else:
            if i>=len(pieces) or pieces[i]["morpheme_id"]!=mid or not pieces[i]["surface"]:
                break
            stem+=pieces[i]["surface"]
            rules=pieces[i].get("realization_rules",())
            i+=1
        marks.append(mid)
        rest=raw[len(stem):]
        if not events[n+1:] and end!=out:
            continue
        for lemma,change in spelling(stem,rest,rules):
            entries=index.get((lemma,out),())
            if not entries or lemma==root:
                continue
            flags=sorted({flag for _,flag in entries})
            hits.append(dict(lemma=lemma,pos=out,ids=sorted({v for v,_ in entries}),flags=flags,
                       tier="özel" if "1" in flags else "geniş" if extended else "dar",
                       stem=stem,rest=rest,change=change,consumed=marks.copy(),
                       view=key([lemma,out,events[n+1:],end])))
    return hits


def shape(raw,paths,index):
    nodes={}
    for p in paths:
        row=nodes.setdefault(p["key"],dict(routes=0,links=[]))
        row["routes"]+=1
        for hit in boundaries(raw,p,index):
            if hit not in row["links"]:
                row["links"].append(hit)
    return nodes


def features(encoded):
    events=json.loads(encoded)[2] if encoded else []
    return [mid for mid,_ in events]


def cues(left,right,nodes,left_keys):
    tags=[]
    if any("TAM_IMP" in features(k) for k in nodes):
        tags.append("emir adayı")
        if any("CASE_DAT" in features(k) for k in left_keys):
            tags.append("solda yönelme adayı")
    if left and left[:1].isupper():
        tags.append("sol büyük harf")
    if right and right[:1].isupper():
        tags.append("sağ büyük harf")
    if right in (".","!","?"):
        tags.append("son noktalama")
    return tags
