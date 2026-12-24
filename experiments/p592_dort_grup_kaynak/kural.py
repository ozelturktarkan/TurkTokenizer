"""Bağlama bağlı karşıt çözümlemeler. Ölçüm ve inceleme listelerini okumaz."""
from experiments.p587_dort_grup.kural import Word, PL, P3, GEN, ACC, DAT, LOC, root
from .hazirla import ARMS

PPL = "POSS_3_PLUR"
PAIR_LOCK = "ikileme kontrolü"
STOP = {".","?","!","…",",",";",":"}


def group(t,q):
    if root(t)!=root(q):
        return "root"
    if (t.pos,t.end)!=(q.pos,q.end):
        return "pos"
    return "suffix"


def gen_name(w):
    # Bazı özel adlarda komşu BPE'ye döndüğü için kesmeyi de denetle.
    parts = w.form.replace("’","'").rsplit("'",1)
    return (w.pos=="PROPN" and w.has(GEN)) or (w.raw.istitle() or w.raw[:1].isupper()) and (
        len(parts)==2 and parts[0] and parts[1] in {"ın","in","un","ün","nın","nin","nun","nün"})


def coordinated(left):
    for i,w in enumerate(left[:3]):
        if not gen_name(w) or any(v.end!="ADJ" for v in left[:i]):
            continue
        for j in range(i+1,min(i+4,len(left)-1)):
            name = left[j+1]
            if left[j].form=="ve" and (name.pos=="PROPN" or name.raw.istitle()):
                return True
            if not (left[j].pos=="PROPN" or left[j].raw.istitle()):
                break
    return False


