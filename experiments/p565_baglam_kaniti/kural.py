"""Yalnız karar öncesi ipuçları. Aynı fiziksel yolda eski iki rotadan birini seç."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import path,lower

@dataclass(frozen=True)
class Token:
    raw: str
    selected: object=None
    candidates: tuple=()

    @property
    def tags(self):
        return self.selected.tags if self.selected else ()

    @property
    def end(self):
        return self.selected.end if self.selected else ""

    def has(self,tag):
        return tag in self.tags

    def finite(self):
        return self.end=="VERB" and any(t.startswith(("TAM_","COP_")) for t in self.tags) and any(
            t.startswith("AGR_") for t in self.tags)

    def noun(self):
        return bool(self.selected and self.selected.pos in ("NOUN","PROPN") and
                    self.end in ("NOUN","PROPN"))

EMPTY=Token("")

def at(words,i=0):
    return words[i] if i<len(words) else EMPTY

def genitive(w):
    if w.has("CASE_GEN"):
        return "ilgi eki"
    # Analiz yoksa yazım tek başına veto sağlamaz. Yalın bir baş ve
    # P546 ile en az bir seçicinin aynı sıfat-fiil rakibi de aranır.
    text=lower(w.raw)
    if not w.selected and not w.candidates and text.isalpha() and len(text)>4 and text.endswith(
            ("ının","inin","unun","ünün")):
        return "olası ilgi eki"
    return ""

def participle(p,alt,left,right):
    l,r=at(left),at(right)
    if not (p.pos==alt.pos=="VERB" and p.root==alt.root and p.end=="NOUN" and alt.end=="ADJ"
            and len(p.chain)>=2 and p.chain[:-2]==alt.chain[:-2] and p.chain[-2]==("PART_DIK","NOUN")
            and len(alt.chain)>=2 and alt.chain[-2]==("PART_DIK","ADJ") and p.chain[-1]==alt.chain[-1]
            and p.tags[-1].startswith("POSS_")):
        return False,"aynı iyelikte sıfat-fiil rakibi yok"
    if not r.noun():
        return False,"bitişik ad başı yok"
    owner=genitive(l)
    if owner and not r.tags:
        return True,owner+" ve yalın baş"
    if l.raw in (",",";",":") and r.tags and any(t.startswith(("NUMBER_","POSS_","CASE_")) for t in r.tags):
        return True,"öbek sınırı ve çekimli ad başı"
    obj=any(q.pos==q.end=="NOUN" and q.root==r.selected.root and "CASE_ACC" in q.tags for q in r.candidates)
    if l.finite() and obj and any(t.finite() for t in lexical(right[1:])):
        return True,"solda yargı, olası nesne ve sağda yüklem"
    return False,"adlaşma olasılığı sürüyor"

def lexical(words):
    for w in words:
        if not w.raw or not any(ch.isalnum() for ch in w.raw) or w.end=="CONJ":
            break
        yield w

def future(p,keys,right):
    r=at(right)
    rival=any(q.root==p.root and q.pos==p.pos=="VERB" and q.end=="ADJ"
              and q.tags==p.tags[:-2]+("PART_FUT",) for q in keys)
    # İkinci bir çekimli yargının öznesi olabilecek yalın, türememiş ad.
    if (p.end=="VERB" and p.tags[-2:]==("TAM_FUT","AGR_3_SING") and rival and
            r.noun() and r.selected.pos=="NOUN" and r.tags in ((),("NUMBER_PL",)) and
            at(right,1).finite()):
        return True,"yalın ad başı ve ayrı yüklem"
    return False,"bağımsız yüklemle doğrulanmayan baş"

def owner_support(person,left,right):
    if person=="POSS_2_SING":
        owner,agreement="senin","AGR_2_SING"
    else:
        owner,agreement="sizin","AGR_2_PLUR"
    for w in lexical(left):
        if lower(w.raw)==owner and w.has("CASE_GEN"):
            return True
        if w.has("CASE_GEN") or w.finite():
            break
    for w in lexical(right):
        if w.finite():
            return w.has(agreement)
    return False

def admit(p,left,right):
    l=at(left)
    if p.end=="ADJ" and "REL_KI_ADJ" in p.tags and l.has("CASE_ABL"):
        return False,"ayrılma sonrası ilgeç olasılığı"
    if (p.pos=="VERB" and p.end=="NOUN" and "VN_MA" in p.tags and "POSS_3_SING" in p.tags
          and "POLARITY_NEG" not in p.tags and l.noun() and not l.has("CASE_GEN")
          and not any(t.startswith("CASE_") for t in l.tags)):
        return False,"eksiz tamlayan ve kalıcı ad olasılığı"
    if p.pos==p.end=="NOUN" and any(t in p.tags for t in ("CASE_LOC","CASE_DAT","CASE_ABL")):
        person=next((t for t in p.tags if t in ("POSS_2_SING","POSS_2_PLUR")),None)
        if person and not owner_support(person,left,right):
            return False,"ikinci kişi için ek bağlam yok"
        if person:
            return True,"tamlayan veya çekimli yüklem kişiyi destekliyor"
    return True,"önceki kabul ve bağlam uyumlu"

def choose(d,keys,left,right):
    b,c=d["base"],d["baglam"]
    if b==c:
        return b,"sabit"
    if not d.get("chosen") or d["chosen"] not in keys:
        raise ValueError("Değişiklik için kayıtlı P185 yolu gerekli")
    p=path(d["chosen"])
    if b=="BPE" and c=="MORPH":
        # Yalnız P564'ün üç riskli kabul dalı yeniden incelenir.
        if d["confirm"] in ("çekimli eylem adı","eğik hâl","niteleyici ve sağ ad"):
            ok,why=admit(p,left,right)
            return (c if ok else b),why
        return c,"diğer kabul korundu"
    if (b,c)!=("MORPH","BPE"):
        raise ValueError("Beklenmeyen rota")
    if d["why"]=="ortak rakip":
        return b,"tek başına iki seçicinin uyuşması yetersiz"
    if d["why"]=="P546 ve seçici aynı rakipte" and d["shadow_rule"]=="A":
        if d["shadow"] not in keys or d["shadow"] not in d["different"]:
            raise ValueError("Rakip anahtarı")
        ok,why=participle(p,path(d["shadow"]),left,right)
        return (c if ok else b),why
    if d["warn"]=="gelecek veya sıfat-fiil":
        ok,why=future(p,tuple(path(k) for k in keys),right)
        return (c if ok else b),why
    return c,"diğer ret korundu"
