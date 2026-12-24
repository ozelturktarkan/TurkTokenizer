"""Aynı P574 önerisine iki bağlam denetimi. Kaynak, adres ve başarı alanı yok."""
from experiments.p574_yanlis_kabul.kural import Cue,path,proposal as previous

ARMS=("temkinli","baglam")

def decision(key,alt,keys,left,right):
    old,why=previous(key,alt,keys,left,right)
    # İyelik kolunda kabul edilen değişiklikler tabanın parçasıdır.
    if "iyelik" in old or "ortak" not in old:
        return (), "taban", why
    p,q=path(key),path(alt)
    l=left[0] if left else Cue()
    r,s,u=(*right,Cue(),Cue(),Cue())[:3]
    if (p.pos,q.pos) in (("DET","PRON"),("NOUN","NOUN")):
        return ARMS,"gösterme" if p.pos=="DET" else "yönelme",why
    if p.pos=="ADP" and q.pos=="CONJ":
        if (l.has("POSS_3_SING") and r.has("POSS_3_SING") and s.form.startswith("arası")
                and not l.starts("CASE_") and not r.starts("CASE_")):
            return ARMS,"paralel iyelik",why
        # Ortak ad kökü tek başına yeterli değil. İki tarafın çekimi ve
        # eylem adı türetimi örtüşmeli. Araya yalnız niteleyici girebilir.
        if s.form.startswith("arası"):
            head,tail=r,s
        elif r.end in ("ADJ","ADV") and u.form.startswith("arası"):
            head,tail=s,u
        else:
            return (),"aralık","öbek sınırı veya araya giren sözcük belirsiz"
        if (l.p and head.p and l.pos==head.pos=="VERB" and l.end==head.end=="NOUN"
                and l.p.root==head.p.root and l.p.chain==head.p.chain and l.starts("VN_","INF_")
                and not l.starts("CASE_","POSS_") and tail.has("CASE_LOC")):
            return ("baglam",),"aralık","aynı eylem adı, aynı çekim ve bulunma hâlli aralık"
        return (),"aralık","ortak başta eş biçimli eylem adı kanıtı yok"
    if p.pos=="ADJ" and q.pos=="ADV":
        if r.has("VOICE_PASS"):
            return (),"sıfat–zarf","edilgen çatı, zarf için ek kanıt gerekli"
        if r.p and r.p.root in {"ol","i","bulun","kal","görün"}:
            return (),"sıfat–zarf","sıfat yüklemi olasılığı"
        if (r.part and r.has("PART_DIK") and r.tags[-1:]==("CASE_LOC",)
                and r.starts("POSS_") and not l.has("CASE_GEN")):
            return ("baglam",),"sıfat–zarf","etken zaman yan cümlesi"
        return (),"sıfat–zarf","zaman yan cümlesi desteği eksik"
    return (),"diğer","ek bağlam yok"