def support(t,q,left,right):
    """2 güçlü, 1 karşılaştırma amaçlı okuma, 0 yetersiz kanıt."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    kind = group(t,q)
    if kind=="root" and t.pos==q.pos=="VERB" and t.end==q.end:
        # Sözlüksel kök ve çatı eki ayrıştığında geri kalan çekim değişmemeli.
        if (q.p.chain==(("VOICE_CAUS","VERB"),)+t.p.chain and root(t)==root(q)+"t"
                and t.has("TAM_PROG1") and t.finite and r.raw=="?" and
                (l.end in ("ADJ","ADV") or l.has("VOICE_PASS") and l.has("TAM_AOR"))):
            return 1,"tarz bildiren öğe ve soruda ekli ettirgen okuması"
        if (q.p.chain==(("VOICE_PASS","VERB"),)+t.p.chain
                and root(t) in {root(q)+v+"n" for v in "ıiuü"} and t.has("CONV_KEN")
                and t.has("POLARITY_NEG") and l.nominal and r.has(LOC) and root(s)=="var"):
            return 1,"karşıt varlık ifadesinde edilgen çözümleme olasılığı"
    if kind=="pos":
        if t.pos==t.end=="ADJ" and q.pos==q.end=="NOUN" and not t.tags and not q.tags:
            if (l.has(GEN) and root(r)=="ol" and r.has("VN_MA") and r.has(P3) and r.has(DAT)
                    and s.nominal and u.has("CONV_ARAK")):
                return 1,"tamlayan ile iyelikli olma yapısı arasında ad yüklemi olasılığı"
            if (l.has(ACC) and root(t)=="yok" and root(r)=="say" and r.finite
                    and (not s.raw or s.raw in STOP)):
                return 1,"belirtmeli nesne ve yok saymak kalıbı"
        if (t.pos==t.end==q.end=="NOUN" and q.pos=="ADJ" and t.tags==(PL,"CASE_INS")
                and q.p.chain==(("ZERO_NOUN","NOUN"),)+t.p.chain and l.end=="ADJ"
                and r.pos=="PRON" and s.has(LOC)):
            return 1,"araç ekli çoğul ad öbeğinde adlaşmış sıfat olasılığı"
    if kind=="suffix" and t.end=="NOUN":
        if (t.pos=="VERB" and t.tags[-3:]==("VN_MA",PL,P3)
                and q.p.chain==t.p.chain[:-1]+((PPL,"-"),) and coordinated(left)):
            return 2,"sıralı özel ad tamlayanı ve eylem adında çoğul sahip"
        if (t.pos=="NOUN" and t.tags==(PL,P3) and q.tags==(PPL,) and l.end=="ADV"
                and any(w.form.startswith("birbir") for w in left[1:5])
                and (r.finite or r.has(PL)) and (not s.raw or s.raw in STOP)):
            return 1,"işteş zamir ve cümle sonundaki başta dağıtımlı iyelik olasılığı"
    return 0,"ayırıcı kanıt yok"


def pair_evidence(t,left,right):
    """İki eş sıfatın ardından araya sözcük giren eylem bağını ara."""
    if t.pos!=t.end or t.pos!="ADJ" or t.tags:
        return 0,""
    def same(w):
        return w.form==t.form and w.key==t.key
    front = bool(right and same(right[0]))
    back = bool(left and same(left[0]))
    if front==back:
        return 0,""
    if front and len(right)>1 and same(right[1]) or back and len(left)>1 and same(left[1]):
        return 0,""
    tail = right[1:] if front else right
    for i,w in enumerate(tail[:5]):
        if w.raw in STOP or w.pos=="CONJ":
            break
        if w.part or w.finite or w.starts("CONV_"):
            if i>=1 and w.has("PART_AN") and all(x.raw.isalpha() for x in tail[:i]):
                return 2,"ikilemeden sonra araya nesne alan sıfat-fiil"
            if i>=2 and w.finite and any(x.nominal for x in tail[:i]):
                return 1,"ikileme ve araya ad giren çekimli eylem"
            break
    return 0,""


def decide(t,ids,paths,left,right,sl,sr,lock):
    pair = lock==PAIR_LOCK
    choices = []
    for k,seq in paths.items():
        if k==t.key:
            continue
        q = Word(t.raw,k)
        if pair:
            if root(t)!=root(q) or q.tags or q.pos!=q.end or q.end!="ADV":
                continue
            local = pair_evidence(t,left,right)
            wide = pair_evidence(t,sl,sr)
        elif lock:
            continue
        else:
            local = support(t,q,left,right)
            wide = support(t,q,sl,sr) if (sl,sr)!=(left,right) else local
        if local[0] or wide[0]:
            choices.append((k,"repeats" if pair else group(t,q),local,wide))
    result = {}
    for arm in ARMS:
        v = dict(arms=[],key=t.key,alt="",ids=[],strength=0,reason="ayırıcı kanıt yok",
                 mode="erteleme",family="",hint=False,partner="")
        result[arm] = v
        if lock and not pair:
            v.update(mode="koruma",reason=lock)
            continue
        supported = []
        for k,kind,local,wide in choices:
            hint = arm=="genis" and wide[0]>local[0]
            score,reason = wide if hint else local
            if score:
                supported.append((k,kind,score,reason,hint))
        if len(supported)!=1:
            if supported:
                v.update(reason="birden çok destekli rakip")
            elif pair:
                v.update(reason="ikilemede ortak tür değişimi kanıtlanmadı")
            continue
        k,kind,score,reason,hint = supported[0]
        v.update(alt=k,family=kind,strength=score,reason=reason,hint=hint)
        if arm=="dar" and score<2:
            v.update(mode="zayıf")
        elif not ids or ids not in paths.get(t.key,[]) or len(paths[k])!=1 or not paths[k][0]:
            v.update(mode="belirsiz yol")
        elif paths[k][0]==ids or any(paths[k][0] in seq for other,seq in paths.items() if other!=k):
            v.update(mode="ortak dizi")
        else:
            v.update(arms=[arm],mode="öneri",ids=paths[k][0])
    return result


def bind_pairs(trace):
    """İkili değişim için iki sözcüğün de karşılıklı önerisi olmalı."""
    for arm in ARMS:
        votes = {j:d["decisions"][arm] for j,d in trace.items()}
        paired = {}
        for j,v in votes.items():
            if not v["arms"] or v["family"]!="repeats":
                continue
            peer = trace[j]["peer"]
            w = votes.get(peer)
            if (w and w["arms"] and w["family"]=="repeats" and peer!=j and trace[peer]["peer"]==j
                    and w["key"]==v["key"] and w["alt"]==v["alt"]):
                paired[j] = peer
        for j,v in votes.items():
            if v["arms"] and v["family"]=="repeats":
                if j in paired:
                    v.update(partner=paired[j])
                else:
                    v.update(arms=[],ids=[],mode="erteleme",reason="ikilemenin diğer öğesi uygun değil")
