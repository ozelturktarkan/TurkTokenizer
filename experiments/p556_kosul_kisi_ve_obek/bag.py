"""P556 · Kaynak etiketi, adres ve önceki küme bilgisi almayan tanısal karşılaştırma."""
import re
import unicodedata
from experiments.p555_soru_parcacigi_ve_yuklem.bag import (
    Word,key,path,pairs,inspect,choose,inspect_question,attach)
from experiments.p551_sayi_obegi_ve_yuklem.bag import trace
from experiments.p552_takdirde_bag_ve_tur.bag import evidence
from experiments.p553_kosul_kaniti_ve_tur.bag import resolve_scope

FORMS=("takdirde","hâlinde","halinde","durumunda")
ROOTS={"takdirde":{"takdir"},"hâlinde":{"hâl","hal"},"halinde":{"hal","hâl"},"durumunda":{"durum"}}
PATTERN=re.compile(r"(?<!\w)(?:takdirde|hâlinde|halinde|durumunda)(?!\w)")
VOTES={"POSS_3_SING":"NOUN","POSS_3_PLUR":"ADJ","POSS_1_SING":"ADJ"}
PUNCT={"-","–","—"}


def lower(s):
    return unicodedata.normalize("NFC",s).translate(str.maketrans("İI","iı")).lower()


def marker_keys(w):
    form=lower(w.raw)
    if form not in ROOTS or not w.complete:
        return []
    tags=("CASE_LOC",) if form=="takdirde" else ("POSS_3_SING","CASE_LOC")
    return sorted({key(p) for p in w.paths if
        (p.pos==p.end=="NOUN" and lower(p.root) in ROOTS[form] and p.tags==tags)
        or (p.pos==p.end=="ADP" and not p.tags and lower(p.root)==form)})


def boundary(left,right):
    if len(right)<2:
        return "son"
    t=right[1].raw
    if t==",":
        return "virgül"
    if t in PUNCT:
        return "çift tire" if left and left[0].raw==t else "tek tire"
    if not any(c.isalnum()for c in t):
        return "diğer sınır"
    return "noktalamasız"


def family(p):
    if p.pos!="VERB" or p.end not in ("ADJ","NOUN") or len(p.chain)<2:
        return ""
    tag=p.chain[-2]
    if (tag[0] in ("PART_DIK","PART_FUT","VN_MA") and tag[1]==p.end and
        p.tags[-1].startswith("POSS_")):
        return tag[0]
    return ""


def persons(scope,question):
    if not scope or not scope["outer"]:
        return []
    if question["linked"]:
        return [question["person"]]
    return sorted({path(k).tags[-1] for k in scope["outer_keys"]
                   if path(k).tags and path(k).tags[-1].startswith("AGR_")})


def agree(person,people):
    if not people:
        return "yok"
    if len(people)>1:
        return "çoklu"
    return "aynı" if person.replace("POSS_","AGR_")==people[0] else "farklı"


def vote(people):
    return VOTES.get(people[0],"") if len(people)==1 else ""


def combine(only,marked,edge,scope,agreement,guard,unique,base_n,base_a):
    # Önceki kuralın iki yönden de aynı karara varması ek oyu kapatır.
    if base_n==base_a:
        return base_n,"P555 ortak seçim"
    if not marked or guard or not unique or not only:
        return "","Yol veya kişi belirsiz"
    if not scope or not scope["outer"] or not scope["local"]:
        return "","Açık bağ yok"
    if scope["boundary"]!=edge or edge not in ("virgül","noktalamasız","çift tire"):
        return "","Öbek sınırı belirsiz"
    if scope["bridges"] or scope["uncertain"]:
        return "","Ara sınır veya eksik bağlam"
    if agreement!="aynı":
        return "","Tekil bir kişi uyumu kanıtlanmadı"
    return only,"Kişi, sınır ve yüklem birlikte"


def analyze(target,left,right):
    keys=sorted({key(p) for p in target.paths}) if target.complete else []
    marked=marker_keys(right[0])
    edge=boundary(left,right)
    pool=pairs(keys)
    people=sorted({path(n).tags[-1] for n,a in pool})
    families=sorted({family(p)for p in target.paths if family(p)}) if target.complete else []
    # P555'te kullanılan gerçek çiftlerin her iki girişini de aynı bağlama ver.
    facts=inspect(left,right[:15],keys) if pool else None
    trials=[]
    scope=None
    question=None
    for n,a in pool:
        first,second=[choose(z,facts,left,right) for z in (n,a)]
        if first["scope"]!=second["scope"] or first["question"]!=second["question"]:
            raise ValueError("Tür girişine bağlı yüklem")
        if trials and (scope!=first["scope"] or question!=first["question"]):
            raise ValueError("Aday çiftleri arasında farklı bağ")
        scope,question=first["scope"],first["question"]
        person=path(n).tags[-1]
        agr=agree(person,persons(scope,question))
        bn,ba=path(first["selected"]).end,path(second["selected"]).end
        if first["selected"] not in (n,a) or second["selected"] not in (n,a):
            raise ValueError("Çift dışı seçim")
        only=vote(people)
        choice,why=combine(only,marked,edge,scope,agr,first["root_guard"],len(pool)==1,bn,ba)
        trials.append(dict(noun=n,adj=a,person=person,agreement=agr,base_n=bn,base_a=ba,
            only=only,combined=choice,why=why,guard=first["root_guard"]))
    origin="çift" if scope else "yok"
    # Eş çifti olmayan eylem adları da bağ envanterine girebilir. Tür kararı üretilmez.
    if not scope and families and marked:
        scope=resolve_scope(evidence(left,right,trace(left,right[:15])),right)
        question=inspect_question(scope,right)
        scope=attach(scope,question)
        origin="bağ gözlemi"
    return dict(keys=keys,complete=target.complete,marked=marked,marker_complete=right[0].complete,
        edge=edge,people=people,families=families,trials=trials,origin=origin,scope=scope,question=question,
        predicate_person=persons(scope,question))
