"""İki P416 dalı alternatif hipotezlerdir. Adaylar ve P451 bağlantısı sabit kalır."""
import json
from .hazirla import require

DEN="K19.2"
VERB="K19.3"
NOUN="ad"
FLAGS={"K19.2":["islem_adi_bagi","addan_fiil_kaniti"],
       "K19.3":["islem_adi_bagi","dogrudan_fiil_tabani_kaniti"]}


def lower(word):
    return word.translate(str.maketrans("Iİ","ıi")).lower()


def project(rules,pos,u):
    role=u["role"]
    active=(u["complete"] and role in {"K08.1","K08.2","object"}
            and any(link["role"]==role and link["anchor"]["keys"] for link in u["links"])
            and bool(u["supported"]) and pos not in rules.controls)
    branches={b:[] for b in FLAGS}
    if active:
        require(set(u["supported"])<=set(u["kept"])<=set(u["keys"]),pos)
        for b,signals in FLAGS.items():
            # Bir koşullu uyum sorgusu, işaretin gerçekten gözlendiği iddiası taşımaz.
            res=rules.review(pos,u["supported"],signals,source="P452 geliştirme")
            require(not res["applied"] and [r["code"] for r in res["branches"]]==[b],b)
            branches[b]=sorted(res["branches"][0]["compatible"])
    used=branches[VERB]+branches[DEN]
    require(len(set(used))==len(used),pos)
    return dict(active=bool(active),branches=branches,other=sorted(set(u["supported"])-set(used)),
                kept=u["kept"],role=role,applied=False)


def split_path(path,raw):
    parts=path["parts"]
    root,pos,events,end=json.loads(path["key"])
    require(parts[0]["kind"]=="ROOT" and parts[0]["lemma"]==root and parts[0]["root_pos"]==pos
            and "".join(t["surface"] for t in parts)==raw and end=="NOUN"
            and [t["morpheme_id"] for t in parts[1:]]==[v[0] for v in events],raw)
    start=1+next(i for i,v in enumerate(events) if v[0]=="VN_MA")
    return dict(key=path["key"],analysis=path["analysis_id"],lexeme=parts[0]["lexeme_id"],
                pieces=[v["surface"] for v in parts],base="".join(v["surface"] for v in parts[:start]),
                outer=[[v["record_id"],v["morpheme_id"],v["surface"]] for v in parts[start:]])


def pairable(branches,parts):
    def shapes(b):
        return {(p["base"],tuple(map(tuple,p["outer"]))) for p in parts if p["key"] in branches[b]}
    return bool(shapes(DEN)&shapes(VERB))


def roots_for(branches):
    return {b:{json.loads(k)[0] for k in keys} for b,keys in branches.items()}


def relative(key,roots):
    """Aynı fiil tabanından başka bir ek zinciri ya da ad kökünün yalın/çekimli görünümü."""
    root,pos,events,end=json.loads(key)
    if any(m=="VN_MA" for m,_ in events):
        return None
    if pos=="VERB" and root in roots[VERB] and not any(m=="MAKE" for m,_ in events):
        side=VERB
    elif pos=="NOUN" and root in roots[DEN]:
        if events[:1]==[["MAKE","VERB"]]:
            side=DEN
            events=events[1:]
        elif end=="NOUN" and all(n=="-" for _,n in events):
            side=NOUN
        else:
            return None
    else:
        return None
    return dict(side=side,chain=json.dumps([events,end],ensure_ascii=False,separators=(",",":")))


def classify(keys,roots):
    matches={k:item for k in keys if (item:=relative(k,roots))}
    sides={item["side"] for item in matches.values()}
    chains={b:{v["chain"] for v in matches.values() if v["side"]==b} for b in FLAGS}
    # Farklı bir okuma veya birden çok ek dizisi varsa tanık tek anlamlı sayılmaz.
    definite=(len(matches)==len(set(keys)) and len(sides)==1
              and len({v["chain"] for v in matches.values()})==1)
    return dict(matches=matches,exclusive=next(iter(matches.values())) if definite else None,
                shared=sorted(chains[DEN]&chains[VERB]),total=len(set(keys)))


def allowed(row,excluded,spellings):
    return (row["role"]=="ranker_fit" and row["eligible"] and row["word"] and row["complete"]
            and row["alignment"]=="exact" and row["address"] not in excluded and
            bool(row["signature"]) and lower(row["raw"]) not in spellings)


def independent(row,doc,signature):
    return row["document"]!=doc and row["signature"]!=signature


def decide(branches,paired,votes):
    """Yalnız destek eğilimi. Her dalın özgün anahtarları korunur."""
    counts={}
    for side in (*FLAGS,NOUN):
        rows=[v for v in votes if v["side"]==side]
        counts[side]=dict(forms=len({lower(r["raw"]) for r in rows}),docs=len({r["doc"] for r in rows}),
                          chains=len({r["chain"] for r in rows}),signatures=len({r["signature"] for r in rows}),
                          occurrences=len(rows))
    def answer(reason,b=None):
        return dict(reason=reason,branch=b,key=branches[b][0] if b else None,counts=counts)
    if not all(branches.values()):
        return answer("tek_yol" if any(branches.values()) else "yol_yok")
    if not paired or any(len(keys)!=1 for keys in branches.values()):
        return answer("eslesmeyen_yollar")
    observed=[b for b in FLAGS if counts[b]["forms"]]
    if len(observed)>1:
        return answer("celiski")
    if not observed:
        return answer("ayirici_yok")
    side=observed[0]
    if any(counts[side][k]<2 for k in ("forms","docs","chains","signatures")):
        return answer("az_tanik")
    if side==DEN and not counts[NOUN]["forms"]:
        return answer("ad_tanigi_yok")
    return answer("egilim",side)
