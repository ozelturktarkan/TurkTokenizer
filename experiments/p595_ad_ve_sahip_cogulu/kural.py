"""Tamlayan kişi ve sayısını, adın çoğul ekinden ve adlaşma yolundan ayrı tut."""
from experiments.p594_karsit_baglam.kural import (
    Word, PL, P2, P3, PPL, GEN, ACC, DAT, DIK, INS, STRONG, WEAK, REVIEW, HOLD,
    NOUN_FORMS, EMPTY, evidence_for as local_signal, owner, compatible
)
from experiments.p590_fiil_ve_token.kural import noun_pair
from .hazirla import ARMS

PERSON = {P2,P3,PPL}


def poss(w):
    found = [s for s in w.tags if s.startswith("POSS_")]
    return found[0] if len(found)==1 else ""


def frame(w):
    """Yalnız bir iyelik etiketini maskele. Geçişler ve ek sırası kimliğin parçası."""
    if not w.key or w.end!="NOUN" or poss(w) not in PERSON:
        return None
    return (w.p.root,w.pos,tuple(("*" if tag in PERSON else tag,dest)
                                 for tag,dest in w.p.chain),w.end)


def same_head(t,q):
    first = frame(t)
    return first is not None and first==frame(q)


def evidence_for(t,left,right,after=()):
    base = local_signal(t,left,right,after)
    if base[1] or not (t.pos==t.end=="NOUN" and t.tags in NOUN_FORMS):
        return base
    # En çok bir yalın sıfatı aş. Yalnız açık kişi zamiri ve ilgi eki varsa.
    if len(left)>=2 and left[0].pos==left[0].end=="ADJ" and not left[0].tags:
        source = left[1]
        role = owner(source)
        if role and source.pos=="PRON" and not (len(left)>2 and
                (left[2].has(GEN) or left[2].form in {"ve","ile","veya"})):
            return WEAK,role,"yalın sıfat öncesinde ilgi ekli kişi zamiri"
    return base


def compare(t,q,signal):
    score,role,why = signal
    if not role or t.key==q.key:
        return EMPTY
    if score==HOLD:
        return signal if q.pos==t.pos or role=="eksilti" else EMPTY
    if compatible(t,q,role):
        if role in PERSON:
            if t.has(PL)!=q.has(PL):
                return HOLD,role,"sahip kanıtı adın ayrı çoğul ekini değiştiremez"
            if not same_head(t,q):
                return HOLD,role,"iyelik değişimi adlaşma yolunu veya ek zincirini değiştiremez"
            return score,role,why+", adın sayısı ve kalan çözümleme sabit"
        return signal
    if compatible(t,t,role):
        return HOLD,role,why
    return EMPTY


def paired(key,paths):
    """Yalnız doğrudan ve sıfır ekli adlaşmanın oluşturduğu tam iki anahtarlı dizi."""
    seqs = paths.get(key,[])
    if len(seqs)!=1 or not seqs[0]:
        return None
    peers = [k for k,seq in paths.items() if k!=key and seqs[0] in seq]
    if len(peers)==1 and paths[peers[0]]==seqs and noun_pair(key,peers[0]):
        return peers[0]
    return None


def paired_change(t,q,paths):
    # Her iki tarafta aynı türetim ayrımını ve yalnız kişi değişimini doğrula.
    if (t.pos!="VERB" or not same_head(t,q) or poss(t)==poss(q)
            or paths.get(t.key)==paths.get(q.key)):
        return False
    a,b = paired(t.key,paths),paired(q.key,paths)
    return bool(a and b and same_head(Word(t.raw,a),Word(t.raw,b)))


def admitted(t,ids,paths,arm,v):
    """Tekil yol veya açık tamlayanla desteklenen bire bir adlaşma çifti."""
    k = v["alt"]
    if (not ids or ids not in paths.get(t.key,[]) or k==t.key or
            len(paths.get(k,[]))!=1 or not paths[k][0] or paths[k][0]==ids):
        return False
    q = Word(t.raw,k)
    if v["family"] in PERSON and (not same_head(t,q) or poss(q)!=v["family"]):
        return False
    if not any(paths[k][0] in seq for other,seq in paths.items() if other!=k):
        return True
    return (arm=="genis" and v["strength"]==STRONG and not v["hint"] and
            v["family"] in PERSON and paired_change(t,q,paths))


def decide(t,ids,paths,left,right,sl,sr,lock,before=(),after=()):
    """Başın sayısı iki kolda da sabit. Etiket ve hedef bilgisi kullanılmaz."""
    evidence = {}
    main = evidence_for(t,left,right,after)
    wide = evidence_for(t,sl,sr,after) if sl!=left or sr!=right else main
    for k in sorted(paths):
        if k==t.key or lock:
            continue
        q = Word(t.raw,k)
        local = compare(t,q,main)
        soft = compare(t,q,wide) if wide!=main else local
        if local[1] or soft[1]:
            evidence[k] = [local,soft]
    votes = {}
    for arm in ARMS:
        v = dict(arms=[],key=t.key,alt="",ids=[],strength=0,mode="erteleme",family="",
                 reason="ayırıcı kanıt yok",hint=False)
        votes[arm] = v
        if lock:
            v.update(mode="koruma",reason=lock)
            continue
        options,review,holds = [],[],[]
        for k,(local,soft) in evidence.items():
            hint = arm=="genis" and not local[1] and bool(soft[1])
            score,kind,why = soft if hint else local
            if kind:
                bucket = options if score>0 else review if score==REVIEW else holds
                bucket.append((k,score,kind,why,hint))
        if review:
            # Böyle bir okuma yalnız üçüncü aday tablosuna girer.
            v.update(mode="inceleme",family=review[0][2],reason=review[0][3],hint=review[0][4])
        elif len(options)>1:
            v.update(mode="rakip",family=options[0][2],reason=options[0][3]+", birden çok uyumlu aday")
        elif options:
            k,score,kind,why,hint = options[0]
            v.update(alt=k,strength=score,family=kind,reason=why,hint=hint)
            if arm=="dar" and score<STRONG:
                v.update(mode="zayıf")
            elif not ids or ids not in paths.get(t.key,[]) or len(paths[k])!=1 or not paths[k][0]:
                v.update(mode="belirsiz yol")
            elif not admitted(t,ids,paths,arm,v):
                v.update(mode="ortak dizi")
            else:
                v.update(arms=[arm],mode="öneri",ids=paths[k][0])
                if paired(k,paths):
                    v["reason"] += ", iki adlaşma yolunda da yalnız iyelik değişti"
        elif holds:
            v.update(family=holds[0][2],reason=holds[0][3],hint=holds[0][4])
    return votes,evidence
