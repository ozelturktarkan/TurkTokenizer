"""Tamlayan ipucu ile aday değişikliği için gereken kanıtı ayrı kaydet."""
from experiments.p594_karsit_baglam.kural import decide as baseline
from experiments.p595_ad_ve_sahip_cogulu.kural import (
    Word, PL, GEN, ACC, DAT, INS, P2, P3, PPL, DIK, PERSON, STRONG, WEAK, REVIEW,
    admitted, evidence_for, owner, poss, same_head, decide as propose
)


def link(arm,t,v,left,right):
    """Yeni iyelik önerisine bağımsız bir yerel yüklem koşulu uygula."""
    l = left[0] if left else Word()
    r = right[0] if right else Word()
    if v["hint"] or not l.key or owner(l)!=v["family"] or v["strength"]!=STRONG:
        return False,"tamlayan","doğrudan kabul edilmiş ilgi ekli tamlayan yok"
    if not r.finite or r.starts("COP_"):
        return False,"yüklem","hemen sağda kabul edilmiş çekimli fiil yok"
    if r.starts("PART_","CONV_","VN_"):
        return False,"fiilimsi","sağ komşuda ek bir fiilimsi katmanı var"
    # Dış hâl yoksa özne okuması için üçüncü kişi gerekir.
    if not t.has(ACC,DAT,INS) and not r.starts("AGR_3_"):
        return False,"kişi","yalın başla üçüncü kişi yüklem uyumu yok"
    if arm=="dar" and l.pos!="PRON":
        return False,"ad","dar kol zamir tamlayan arar"
    return True,"bağ","açık tamlayan ve bitişik çekimli fiil"


def decide(t,ids,paths,left,right,sl,sr,lock,before=(),after=()):
    """Önce iki eski işlevi aynı adaylarla çalıştır. Kayıtlı seçim veya hedef listesi okunmaz."""
    args = (t,ids,paths,left,right,sl,sr,lock,before,after)
    votes,proof = propose(*args)
    prior = None
    for arm,v in votes.items():
        v.update(proposed=bool(v["arms"]),basis="",owner_pos="",predicate="",direct=False)
        if not v["arms"]:
            continue
        if prior is None:
            prior,_ = baseline(*args)
        old = prior[arm]
        v.update(owner_pos=left[0].end if left else "",predicate=right[0].key if right else None,
                 direct=bool(right and right[0].finite))
        # İki işlev de sıfırdan aynı yeni anahtarı ve diziyi öneriyorsa ek bir geçersiz kılma yok.
        if old["arms"] and old["alt"]==v["alt"] and old["ids"]==v["ids"]:
            v["basis"] = "ortak"
            continue
        if v["family"] in PERSON:
            ok,tag,why = link(arm,t,v,left,right)
        else:
            ok,tag,why = False,"tür","ek iyelik kanıtının dışında"
        v["basis"] = tag
        if ok:
            v["reason"] += ", "+why
        else:
            # İpucu ve önerilen anahtar inceleme için kalır, fiziksel dizi değişmez.
            v.update(arms=[],ids=[],mode="erteleme",reason=why)
    return votes,proof
