"""Adres, referans ve deney grubundan bağımsız, tek geçişli aday karşılaştırması."""
from dataclasses import dataclass
from functools import lru_cache
import json


def lower(word):
    return word.translate(str.maketrans("Iİ","ıi")).lower().replace("’","'")


@dataclass(frozen=True)
class Path:
    root: str
    pos: str
    chain: tuple
    end: str

    @property
    def tags(self):
        return tuple(tag for tag,_ in self.chain)


@lru_cache(maxsize=40000)
def path(key):
    root,pos,chain,end=json.loads(key)
    return Path(root,pos,tuple(map(tuple,chain)),end)


@dataclass(frozen=True)
class Word:
    raw: str
    paths: tuple=()
    complete: bool=True

    @property
    def form(self):
        return lower(self.raw)

    def has(self,tag):
        return self.complete and any(tag in p.tags for p in self.paths)

    def nominal(self):
        return self.complete and any(p.pos in ("PROPN","NOUN") and p.end in ("PROPN","NOUN")
                                     for p in self.paths)

    def finite(self,required=None):
        return self.complete and any(p.end=="VERB" and (required is None or required in p.tags)
                                     and any(t.startswith("AGR_") for t in p.tags)
                                     and any(t.startswith("TAM_")for t in p.tags) for p in self.paths)


BOUND={"ve","veya","ya","ama","fakat","ancak","ile","lakin","çünkü","da","de","ki","ise","yahut"}
POST={"için","kadar","gibi","diye","göre","üzere","beri","sonra","önce","rağmen","sanki","mi","mı","mu","mü"}
DET={"bir","bu","şu","o","her","bazı","birkaç"}
SOFT={",","ve","veya","ama","ancak","fakat","yahut"}
OWN={"benim":"POSS_1_SING","senin":"POSS_2_SING","onun":"POSS_3_SING",
     "bizim":"POSS_1_PLUR","sizin":"POSS_2_PLUR","onların":"POSS_3_PLUR"}
CASES=("CASE_DAT","CASE_ABL","CASE_ACC","CASE_INS","CASE_LOC","CASE_GEN")
PEOPLE={"insan","öğrenci","çocuk","kişi","arkadaş","üye","oyuncu","çalışan","yolcu","genç","katılımcı",
        "vatandaş","işçi","öğretmen","aday","yazar","okur","sporcu","müşteri"}


def window(neighbors,soft=False):
    result=[]
    for w in neighbors:
        if soft and w.form in SOFT:
            result.append(w)
            continue
        if not w.complete or not any(ch.isalpha() or ch.isdigit() for ch in w.raw):
            break
        if not soft and w.form in BOUND:
            break
        result.append(w)
    return tuple(result)


def head(right):
    for j,w in enumerate(right[:4],1):
        if w.form in BOUND|POST or not w.complete:
            break
        if w.form in DET:
            continue
        if w.nominal():
            return j
        if not any(p.end=="ADJ" for p in w.paths):
            break
    return 0


def explicit_owner(left):
    for x in left[:3]:
        if x.form in OWN:
            return OWN[x.form]
        if x.has("CASE_GEN") or not any(p.end in ("ADJ","DET") for p in x.paths):
            break
    return ""


def repeated_frame(form,left,right):
    # İkinci bağlaç öncesi ve sonrasındaki iki öbeğin açık hâllerini karşılaştır.
    for i,w in enumerate(left[:9]):
        if w.form!=form:
            continue
        if not i or len(right)<2:
            return ""
        for j,t in enumerate(right[:8]):
            for tag in CASES:
                if left[0].has(tag) and t.has(tag) and any(u.finite() for u in right[j+1:]):
                    return tag
        break
    return ""


def parallel_clause(right):
    # Koşut, belirtme hâlinde iki adlaşmış yan cümle ve sonrasında çekimli fiil.
    if not right or right[0].form not in SOFT:
        return ""
    for j,w in enumerate(right[1:12],1):
        if w.form in SOFT:
            return ""
        if any(p.end=="NOUN" and p.chain[-3:]==(("PART_DIK","NOUN"),("POSS_3_PLUR","-"),
                                                 ("CASE_ACC","-")) for p in w.paths):
            if any(t.finite() for t in window(right[j+1:j+4])):
                return w.raw
    return ""


def facts(raw,left,right):
    # İki yön de yakından uzağa sıralıdır. Korunan aralıklar pencereye alınmaz.
    l,r=window(left),window(right)
    ll,rr=window(left,True),window(right,True)
    prior=[t.form for t in l[:3]]
    h=head(r)
    human=bool(h and any(p.root in PEOPLE and p.pos=="NOUN" and p.end=="NOUN"
                         for p in r[h-1].paths))
    agent=any(w.form.startswith("tarafından") or w.form=="tarafınca" for w in l[:4])
    stance=bool(len(prior)>=2 and ((prior[1] in {"her","bu","şu","birçok","o","bazı"}
        and prior[0] in {"açıdan","yönden","bakımdan","yönüyle","bakımlardan"})
        or prior[:2]==["derece","son"]))
    return dict(head_distance=h,head=r[h-1].raw if h else "",person_head=human,
        owner=explicit_owner(l),parallel=parallel_clause(rr),agent=agent,
        paired_case=repeated_frame(lower(raw),l,r),evaluation=stance,
        degree=bool(prior and prior[0] in ("daha","en","pek","oldukça")),
        reflexive=bool(prior and prior[0]=="kendi"),
        additive_modal=bool(h and len(rr)>h+1 and rr[h].form in ("da","de")
            and any(w.finite("ABILITY") for w in window(rr[h+1:h+4]))),
        dative=bool(l and l[0].has("CASE_DAT")),number=bool(l and
            (l[0].raw.isdigit() or l[0].form in ("çok","birçok","birkaç","tüm","bütün"))),
        name_mark=bool("'" in raw and raw[:1].isupper()),punct_right=bool(right and not rr),
        right_lexical=bool(r),left_boundary=not bool(ll))


