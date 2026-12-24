"""Yalnız ham komşular, sabit adaylar ve P21'in doğal sıklıklarını kullan."""
from dataclasses import dataclass
import re
from experiments.p546_ortak_baglam.baglam import lower,path

@dataclass(frozen=True)
class Token:
    raw:str
    choice:str|None
    keys:tuple
    ready:bool
    accept:bool

    @property
    def form(self):
        return lower(self.raw)

    @property
    def p(self):
        return path(self.choice) if self.ready and self.choice and self.choice in self.keys else None

    def has(self,tag):
        return bool(self.p and tag in self.p.tags)

    @property
    def nominal(self):
        return bool(self.p and self.p.end in ("NOUN","PROPN","PRON"))

def affix(p,prefix):
    return any(t.startswith(prefix) for t in p.tags)

def contrast(p,q):
    if p.root!=q.root:
        return "kök"
    return "kök türü" if p.pos!=q.pos else "ek zinciri veya son tür"

def numeral(raw):
    return re.fullmatch(r"([0-9]+(?:[,.][0-9]+)?)([a-zçğıöşü]*)",lower(raw))

def paired_number(before,after):
    l=before.rstrip(" \t")
    r=after.lstrip(" \t")
    a=numeral(l.split()[-1]) if l else None
    b=numeral(r.split()[0].rstrip(".,?!")) if r else None
    return bool(a and b and a[2]==b[2] and a[1]!=b[1] and before[-1:] in (" ","\t")
                and after[:1] in (" ","\t"))

def strong_name(t,l,counts):
    p=t.p
    return (p.pos=="NOUN" and p.tags==("CASE_INS",) and t.raw.istitle() and t.raw.isalpha()
            and l and l.raw.istitle() and l.raw.isalpha() and l.accept and l.p and l.p.pos=="PROPN"
            and not l.p.tags and not counts.get(t.choice,0)
            and not any(path(k).pos=="PROPN" and not path(k).tags for k in t.keys)
            and any(path(k).pos=="PROPN" and path(k).end=="VERB" for k in t.keys))

