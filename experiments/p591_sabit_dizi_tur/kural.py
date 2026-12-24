"""Yalnız aynı fiziksel dizideki doğrudan tür alternatiflerini karşılaştır."""
from experiments.p587_dort_grup.kural import Word, PL, P3, GEN, ACC, ABL, DAT, LOC, root
from .hazirla import ARMS

DIK, FUT, WITH = "PART_DIK","PART_FUT","WITH"
P2PL = "POSS_2_PLUR"
CONTENT = {"gerçek","bilgi","haber","iddia","görüş","kanıt","düşünce","beklenti","olasılık"}
BOUNDARY = {".","?","!","…",",",";",":"}


def family(t,q):
    """Aynı kök, kök türü ve ek zincirinde yalnız bir türetimin çıktı türü değişebilir."""
    if not (t.key and q.key and t.key!=q.key and t.pos==q.pos and root(t)==root(q)
            and t.tags==q.tags and t.end!=q.end):
        return ""
    diffs = [(a,b) for a,b in zip(t.p.chain,q.p.chain,strict=True) if a!=b]
    if len(diffs)!=1:
        return ""
    (tag,old),(alt,new) = diffs[0]
    if tag!=alt or (old,new)!=(t.end,q.end):
        return ""
    if t.pos=="VERB" and tag in (DIK,FUT) and {old,new}=={"NOUN","ADJ"}:
        if t.tags[-2:]==(tag,P3 if tag==DIK else P2PL):
            return tag
    if t.pos=="NOUN" and tag==WITH and t.tags==(WITH,) and (old,new)==("ADJ","ADV"):
        return tag
    return ""


def support(kind,t,left,right):
    """2 güçlü, 1 araştırılacak ek destek. Üçüncü alan alternatif yorum uyarısıdır."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s,u,v = (*right,Word(),Word(),Word(),Word())[:4]
    if kind==WITH:
        if r.finite and r.pos=="VERB" and r.has("TAM_COND") and l.end=="ADV":
            return 2,"koşullu yüklemin hemen önünde eylem nitelemesi",""
        if (l.pos=="ADP" and r.nominal and not r.tags and s.finite and root(s) in {"et","eyle"}
                and (not u.raw or u.raw in BOUNDARY)):
            return 1,"ilgeç öbeğinden sonra birleşik eylemi niteleme","Yalın ad da sıfatla nitelenebilir"
    if kind==FUT and t.end=="NOUN" and l.nominal:
        if r.nominal and r.has(ACC) and s.has("CONV_KEN") and any(
                w.finite and w.has("AGR_2_PLUR") for w in right[2:5]):
            return 2,"belirtmeli baş ve zarf-fiilden sonra ikinci çoğul yüklem",""
        if (r.has(GEN) and r.has("VN_MA") and l.has("VN_MA") and s.end=="ADV"
                and u.end=="ADJ" and v.has("VN_MA") and root(v)==root(r)):
            return 2,"tamlayan eylem adı ve niteleme sonrası tekrarlanan baş",""
    if kind==DIK and t.end=="NOUN":
        if (l.pos=="PROPN" and l.has(GEN) and r.nominal and not r.tags and s.finite
                and not s.starts("COP_") and (not u.raw or u.raw in BOUNDARY)):
            return 2,"özel ad tamlayanı, yalın baş ve ayrı çekimli yüklem",""
    if kind==DIK and t.end=="ADJ":
        if (root(t)=="ol" and l.nominal and l.has(P3) and r.nominal and root(r) in CONTENT
                and r.has(P3) and r.has(ACC,GEN,DAT,LOC,ABL)):
            return 2,"iyelikli içerik adına bağlanan önerme",""
        # Dış çekim, başın gerçekten hangi öbeğe bağlı olduğunu tek başına göstermez.
        # Bu örneklerde ad okumasını yalnız geniş kolda karşılaştır ve ayrıca işaretle.
        note = "Sağdaki ad sıfat-fiilin başı da olabilir"
        if (l.has(GEN) and r.end=="ADJ" and s.nominal and s.has(GEN)
                and u.has("VN_MA") and u.has(P3)):
            return 1,"iç içe iki tamlayan ve iyelikli eylem adı",note
        if (r.pos=="NUM" and s.end=="ADJ" and u.nominal and u.has("CASE_INS")
                and v.end=="ADJ" and any(w.has(GEN) for w in right[4:])):
            return 1,"sayı, niteleme ve araç hâlinden sonra uzayan tamlayan",note
        if (l.has(ABL) and r.nominal and r.has(P3) and s.has(DAT) and u.has("CONV_IP")
                and v.finite):
            return 1,"ayrılmalı tümleç ve yönelmeli birleşik eylem zinciri",note
        if (l.has(ACC) and l.has(P3) and r.nominal and r.has(P3) and r.has(LOC)
                and s.end=="ADJ" and u.nominal and v.finite):
            return 1,"iç nesne, iyelikli yer öbeği ve ayrı yüklem",note
        if (l.pos=="CONJ" and r.nominal and r.has(P3) and s.has(LOC) and s.has(P3)
                and u.has("CONV_MADAN") and any(w.finite for w in right[3:])):
            return 1,"bağlaç sonrası iyelikli ad ve olumsuz zarf-fiil öbeği",note
        if (l.has(GEN) and m.pos=="CONJ" and n.has(GEN) and r.has(GEN)
                and s.end=="ADV" and u.end=="ADJ" and any(w.has(DIK) and w.has(ACC) for w in right[3:])):
            return 1,"sıralı tamlayanlar ardından ikinci iyelikli yan cümle",note
    return 0,"ayırıcı kanıt yok",""


def decide(t,ids,paths,left,right,soft_left,soft_right,locked):
    peers = sorted(k for k,seq in paths.items() if ids in seq and k!=t.key)
    choices = []
    for k in peers:
        kind = family(t,Word(t.raw,k))
        if kind and paths[k]==[ids]:
            choices.append((k,kind))
    empty = dict(key=t.key,alt="",arms=[],mode="erteleme",strength=0,reason="uygun tür çifti yok",
                 family="",note="",hint=False)
    if locked:
        empty.update(mode="koruma",reason="önceki karar sabit")
    elif not ids or paths.get(t.key)!=[ids]:
        empty.update(reason="tabanda tekil dizi yok")
    elif len(choices)>1:
        empty.update(reason="birden çok tür geçişi")
    elif choices:
        k,kind = choices[0]
        local = support(kind,t,left,right)
        soft = support(kind,t,soft_left,soft_right) if (soft_left,soft_right)!=(left,right) else local
        votes = {}
        for arm in ARMS:
            hint = arm=="genis" and soft[0]>local[0]
            strength,reason,note = soft if hint else local
            active = strength>0 and (arm=="genis" or strength==2)
            votes[arm] = dict(empty,alt=k,arms=[arm] if active else [],
                              mode="öneri" if active else "erteleme",strength=strength,
                              reason=reason,family=kind,note=note,hint=hint)
        return votes
    return {arm:dict(empty) for arm in ARMS}
