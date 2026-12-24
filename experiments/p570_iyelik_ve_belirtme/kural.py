"""Aynı adı ve ek geçmişini paylaşan iki son ek için yerel kanıt."""
from dataclasses import dataclass
from experiments.p546_ortak_baglam.baglam import lower,path

P3="POSS_3_SING"
PPL="POSS_3_PLUR"
ACC="CASE_ACC"
GEN="CASE_GEN"

def pair(key,alt):
    if not key or not alt:
        return False
    p,q=path(key),path(alt)
    return bool(p.root==q.root and p.pos==q.pos==p.end==q.end=="NOUN" and p.tags and q.tags
                and p.chain[:-1]==q.chain[:-1] and {p.tags[-1],q.tags[-1]}=={P3,ACC})

def plural_keys(key,keys):
    p=path(key)
    return tuple(k for k in keys if path(k).pos==path(k).end=="NOUN" and path(k).root==p.root
                 and path(k).chain[:-1]==p.chain[:-1] and path(k).tags[-1:]==(PPL,))

@dataclass(frozen=True)
class Cue:
    raw:str=""
    key:str|None=None

    @property
    def p(self):
        return path(self.key) if self.key else None

    @property
    def form(self):
        return lower(self.raw)

    @property
    def pos(self):
        return self.p.pos if self.p else ""

    @property
    def end(self):
        return self.p.end if self.p else ""

    @property
    def tags(self):
        return self.p.tags if self.p else ()

    def has(self,*tags):
        return bool(set(self.tags).intersection(tags))

    def starts(self,*prefix):
        return any(x.startswith(prefix) for x in self.tags)

    @property
    def part(self):
        return self.pos=="VERB" and self.starts("PART_")

    @property
    def finite(self):
        return self.pos==self.end=="VERB" and self.starts("TAM_") and self.starts("AGR_")

def decide(key,alt,keys,left,right):
    """Bağlam en yakından uzağa. Adres, etiket, başarı durumu ve hedef yüzey yok."""
    if not pair(key,alt) or key not in keys or alt not in keys:
        raise ValueError("İki kayıtlı ad yolu gerekli")
    p=path(key)
    l,m=(*left,Cue(),Cue())[:2]
    r,s=(*right,Cue(),Cue())[:2]
    plural=plural_keys(key,keys)
    def vote(reason,strong=False,weak=False):
        return dict(reason=reason,dar=bool(strong),genis=bool(strong or weak),
                    direction=path(alt).tags[-1],plural=list(plural))
    # Belirtmeden iyeliğe. Açık tamlayanla aynı grupta kal.
    if p.tags[-1]==ACC:
        if not (l.has(GEN) and l.end in ("NOUN","PROPN","PRON")):
            return vote("açık tamlayan yok")
        if l.pos=="PRON" and (l.p.root in {"ben","sen","biz","siz"} or l.starts("POSS_1_","POSS_2_")):
            return vote("birinci veya ikinci kişi")
        if l.pos=="PRON" and l.has("NUMBER_PL") and r.part:
            return vote("çoğul zamir ve yan cümle",True)
        if r.raw[:1].isdigit() or r.pos=="NUM":
            return vote("tamlayanı izleyen ölçü öbeği",True)
        if l.pos=="PROPN" and "NUMBER_PL" in p.tags and r.raw==",":
            return vote("özel adlı tamlayan ve çoğul ad sınırı",True)
        if l.pos=="PROPN" and m.pos in ("PROPN","NUM") and r.has("CASE_LOC", "CASE_INS"):
            return vote("çok sözcüklü tamlayan ve sağdaki hâl",True)
        if r.pos=="VERB" and r.finite and not r.has("VOICE_PASS"):
            return vote("ilgi ekine karşı çekimli eylem",weak=True)
        return vote("yalnız ilgi eki",weak=True)
    # İyelikten belirtmeye. Açık sahibin veya edilgen yüklemin önünü kapatma.
    if any(w.has(GEN) for w in left[:3]):
        return vote("tamlayan yakın")
    if r.pos!="VERB":
        return vote("eylem bağı yok")
    if r.has("VOICE_PASS"):
        return vote("edilgen çatı")
    if r.p.root in {"ol","i","değil","bulun","gel","git","başla","kal","var","yok"}:
        return vote("ek fiil veya nesne desteği zayıf")
    if plural and l.part and r.part and r.has(ACC):
        return vote("iki fiilimsi arasında çoğul iyelik rakibi")
    if r.has("INF_MAK") and (l.has("REL_KI_ADJ") or l.pos=="ADP"):
        return vote("ilgi sıfatı veya ilgeçten sonra mastar",True)
    if l.part and r.starts("CONV_") and (l.starts("POSS_2_") or
            (l.has("VOICE_PASS") and s.finite and s.has("TAM_IMP"))):
        return vote("niteleyen fiilimsi ve eylem zinciri",True)
    if l.has("WITH","WITHOUT") and r.part and r.has("CASE_ABL"):
        return vote("türemiş niteleyici ve zaman yan cümlesi",True)
    if l.pos=="CONJ" and r.has("PART_AN") and (m.part or m.has("CASE_ABL")):
        return vote("bağlaçtan sonra sıfat-fiil nesnesi",True)
    if l.pos=="DET" and r.part and not r.has("CASE_GEN"):
        return vote("belirleyici ve fiilimsi",True)
    if l.pos=="DET" and r.has("VN_MA") and r.starts("POSS_") and r.starts("CASE_"):
        return vote("belirleyici ve çekimli eylem adı",True)
    if l.has("CASE_LOC") and r.has("TAM_FUT","PART_FUT") and s.has(GEN):
        return vote("bulunma ve gelecek zamanlı niteleme",True)
    if l.end=="ADJ" and m.form=="en" and r.finite:
        return vote("üstünlük derecesi ve yüklem",True)
    if l.has(ACC) and r.finite:
        return vote("ardışık belirtme adayları",weak=True)
    if r.finite and l.end=="ADJ" and any(w.p and w.p.root==r.p.root and w.finite for w in left[1:]):
        return vote("paralel çekimli yüklemler",True)
    if r.starts("CONV_") and l.pos=="NOUN" and m.pos=="CONJ":
        return vote("sıralı ad ve eylem zinciri",weak=True)
    if l.pos in ("NOUN","PROPN") and not l.starts("CASE_") and l.end in ("NOUN","PROPN"):
        return vote("ad tamlaması rakibi")
    if r.finite or r.part or r.starts("CONV_","INF_","VN_"):
        return vote("etken eylem ve zayıf nesne bağı",weak=True)
    return vote("kanıt yetersiz")