def decision(t,left,right,before,after,others,words):
    # Komşular en yakından en uzağa sıralı. Diğer modellerin yalnız öneri anahtarları var.
    def result(reason,alt=None,veto=False):
        return dict(reason=reason,alt=alt,veto=veto,
                    difference=contrast(t.p,path(alt)) if alt else "")
    if not t.accept:
        return result("önceki ret")
    p=t.p
    if not p:
        return result("eksik arama veya sınır")
    keys=tuple(k for k in t.keys if k!=t.choice)
    l=left[0] if left else None
    r=right[0] if right else None
    counts=words.get(t.raw,{})
    # Bir parçacık için iki etiketleme biçimini ayırt et. Bu gözlem tek başına ret vermez.
    if p.pos=="PART" and p.tags==("COP_PRESENT","AGR_3_SING"):
        return result("parçacık ve sıfır ek fiil")
    if strong_name(t,l,counts):
        return result("özel ad sonrası kesmesiz araç hâli ve eksik yalın ad",veto=True)
    if (p.pos=="VERB" and p.end=="NOUN" and p.tags==("VN_MA","POSS_3_SING","CASE_INS")
        and len(t.keys)==1 and len(left)>1 and l.form in {"geri","ileri","ön","yeniden"}
        and left[1].has("CASE_GEN") and not counts.get(t.choice,0)):
        from experiments.p566_turemis_tamlayan.kural import plain_noun
        stem,n=plain_noun(t.raw,p,words)
        if n>0:
            return result("ilgi eki, yön ve bağımsız ad",veto=True)
    if not keys:
        return result("tek aday")
    def unique(predicate):
        found=[k for k in keys if predicate(path(k))]
        return found[0] if len(found)==1 else None
    def bare(pos):
        return unique(lambda q:q.pos==q.end==pos and not q.chain)
    # Dar retler. Alternatif varsa fiziksel doğrulaması ayrıca zorunludur.
    conj=bare("CONJ")
    if conj:
        if p.pos=="ADP" and t.form=="ile" and paired_number(before,after):
            return result("eş birimli iki sayı arasında bağlaç",conj,True)
        if (p.end=="VERB" and any(w.form==t.form and w.p and w.p.pos=="CONJ"
            for w in left[1:]) and conj in others
            and any(w.has("CASE_ABL") for w in left) and any(w.has("CASE_ABL") for w in right)):
            return result("yinelenen bağlaç ve paralel ayrılma",conj,True)
        if p.pos=="ADP" and any(w.form.startswith("arası") for w in right[1:4]):
            return result("aralık bildiren öbek",conj)
    adv=bare("ADV")
    if adv and p.pos=="ADJ" and not p.tags:
        run=right[1:] if r and r.form==t.form else right if l and l.form==t.form else ()
        if run and run[0].p and run[0].p.pos=="VERB" and affix(run[0].p,"TAM_"):
            return result("ikileme ve çekimli fiil",adv,True)
        if run and any(w.p and w.p.pos=="VERB" for w in run[:4]):
            return result("ikileme ve olası eylem",adv)
        if r and r.p and r.p.pos=="VERB" and (affix(r.p,"TAM_") or affix(r.p,"PART_")):
            return result("eylem önünde zarf adayı",adv)
    if l and l.form in {"benim","senin","bizim","sizin"}:
        person={"benim":"POSS_1_SING","senin":"POSS_2_SING","bizim":"POSS_1_PLUR","sizin":"POSS_2_PLUR"}[l.form]
        owner=unique(lambda q:q.pos==q.end=="NOUN" and person in q.tags and
                     (p.end=="VERB" or (q.root==p.root and p.tags and q.tags[-1]==p.tags[-1])))
        if owner:
            return result("açık kişi uyumu",owner,p.end=="VERB" and bool(r and r.nominal))
    if p.pos=="NOUN" and not p.tags and l and l.form in {"yer","ele"}:
        part=unique(lambda q:q.pos=="VERB" and q.tags==("PART_AN",) and q.end=="ADJ")
        if part and r:
            return result("birleşik eylem ve sıfat-fiil",part,
                          path(part).root=="al" and (r.nominal or r.form in {"ve","veya"}))
    if p.tags==("VN_MA",) and p.pos=="VERB" and l and not right:
        imp=unique(lambda q:q.pos=="VERB" and q.tags==("POLARITY_NEG","TAM_IMP","AGR_2_SING"))
        if imp and any(w.has("COP_COND") or w.has("TAM_COND") for w in left[1:]):
            return result("koşuldan sonra olumsuz emir",imp,after.lstrip().startswith(("!",":)")))
    # Daha zayıf kanıtlar yalnız alternatif incelemesi içindir.
    if p.pos=="DET" and bare("PRON") and (not r or r.form in {"da","de","ne","kim","ise"} or
                                        (r.p and r.p.end=="VERB" and affix(r.p,"TAM_"))):
        return result("ad başı bulunmayan belirleyici",bare("PRON"))
    if p.pos==p.end=="NOUN" and p.tags:
        def noun_end(tag):
            return unique(lambda q:q.root==p.root and q.pos==q.end=="NOUN" and q.tags==p.tags[:-1]+(tag,))
        if p.tags[-1]=="CASE_ACC" and l and (l.has("CASE_GEN") or
            (l.nominal and l.p.pos=="NOUN" and not l.p.tags and r and r.form in {"var","yok","ile"})):
            poss=noun_end("POSS_3_SING")
            if poss:
                return result("tamlayan ve iyelik",poss)
        if (p.tags[-1]=="POSS_3_SING" and r and r.p and r.p.pos=="VERB" and
                not any(w.has("CASE_GEN") for w in left[:3])):
            acc=noun_end("CASE_ACC")
            if acc:
                return result("eylem önünde nesne",acc)
    if p.pos=="VERB" and p.end=="ADJ" and "PART_DIK" in p.tags and (not r or not r.nominal):
        nominal=unique(lambda q:q.root==p.root and q.pos=="VERB" and q.tags==p.tags and q.end=="NOUN")
        if nominal:
            return result("başsız sıfat-fiil",nominal)
    if r and r.p and r.p.pos=="VERB" and r.p.root in {"git","gel","var","dön","ulaş"}:
        goal=unique(lambda q:q.pos==q.end=="NOUN" and q.tags==("CASE_DAT",))
        if goal and not p.tags:
            return result("hareket eylemi ve yönelme",goal)
    rivals=[k for k in set(others) if k in keys]
    if len(rivals)==1:
        return result("diğer seçicinin önerisi",rivals[0])
    # Bağlam yetersizken sadece baskın ve tekil doğal sıklık kaydını göster.
    popular=[k for k in keys if counts.get(k,0)>=max(3,3*counts.get(t.choice,0))]
    if len(popular)==1:
        return result("donmuş doğal sıklıkta baskın alternatif",popular[0])
    return result("yetersiz kanıt")
