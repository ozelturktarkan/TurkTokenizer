"""Sıfattan türemiş ad ile kalıcı ad olasılığını tek çözümleme üzerinde denetle."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import lower,path

@dataclass(frozen=True)
class Unit:
    raw: str
    key: str | None
    keys: tuple
    ready: bool
    original: str
    current: str

    @property
    def selected(self):
        return path(self.key) if self.key else None

    @property
    def trusted(self):
        return bool(self.ready and self.key and self.key in self.keys and self.current=="MORPH")

def derived_modifier(left):
    # Yalın, tek yolda sıfat -> -lIk -> ad. Kök türü ve son türü birbirine karıştırma.
    if left is None or not left.trusted:
        return False
    p=left.selected
    return p.pos=="ADJ" and p.end=="NOUN" and p.chain==(("A_NESS","NOUN"),)

def owner_before(w):
    return bool(w and w.trusted and "CASE_GEN" in w.selected.tags)

def plain_noun(raw,p,words):
    # Bir aday icat etmeden, gözlenen yüzeyde açıkça bulunan gövdeyi
    # P21'in daha önce kaydettiği bağımsız, eksiz adlarla karşılaştır.
    form=lower(raw)
    root=lower(p.root)
    stem=form[:len(root)+2]
    if not root or stem not in (root+"ma",root+"me") or not form.isalpha():
        return "",0
    count=0
    for k,v in words.get(stem,{}).items():
        nominal=path(k)
        if nominal.root==stem and nominal.pos==nominal.end=="NOUN" and not nominal.chain:
            count+=v
    return stem,count

def inspect_unit(current,left,outer,words):
    p=current.selected
    if not p or "VN_MA" not in p.tags:
        return dict(route=current.current,reason="eylem adı dışı")
    stem,count=plain_noun(current.raw,p,words)
    modifier=derived_modifier(left)
    owner=owner_before(outer)
    observed=words.get(current.raw,{}).get(current.key,0)
    info=dict(left=left.raw if left else "",left_key=left.key if left else None,
              derived=modifier,owner=owner,stem=stem,noun_count=count,observed=observed)
    def keep(why):
        return dict(route=current.current,reason=why,**info)
    if current.current!="MORPH":
        return keep("önceki ret korunuyor")
    if current.original!="BPE":
        return keep("P185 kabulü korunuyor")
    if not current.trusted or len(current.keys)!=1:
        return keep("arama veya aday belirsiz")
    if not (p.pos=="VERB" and p.end=="NOUN" and
            p.chain[:2]==(("VN_MA","NOUN"),("POSS_3_SING","-")) and
            (len(p.chain)==2 or len(p.chain)==3 and p.tags[-1].startswith("CASE_"))):
        return keep("farklı kişi, çatı, olumsuzluk veya türetim")
    if not modifier:
        return keep("bitişik yalın türemiş ad yok")
    if owner:
        return keep("açık ilgi eki")
    if observed:
        return keep("seçilen yol bu yazımda gözlenmiş")
    if not count:
        return keep("bağımsız ad kanıtı yok")
    return dict(route="BPE",reason="türemiş tamlayan ve bağımsız ad kanıtı",**info)
