"""Kapanmış kayıtları inceleme. Karar katmanı bu dosyayı içe aktarmaz."""
from collections import Counter
from experiments.p521_dort_dal_uyumu.bag import parse
from .hazirla import require

FAMILIES={"türetme":6,"eksiz":3,"hâl":4,"sıfat":2}


def explain(base,ref,f):
    """P533 proposal içindeki olumlu koşulun yokluğu. P534 aynı havuzu kullandı."""
    a,b=parse([base,ref])
    if b.tags[:2] in (("WITHOUT","A_NESS"),("PART_AOR","A_NESS"),("VOICE_CAUS","VN_MA")):
        require(b.tags[2:]==a.tags,"Türetimin dış çekimi")
        return "türetme",b.tags[0]+" + "+b.tags[1]+" önünde kural tek türetimle sınırlı"
    if not b.tags and b.pos=="ADV":
        require(not f["next_pronoun"],"Zamir denetimi")
        return "eksiz","Eksiz zarf için sağda beklenen yalın zamir yok"
    if not b.tags and b.pos=="NOUN":
        require(not f["compound"] and f["base_forms"]>=2,"Ad denetimi")
        return "eksiz","İyelikli baş yok ve önceki ad kökünün çekim desteği yüksek"
    if b.suffix("CASE_ACC") and a.suffix("POSS_3_SING"):
        if a.lemma!=b.lemma:
            return "hâl","Türetimle birlikte dış çekim değişiyor, doğrudan hâl kuralı aynı kökü istiyor"
        if f["becoming"]:
            return "hâl","Sağdaki ol- adayı belirtme alternatifini engelledi"
        require(not f["clause"] and not f["through"] and not f["modifier"],"Nesne kanıtı")
        return "hâl","Tamlayan var, sağda uygun iyelikli fiilimsi veya nesne kanıtı yok"
    if b.pos=="NOUN" and b.end=="ADJ" and b.tags==("WITH",):
        return "sıfat","Ad kökünden +WITH ile türetilen sıfat eski öneri kurallarında yok"
    raise ValueError("Önceki yol sınıflandırılamadı")


def diagnose(a,r,ref):
    key=ref["gold_key"]
    old={z["key"] for z in r["facts33"]["votes"]}|set(r["ek32"])
    require(key in r["candidates"] and (not r["allowed"] or key in r["allowed"])
            and key not in old,a+" P21 ve P533 önerileri")
    group,why=explain(r["ek32"][0],key,r["facts33"]["signals"])
    options=[v for v in r["facts35"]["options"] if v["source"]=="yol" and v["key"]==key]
    require(len(options)<=1 and all(z["group"]==group for z in options),a+" öneri türü")
    alt=options[0] if options else {}
    return dict(address=a,raw=r["raw"],branch=r["branch"],context=r["context"],family=group,
                old_block=why,reference=key,base=r["ek32"][0],prior=r["ek34"][0],
                candidates=len(r["candidates"]),old_pool=len(old),in_candidates=1,permitted=1,
                in_prior_pool=0,proposed=int(bool(options)),eligible=int(alt.get("level",0)>0),
                evidence=alt.get("reason","Yeni önerilere de girmedi"),
                narrow=int(r["dar35"]==[key]),selected=int(r["ek35"]==[key]),
                joint_reason=r["rule35"]["ek35"]["reason"],choice=r["ek35"][0])


def counts(rows):
    require(Counter(r["family"] for r in rows)==FAMILIES,"15 konumun nedenleri")
    return [dict(family=g,n=n,**{k:sum(r[k] for r in rows if r["family"]==g)
            for k in ("proposed","eligible","narrow","selected")}) for g,n in FAMILIES.items()]