def compare(p,q,f):
    """Aynı rakip yol üzerindeki olguları birlikte denetle. Karar vermeyen kanıtı da yaz."""
    same=p.root==q.root
    a,b=p.chain,q.chain
    tags=p.tags
    if same and p.pos==q.pos=="VERB" and len(a)>=2 and len(a)==len(b) and a[:-2]==b[:-2] and (
            a[-2]==("PART_DIK","NOUN") and b[-2]==("PART_DIK","ADJ")
            and a[-1]==b[-1] and tags[-1].startswith("POSS_") and p.end=="NOUN" and q.end=="ADJ"):
        return "A",("sağda ad başı" if f["head"] else "açık ad başı yok"),bool(f["head"])
    if same and p.pos==q.pos=="VERB" and p.end=="ADJ" and q.end=="NOUN" and (
            a[-2:]==(("PART_DIK","ADJ"),("POSS_3_PLUR","-")) and
            b==a[:-2]+(("PART_DIK","NOUN"),("NUMBER_PL","-"),a[-1])):
        return "B",("ad başı olası, çoğulu ekleme" if f["head"] else "adlaşma ve çoğul birlikte belirsiz"),False
    if same and p.pos==q.pos and p.end==q.end=="NOUN":
        if a[-4:]==(("PART_DIK","NOUN"),("NUMBER_PL","-"),("POSS_3_PLUR","-"),("CASE_ACC","-")) and (
                b==a[:-3]+a[-2:]):
            ok=bool(f["parallel"] and not f["number"] and f["owner"] in ("","POSS_3_PLUR"))
            return "B",("koşut yan cümle ve tek olay" if ok else "çoğul ayrımı belirsiz"),ok
        if len(a)==len(b):
            diffs=[(u,v)for u,v in zip(a,b) if u!=v]
            if len(diffs)==1 and all(t[0].startswith("POSS_") for t in diffs[0]):
                ok=bool(f["owner"] and diffs[0][1][0]==f["owner"])
                return "B",("açık kişi tamlayanı" if ok else "rakip kişi doğrulanmadı"),ok
    if p.pos=="NOUN" and p.end==q.end:
        if q.pos=="ADJ" and same and b==(("ZERO_NOUN","NOUN"),)+a:
            ok=f["degree"] and not f["owner"]
            return "C",("derece ve adlaşma" if ok else "çekim kök türünü ayırmıyor"),ok
        if q.pos=="VERB" and b==(("PART_AN","ADJ"),("ZERO_NOUN","NOUN"))+a:
            return "C",("kendi ve ad" if f["reflexive"] else "fiilden adlaşma belirsiz"),False
        if q.pos=="ADJ" and a[:2]==(("POSS_3_SING","-"),("CASE_LOC","-")) and b==a[2:] and (
                b and b[0][0].startswith("COP_") and not same):
            ok=f["evaluation"] and not f["owner"]
            return "C",("değerlendirme bildiren yüklem" if ok else "konum okuması dışlanmadı"),ok
    if p.pos==q.pos=="VERB" and p.end==q.end=="ADJ" and not same and a[:1]==(("VOICE_PASS","VERB"),) and (
            b==a[1:] and b[-2:]==(("POLARITY_NEG","-"),("PART_AN","ADJ")) and q.root.startswith(p.root)):
        ok=f["person_head"] and not f["agent"] and (f["dative"] or f["additive_modal"])
        return "C",("kişi başı ve etkin katılım ipucu" if ok else "edilgenlik dışlanmadı"),ok
    if p.pos=="VERB" and p.end=="VERB" and q.pos==q.end=="CONJ" and not b:
        return "D",("koşut hâl ve ayrı yüklem" if f["paired_case"] else "bağlaç çifti eksik"),bool(f["paired_case"])
    if same and not a and not b:
        if p.pos=="PRON" and q.pos=="DET":
            ok=f["head_distance"]==1
            return "D",("bitişik ad başı" if ok else "bağımsız zamir olası"),ok
        if p.pos=="ADJ" and q.pos=="PROPN":
            ok=f["name_mark"] and not f["head"]
            return "D",("özel ad yazımı" if ok else "büyük harf tek başına yetmez"),ok
    return "", "", False


def decide(raw,left,right,base,keys):
    if base not in keys or len(keys)!=len(set(keys)):
        raise ValueError("Tekil aday ve başlangıç yolu gerekli")
    f=facts(raw,left,right)
    links=[]
    p=path(base)
    for key in sorted(keys):
        if key==base:
            continue
        group,why,offer=compare(p,path(key),f)
        if group:
            links.append(dict(key=key,rule=group,why=why,offer=offer))
    offered=[x["key"]for x in links if x["offer"]]
    reason=("unique" if len(offered)==1 else "conflict" if offered else "insufficient" if links else "no_rule")
    return dict(base=base,proposal=offered[0] if len(offered)==1 else base,reason=reason,
                facts=f,links=links,examined=len(keys))
