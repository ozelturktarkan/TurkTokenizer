"""İki yolun ayrıldığı ilk yapıyı bul. Etiket ve hedef listesi kullanılmaz."""
from functools import lru_cache
from experiments.p480_coklu_yol_kaniti.bag import tags,parse
from experiments.p482_kok_ve_gorev.bag import stem_pair,order_pair
from experiments.p468_zaman_eylem_zinciri.bag import lower

NOM = "yalın / yönelme"
CAUS = "ettirgen / gövde"
PASS = "edilgen / gövde"
IMP = "olumsuz emir / eylem adı"
ORDER = "kişi / bildirme sırası"
CATEGORIES = (NOM,CAUS,PASS,IMP,ORDER)


def split(branch,paths):
    if len(paths)!=2 or paths[0]==paths[1]:
        return None
    if branch in ("K13.1","K13.4"):
        voice = "VOICE_CAUS" if branch=="K13.1" else "VOICE_PASS"
        pair = stem_pair(paths,voice)
        tail = ("VN_MA","CASE_ABL") if voice=="VOICE_CAUS" else ("CONV_MADAN",)
        if pair and tags(pair[1])==tail:
            return (CAUS if voice=="VOICE_CAUS" else PASS,*pair)
    for a,b in (paths,paths[::-1]):
        if (branch=="K09.2" and parse(a)[1]==parse(b)[1]=="NOUN" and parse(a)[3]==parse(b)[3]=="VERB"
                and tags(a)==("COP_PRESENT","AGR_1_SING") and tags(b)==("CASE_DAT",)+tags(a)):
            return NOM,a,b
        if (branch=="K10.2" and parse(a)[:2]==parse(b)[:2] and parse(a)[1]=="VERB" and
                tags(a)==("POLARITY_NEG","TAM_IMP","AGR_2_SING") and tags(b)==("VN_MA",)):
            return IMP,a,b
        if branch=="K16.1" and order_pair(paths) and tags(a)[-1]=="COP_GENERAL":
            return ORDER,a,b
    return None


@lru_cache(maxsize=8192)
def family(spec,keys):
    kind,a,b = spec
    x,y = parse(a)[0],parse(b)[0]
    # Bir yazımda iki yol da varsa iki ayrı oy verilemez.
    left,right = [],[]
    for k in keys:
        root,pos,_,end = parse(k)
        t = tags(k)
        if kind==NOM and pos=="NOUN" and end=="VERB" and any(s.startswith("AGR_") for s in t):
            if root==x and t and t[0].startswith("COP_"):
                left.append(k)
            if root==y and len(t)>1 and t[0]=="CASE_DAT" and t[1].startswith("COP_"):
                right.append(k)
        elif kind in (CAUS,PASS) and pos=="VERB":
            voice = "VOICE_CAUS" if kind==CAUS else "VOICE_PASS"
            tail = t[1:] if root==x and t[:1]==(voice,) else t
            if not tail or tail==("TAM_IMP","AGR_2_SING") or not any(
                    s.startswith(("TAM_","VN_","PART_","CONV_")) for s in tail):
                continue
            if root==x and t[0]==voice:
                left.append(k)
            elif root==y:
                right.append(k)
        elif kind==ORDER and pos==end=="VERB" and root!=x:
            if t==("TAM_FUT","AGR_3_SING","COP_GENERAL"):
                left.append(k)
            elif t==("TAM_FUT","COP_GENERAL","AGR_3_SING"):
                right.append(k)
    return tuple(left),tuple(right)


def opinion(groups):
    # Destek bir tarafta en az iki ayrı belge ve iki ayrı yazım gerektirir.
    for own,other in (("left","right"),("right","left")):
        rows = groups[own]
        if (not groups[other] and len({r["document"] for r in rows})>=2
                and len({lower(r["raw"]) for r in rows})>=2):
            return own
    return ""


def decide(prior,keys,groups):
    old = prior["full"]
    spec = split(prior["branch"],old)
    full = old
    note,kind,side = "","",""
    local = []
    choice = []
    if spec:
        kind,a,b = spec
        local = prior["proposal"] if kind==IMP else prior["hint"] if kind==NOM else []
        if local and (len(local)!=1 or local[0] not in old):
            raise ValueError("Önceki öneri")
        if kind==IMP:
            note = "Hitap ve aktarım önerisi ayrı tutuldu"
        else:
            side = opinion(groups)
            if side:
                choice = [a if side=="left" else b]
                note = "Başka biçimlerde tek taraflı aday desteği"
                if kind==NOM:
                    if choice==local:
                        full = choice
                        note = "Özne bağlamı ve başka çekimler uyuştu"
                    else:
                        note = "Özne bağlamıyla doğrulanmadı"
                elif groups["both"]:
                    note = "Aynı ailede iki çözümlemeli başka biçim var"
                else:
                    full = choice
            elif groups["left"] and groups["right"]:
                note = "Her iki tarafta ayrı tanık var"
            elif groups["both"] and not groups["left"] and not groups["right"]:
                note = "Tanık yazımlar iki yolu da taşıyor"
            else:
                note = "Ayırıcı kanıt yetersiz"
    if not set(full)<=set(old)<=set(keys):
        raise ValueError("Kayıtlı aday dışı yol")
    return dict(old=old,full=full,kind=kind,note=note,choice=choice,local=local,side=side,
                left=spec[1] if spec else "",right=spec[2] if spec else "",
                groups=groups,proposal=prior["proposal"],hint=prior["hint"],case=prior["case"],
                applied=False)
