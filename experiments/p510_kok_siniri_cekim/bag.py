"""Fiziksel ek sınırını kanıtla. Çekim alanları hiçbir zaman özgün anahtarın yerine geçmez."""
import json
from functools import lru_cache
from experiments.p506_kok_turetme_siniri.bag import fold,key,VOWELS


@lru_cache(maxsize=16384)
def unpack(k):
    root,pos,events,end=json.loads(k)
    return root,pos,tuple((mid,out) for mid,out in events),end


def split_trace(raw,t,pairs):
    root,pos,events,end=unpack(t["original"])
    n=int(t["cut"])
    if not 0<n<len(events):
        raise ValueError("Türetme sınırı")
    pair=pairs[t["record"]]
    if (pos=="PROPN" or t["mid"]!=pair["mid"] or events[n-1]!=(t["mid"],"NOUN")
            or pair["hard_id"]!=t["partner"] or fold(t["suffix"])!=pair["soft"]
            or not t["rest"] or fold(t["rest"])[0] not in VOWELS
            or t["base"]+t["suffix"]+t["rest"]!=raw):
        raise ValueError("Fiziksel ek izi")
    word=fold(t["base"])+pair["hard"]
    if word!=t["word"] or word==root or key([word,"NOUN",events[n:],end])!=t["candidate"]:
        raise ValueError("Türetme sonrası olay veya son tür değişmiş")
    return dict(root=root,pos=pos,prefix=events[:n],tail=events[n:],end=end)


@lru_cache(maxsize=16384)
def axes(view):
    """Tüm olaylar, ara türler ve son tür kesin eşitlik için ayrıca tutulur."""
    word,pos,tail,end=unpack(view)
    if pos!="NOUN":
        raise ValueError("Beklenmeyen ad görünümü")
    poss=tuple(m for m,_ in tail if m.startswith("POSS_"))
    case=tuple(m for m,_ in tail if m.startswith("CASE_"))
    other=tuple((m,v) for m,v in tail if not m.startswith(("POSS_","CASE_")))
    return (word,pos),poss,case,other,end,tail


def dimensions(views):
    rows=[axes(v) for v in views]
    if not rows:
        return dict(person=False,case=False,other=False,ending=False,complex=False)
    if len({r[0] for r in rows})>1:
        raise ValueError("Farklı adlar aynı çekim karşılaştırmasına girdi")
    return dict(person=len({r[1] for r in rows})>1,case=len({r[2] for r in rows})>1,
                other=len({r[3] for r in rows})>1,ending=len({r[4] for r in rows})>1,
                complex=len({(r[5],r[4]) for r in rows})>1)


def alternatives(edges,original):
    return {v for k,v in edges if k==original}


def compare(edges,keys,gold,choice):
    """Hem sınır hem zincir eşitliğinde yalnız izde görülen doğrudan bağlantıya güven."""
    if choice and choice not in keys:
        raise ValueError("Eski seçim listede yok")
    views={v for _,v in edges}
    if views.intersection(keys) or any(k not in keys for k,v in edges):
        raise ValueError("P509 özgün ve ek yolları")
    direct=alternatives(edges,gold)
    anchors=direct | ({gold} if gold in views else set())
    picked=alternatives(edges,choice) if choice else set()
    if not views:
        scope="kanıt yok"
    elif direct:
        scope="kaynak yolundan"
    elif gold in views:
        scope="hedef ek okuma"
    elif gold in keys:
        scope="yalnız başka yoldan"
    else:
        scope="hedef bağlantısız"
    if len(direct)>1 or len(picked)>1:
        raise ValueError("Tek özgün yol için farklı sınırlar")
    if not choice:
        decision="öneri yok"
    elif choice==gold:
        decision="tam anahtar"
    elif gold in picked:
        decision="seçimden hedefe sınır farkı"
    elif direct & picked:
        decision="ortak görünüm, farklı taban"
    elif anchors and picked:
        decision="çekim zinciri farklı"
    else:
        decision="bağlantı yok"
    diff=dimensions(views)
    competing=views-anchors if anchors else set()
    return dict(scope=scope,available=gold in keys,active=bool(views),direct=bool(direct),
                anchor=bool(anchors),anchor_views=sorted(anchors),
                boundary_only=bool(direct and not competing),additional_tail=bool(competing),
                distinct=len(views),candidate_count=len(keys),**diff,
                decision=decision,selected=bool(choice),exact=bool(choice and choice==gold),
                kept=bool(choice and choice in keys),selected_view=next(iter(picked),""),
                split_hit=gold in picked,shared=bool(choice and choice!=gold and direct & picked),
                rewrite_risk=bool(choice==gold and picked and gold not in picked),
                indirect_risk=bool(choice==gold and views and not picked))
