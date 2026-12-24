"""P578'de eşit çıkan yolları sabit P581 komşularıyla karşılaştır."""
from experiments.p578_tum_adaylar.kural import Word, difference, OWNER, evidence as earlier

ARMS = ("dar","genis")
P3, ACC = "POSS_3_SING","CASE_ACC"
P2, DAT = "POSS_2_SING","CASE_DAT"
GEN, ABL = "CASE_GEN","CASE_ABL"
COND = ("COP_COND","TAM_COND")


def support(t,q,left,right):
    """2 iki kanıtlı öneri, 1 yalnız geniş kolda denenecek öneri, 0 erteleme."""
    if t.key==q.key:
        return 0,"taban"
    l,m = (*left,Word(),Word())[:2]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    diff = difference(t.p,q.p)
    if diff=="kök":
        if q.pos==q.end=="NOUN" and l.has(GEN):
            owner = OWNER.get(l.p.root) if l.pos=="PRON" else None
            if owner and q.has(owner) and not t.has(owner) and not q.starts("CASE_"):
                if q.tags in ((owner,),("NUMBER_PL",owner)) and r.has(DAT) and s.finite:
                    return 2,"açık kişi, yalın ad ve yönelme tümleçli yüklem"
                if q.tags in ((owner,),("NUMBER_PL",owner)):
                    return 1,"açık kişi ve iyelikli ad"
            if t.pos=="ADV" and q.tags==(P3,ABL) and r.part and s.nominal:
                return 1,"ilgi ekli tamlayan ve ayrılma hâlli iyelik"
        if t.pos=="NOUN" and q.pos=="VERB" and q.end=="NOUN" and q.tags==("INF_MAK",):
            if l.has(ACC) and m.part and r.raw and s.p and s.p.root=="değil":
                return 2,"nitelenmiş nesne ve olumsuz ad yüklemi öncesinde mastar"
            if l.has(ACC) and (r.end=="ADJ" or r.starts("COP_")):
                return 1,"belirtmeli nesne ve mastar"
        if q.pos=="VERB" and q.tags==("TAM_IMP","AGR_2_SING") and t.nominal:
            if l.pos=="PRON" and l.form=="sen" and r.pos=="PRON" and r.form=="ben":
                return 2,"açık ikinci kişi ve sonraki cümlede değişen özne"
            if l.has("CASE_INS") and any(w.has("TAM_IMP") for w in right[:5]):
                return 1,"araç tümleci ve sıralı emir"
        if t.pos=="ADV" and q.pos=="NOUN" and q.tags==("CASE_LOC",):
            if l.part and l.starts("POSS_") and m.has(GEN) and r.nominal:
                return 2,"tamlayanlı sıfat-fiilin ardından yer bildiren ad"
            if l.end=="ADJ" and r.pos=="PRON" and s.starts("POSS_"):
                return 1,"niteleyici ardından bulunma hâlli baş"
        if t.pos=="NOUN" and q.pos=="VERB" and q.tags==("PART_AN",) and q.end=="ADJ":
            if l.has("NUMBER_PL") and r.end=="PROPN" and s.end=="PROPN":
                return 2,"çoğul nesneden sonra özel adı niteleyen sıfat-fiil"
        if (q.pos=="ADP" and not q.tags and t.nominal and t.has(DAT) and l.has(ABL)
                and l.pos=="PRON" and r.end=="ADJ" and s.pos=="DET"):
            return 1,"ayrılma hâlli zamir ve niteleme öbeği arasında ilgeç"

    elif diff=="kök türü":
        if t.pos=="NOUN" and q.pos=="PRON" and t.tags==q.tags and q.p.root in {"bura","şura","ora"}:
            if q.has(DAT) and l.starts("CONV_") and r.nominal and s.has("TAM_OPT"):
                return 2,"zarf-fiil ve istek kipli eylem arasında yön gösteren zamir"
            if q.has(ABL) and l.has(ACC) and r.finite and s.finite and s.p.root=="ol":
                return 2,"nesne ve birleşik yüklem arasında çıkış noktası"
            if q.has(DAT,ABL,"CASE_LOC") and (r.finite or r.starts("CONV_")) and not l.has(GEN):
                return 1,"fiil öncesinde çekimli yer zamiri"
        if q.tags:
            return 0,"ekli tür rakibi"
        if q.pos=="ADV":
            if t.pos=="PRON" and r.end=="ADJ" and s.finite and s.p.root=="ol" and l.raw==",":
                return 2,"öbek başı, sıfat ve yardımcı fiil öncesinde derece zarfı"
            if t.pos=="ADJ" and r.raw.isdecimal() and s.pos=="NUM":
                return 2,"rakam ve sayı adı öncesinde derece zarfı"
            if t.pos=="ADJ" and r.pos=="CONJ" and s.end=="ADV" and u.finite and u.has("ABILITY"):
                return 2,"sıralı tarz zarfları ve yeterlik yüklemi"
            if t.pos=="ADJ" and l.form=="en" and r.end=="ADV" and s.nominal:
                return 1,"üstünlük ve soru zarfı"
            if t.pos=="ADP" and l.starts("CONV_") and r.has("VN_MA") and r.starts("POSS_"):
                return 1,"iki fiilimsi arasında tarz zarfı"
        if q.pos=="ADP" and t.pos=="ADJ" and l.abl and r.pos=="DET" and s.nominal:
            return (2 if u.finite else 1),"ayrılma hâli ile belirleyicili ad arasında ilgeç"
        if q.pos=="DET" and t.pos=="ADJ" and r.nominal and s.finite and s.has("ABILITY"):
            return 1,"ad başı ve yeterlik yüklemi öncesinde belirleyici"
        if q.pos=="ADJ" and t.nominal and r.pos=="CONJ" and s.end=="ADJ" and u.nominal:
            if u.starts("POSS_") and u.has("NUMBER_PL"):
                return 2,"ortak çoğul başa bağlı iki sıfat"
            return 1,"bağlaç ile sıralı sıfatlar"
        if q.pos=="NOUN" and t.has("TAM_IMP") and r.nominal and not l.has(ACC):
            if l.nominal and r.tags==() and s.finite and s.has("ABILITY"):
                return 2,"ölçü ve yalın ad ile kurulan nesne öbeği"
            if l.pos=="ADP" and r.possible("NOUN",P3) and s.pos==u.pos=="CONJ":
                return 2,"seçenek bağlaçları öncesinde iyelikli baş olasılığı"
        if q.pos=="NOUN" and t.pos=="ADJ" and l.has(ABL) and r.has("TAM_IMP") and r.starts("AGR_2_"):
            return 1,"ayrılma tümleci ve emir arasında yalın nesne"

    elif diff=="ek zinciri":
        if q.pos==q.end==t.end=="NOUN" and t.p.chain[:-1]==q.p.chain[:-1]:
            if t.has(ACC) and q.has(P3) and not q.starts("CASE_"):
                if l.nominal and not l.starts("CASE_","POSS_"):
                    if r.nominal and not r.tags and s.has(P3) and (s.starts("COP_") or u.raw in (".","!")):
                        return 2,"tamlamayı izleyen iyelikli ad yüklemi"
                    if r.pos=="DET" and s.has("CONV_KEN") and m.pos=="DET":
                        return 2,"belirleyicili tamlama ve yeni zarf-fiil öbeği"
                    if r.pos=="CONJ" and s.has("NUMBER_PL","CASE_LOC") and m.raw==",":
                        return 1,"sıralı ad ve bağlaç"
                    if r.pos=="ADP" and not r.starts("TAM_"):
                        return 1,"ilgeç öncesinde belirtisiz tamlama"
                    if r.raw in ("'","”",'"') and l.has("A_NESS"):
                        return 1,"tırnak sonunda türemiş tamlayan ve baş"
                if l.possible("NOUN") and r.pos==s.pos=="CONJ" and u.raw.isdecimal():
                    return 2,"seçenek ve sayıyla devam eden ad öbeği"
                if l.has("VN_MA") and not l.starts("CASE_") and r.form.endswith(("dir","dır","dur","dür")):
                    return 1,"eylem adı ve bildirme ekli yüklem"
                if l.raw.istitle() and r.pos=="ADP" and s.has(ACC):
                    return 1,"adlı tamlama ve ilgeç ardından ayrı nesne"
            if t.has(P3) and q.has(ACC) and not q.starts("POSS_"):
                if l.pos=="NUM" and r.pos=="DET" and s.has(DAT) and u.finite and not u.has("VOICE_PASS"):
                    return 2,"sayıyla sınırlı nesne ve yönelme tümleçli etken yüklem"
                if l.pos=="CONJ" and r.has(DAT) and s.has("CONV_IP") and not s.has("VOICE_PASS"):
                    return 2,"sıralı nesne ve yönelme tümleçli zarf-fiil"
                if l.end=="ADJ" and r.has("CONV_KEN") and s.part and q.has("NUMBER_PL"):
                    return 1,"niteleme ardından çoğul nesne ve zarf-fiil"
                if l.starts("CONV_") and r.has("CONV_IP") and not r.has("VOICE_PASS"):
                    return 1,"iki zarf-fiil arasında belirtmeli nesne"
        if (t.pos==q.pos=="NOUN" and t.tags==(P3,DAT) and q.tags==(P2,DAT)
                and l.part and l.has(P2) and not any(w.has(GEN) for w in left[:3])):
            return 1,"ikinci kişi sıfat-fiili ile yönelme hâlli baş"
        if (q.pos=="PRON" and not q.tags and t.tags==(P3,) and l.has(GEN)
                and r.p and r.p.root==q.p.root and r.pos=="PRON" and r.has(ACC)):
            return 2,"tamlayan ardından yinelenen dönüşlülük zamiri"

    elif diff=="son tür" and q.pos=="VERB":
        if q.end=="ADJ" and q.has("PART_FUT") and t.has("TAM_FUT") and q.p.chain[:-1]==t.p.chain[:-2]:
            if r.finite and r.p.root=="ol" and r.has(*COND):
                return 2,"aynı çatıdaki gelecek sıfat-fiili ve koşullu yardımcı"
            if q.has("POLARITY_NEG") and r.pos=="ADP" and r.form=="kadar":
                return 2,"olumsuz gelecek sıfat-fiili ve derece ilgeci"
            if l.nominal and m.has(DAT) and r.form.endswith(("dedir","dadır","tedir","tadır")):
                return 2,"yönelme ve bulunma hâlli ad yüklemi arasında niteleme"
            if l.has(DAT) and r.raw and s.p and s.p.root=="ol":
                return 1,"yönelme tümleci ve yardımcı fiilden önce niteleme"
        if q.finite and q.has("TAM_EVID") and t.has("PART_MIS") and r.finite and r.p.root==q.p.root:
            if r.has("ABILITY") and r.starts("AGR_2_"):
                return 1,"aynı kökte yeterlik bildiren ikinci çekimli fiil"
        if q.has("PART_DIK") and q.end=="ADJ" and t.end=="NOUN" and l.has(GEN) and r.nominal and s.finite:
            return 1,"tamlayan ve yüklem arasındaki sıfat-fiil"
    return 0,"yeterli ek bağlam yok"


