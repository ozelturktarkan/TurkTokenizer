"""Yalnız P571 adayları, komşu yolları ve P567'nin önerisi kullanılır."""
from experiments.p570_iyelik_ve_belirtme.kural import Cue,decide,pair,path

ARMS=("dar","iyelik","ortak")

def proposal(key,alt,keys,left,right):
    """Hedef yüzeyi, konum, etiket veya veri kümesi almayan üç karşılaştırma kolu."""
    if not (key and alt and key!=alt and key in keys and alt in keys):
        return (), "eksik veya aynı aday"
    p,q=path(key),path(alt)
    l,m=(*left,Cue(),Cue())[:2]
    r,s,u=(*right,Cue(),Cue(),Cue())[:3]
    def extra(why):
        return ("ortak",),why
    if pair(key,alt):
        old=decide(key,alt,keys,left,right)
        if not old["dar"]:
            return (),old["reason"]
        # Bir eylem adının iyelik eki, soldaki adın nesne olduğunu tek başına göstermez.
        if (old["direction"]=="CASE_ACC" and l.pos=="DET" and r.has("VN_MA")
                and r.starts("POSS_") and r.starts("CASE_")):
            if not (r.starts("POSS_1_","POSS_2_") and r.has("CASE_DAT","CASE_ACC")):
                return ("dar",),"eylem adında kişi ve dış hâl desteği yetersiz"
        return ARMS,old["reason"]
    if p.pos=="DET" and q.pos=="PRON" and not p.tags and not q.tags:
        if r.form=="ne" and s.p and s.end in ("NOUN","ADJ"):
            return extra("soru öbeği önünde bağımsız gösterme")
        if r.raw==":" and l.end=="NOUN" and l.starts("POSS_"):
            return extra("iyelikli özne ve açıklama sınırı")
    if p.pos=="ADP" and q.pos=="CONJ" and not p.tags and not q.tags:
        nominal=lambda w:w.end in ("NOUN","PROPN")
        if nominal(l) and nominal(r) and s.form.startswith("arası") and l.has("POSS_3_SING") and r.has("POSS_3_SING"):
            return extra("aralıkta paralel iyelik")
        if nominal(l) and ((nominal(r) and s.form.startswith("arası") and l.p.root==r.p.root)
                or (nominal(s) and u.form.startswith("arası") and l.p.root==s.p.root)):
            return extra("aralıkta ortak ad başı")
    if p.pos==q.pos=="NOUN" and not p.tags and q.tags==("CASE_DAT",) and p.root!=q.root:
        if (r.finite and r.p.root in {"git","gel","var","ulaş"} and not r.has("VOICE_PASS")
                and r.starts("AGR_1_","AGR_2_") and l.pos!="DET" and not m.has("CASE_GEN")):
            return extra("birinci veya ikinci kişi hareket yükleminde yönelme")
    if p.pos=="VERB" and q.pos=="CONJ" and not q.tags and "TAM_AOR" in p.tags:
        if (any(w.p and w.p.root==q.root and w.pos=="CONJ" for w in left)
            and any(w.has("CASE_ABL") for w in left) and any(w.has("CASE_ABL") for w in right)):
            return extra("iki ayrılma öbeğinde yinelenen bağlaç")
    if p.pos=="ADJ" and q.pos=="ADV" and not p.tags and not q.tags:
        if r.part and r.has("VOICE_PASS") and l.end=="ADV" and not r.has("CASE_GEN"):
            return extra("zarf dizisi ve edilgen sıfat-fiil")
        if r.part and r.has("CASE_LOC") and r.starts("POSS_") and not l.has("CASE_GEN"):
            return extra("zaman yan cümlesi önünde zarf")
    return (), "mevcut seçim"