def resolve(scores,base_key,base_paths,stable,lock=""):
    """En güçlü desteği paylaşan farklı çözümlemeler varsa seçim yapma."""
    result = dict(arms=[],alt="",ids=[],strength=0,reason="",mode="erteleme")
    if lock:
        return dict(result,mode=lock)
    if not stable:
        return dict(result,mode="önceki sıralama değişti")
    strength = max((s["score"] for s in scores),default=0)
    if not strength:
        return result
    top = [s for s in scores if s["score"]==strength]
    result["strength"] = strength
    if len(top)!=1:
        return dict(result,mode="ek kanıt eşit")
    best = top[0]
    result.update(alt=best["key"],reason=best["reason"])
    if best["key"]==base_key:
        return dict(result,mode="taban")
    if len(best["paths"])!=1 or not best["paths"][0]:
        return dict(result,mode="tek fiziksel yol yok")
    if best["paths"][0] in base_paths:
        return dict(result,mode="ortak kimlik")
    active = list(ARMS) if strength==2 and sum(x["score"]>0 for x in scores)==1 else ["genis"]
    return dict(result,mode="öneri",arms=active,ids=best["paths"][0])


def decide(t,choices,left,right,lock=""):
    level = max(x["grade"] for x in choices)
    current = next(x for x in choices if x["key"]==t.key)
    rescore = {v["key"]:earlier(t,v["key"],left,right)[0] for v in choices}
    stable = all(rescore[v["key"]]==v["grade"] for v in choices)
    scores = []
    for item in choices:
        if item["grade"]!=level:
            continue
        q = Word(t.raw,item["key"],t.keys)
        points,reason = support(t,q,left,right)
        scores.append(dict(key=q.key,score=points,reason=reason,paths=item["paths"]))
    d = resolve(scores,t.key,current["paths"],stable,lock)
    return dict(d,stable=stable,lock=lock,level=level,tied=len(scores),scores=scores)
