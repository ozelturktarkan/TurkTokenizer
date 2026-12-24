"""Sabit komşularla kök, sözcük türü ve çekim desteği. Kaynak etiketleri burada yok."""
from experiments.p584_iki_aday.kural import Word, previous, ARMS, ACC, GEN, P2, P3, DAT

PL, LOC, ABL, PASS, CAUS = "NUMBER_PL","CASE_LOC","CASE_ABL","VOICE_PASS","VOICE_CAUS"
END = {".","?","!","…",";"}


def same_chain(q,z,skip):
    return z.pos==q.pos=="VERB" and z.end==q.end and z.p.root!=q.p.root and z.has(skip) and (
        tuple(tag for tag in z.tags if tag!=skip)==q.tags)


def support(q,options,left,right):
    """2 birden çok tutarlı ipucu, 1 sınırlı destek, 0 erteleme."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s,u,v = (*right,Word(),Word(),Word(),Word())[:4]
    end = not r.raw or r.raw in END
    rivals = [x for x in options if x.key!=q.key]
    root = q.p.root
    if q.pos=="VERB":
        if q.finite and q.has("TAM_IMP"):
            if q.has(PASS) and q.has("AGR_3_SING") and l.has("COP_COND") and l.has(PASS) and (
                    l.p.root==root and r.has(GEN)):
                return 2,"koşul ile emir aynı kökü ve edilgen çatıyı paylaşıyor"
            if q.tags==("TAM_IMP","AGR_2_PLUR") and end and l.form.endswith(("de","da","te","ta")):
                if m.has(PASS) and m.finite and not l.key and q.form.endswith(("ın","in","un","ün")):
                    return 1,"bulunma biçimi ardından cümle sonu çoğul emir"
            if q.tags==("TAM_IMP","AGR_2_SING"):
                if l.end=="ADJ" and m.pos=="ADP" and r.end=="ADV" and s.finite and s.has("TAM_PROG1"):
                    return 1,"tarz öbeği ve ikinci yargı arasında emir"
                if l.nominal and not l.tags and m.has(P3) and r.raw=="&" and s.has(GEN):
                    return 1,"adı izleyen komut ve ayrı bir başlık"
        if q.has("PART_AN") and q.end=="ADJ":
            if l.nominal and l.tags==(PL,) and m.end=="ADJ" and r.pos==s.pos=="PROPN":
                return 2,"çoğul nesne ve iki parçalı kişi adı arasında sıfat-fiil"
            if r.nominal and r.has(PL) and r.has(LOC) and l.raw.isalpha() and not l.key and m.pos=="PROPN":
                if any(same_chain(q,z,CAUS) for z in rivals):
                    return 1,"bulunma hâlli çoğul baş ve daha kısa ek zinciri"
        if q.finite and not q.starts("VOICE_"):
            if any(same_chain(q,z,CAUS) for z in rivals):
                if end and l.has(ACC) and l.starts("POSS_") and m.has(GEN) and q.has("TAM_FUT"):
                    return 2,"tamlayan ve iyelikli nesne ardından sözlüksel gelecek zaman"
                if end and l.has(PL) and l.has(P3,ACC) and m.end=="ADJ" and q.has("TAM_AOR"):
                    return 1,"nitelemeli çoğul nesne ardından sözlüksel geniş zaman"
                if q.has("TAM_PAST") and l.nominal and not l.tags and m.end=="ADV" and r.pos=="DET" and s.has(LOC):
                    return 1,"yalın nesneli geçmiş zaman ve yeni belirleyici öbeği"
            if end and q.has("TAM_PROG1") and any(same_chain(q,z,PASS) for z in rivals):
                if m.end=="ADV" and l.has(P3) and l.has(DAT) and l.has(PL):
                    return 1,"zarf ve iyelikli yönelmenin ardından sözlüksel eylem"
                if m.end=="ADV" and not l.key and l.raw.isalpha() and q.p.root.endswith(("ıl","il","ul","ül")):
                    return 1,"derece öbeği ve sözlüksel eylem"
            if q.has("POLARITY_NEG") and q.has("TAM_AOR") and l.has(DAT) and l.starts("POSS_") and r.pos=="CONJ":
                if any(same_chain(q,z,"ABILITY") for z in rivals):
                    return 2,"iyelikli yönelme ile olumsuz geniş zaman, ardından bağlaç"
        if q.finite and q.has(PASS) and q.has("TAM_AOR") and q.has("POLARITY_NEG") and l.has(LOC) and (
                m.pos=="PROPN" and r.has("CASE_EQU") and s.raw==","):
            return 1,"bulunma hâli ve görüş bildiren eşitlik öbeği arasında edilgen yüklem"
    if q.pos==q.end=="NOUN":
        if not q.tags:
            if l.pos=="DET" and (r.pos=="ADP" or (r.part and r.has(P3) and s.has(P3))):
                return 2,"belirleyiciden sonra eksiz ad"
            if l.pos=="CONJ" and m.nominal and not m.tags and r.has(PL) and r.has(P3) and r.has(ACC):
                if s.has("VN_MA") and s.starts("POSS_"):
                    return 2,"ortak iyelikli başı niteleyen iki eş görevli ad"
            if l.nominal and l.has(P3) and l.has(DAT) and r.has("CONV_KEN") and r.p.root=="yap":
                return 2,"iyelikli yönelmeden sonra yardımcı eylemin ad bileşeni"
            if not l.key and l.form.endswith(("dan","den","tan","ten")) and m.pos=="PROPN":
                if r.has("TAM_IMP") and r.has("AGR_2_PLUR") and s.raw in END:
                    return 1,"ayrılma ve emir arasındaki yalın nesne"
        if q.tags==(GEN,) and l.pos=="DET" and r.has(P3) and s.part and s.p.root=="ol" and m.end=="ADV":
            if any(z.pos=="NOUN" and z.tags==(GEN,) and z.p.root+"n"==root for z in rivals):
                return 1,"belirleyicili tamlayan ve iyelikli başta uzun kök"
        if q.tags==(P3,) and l.has("VN_MA") and m.has("VN_MA") and r.pos=="PRON" and r.has(GEN) and r.starts("COP_"):
            return 2,"iç içe eylem adları ve ilgi ekli zamir yüklemi"
        if q.tags==(P2,) and l.pos=="CONJ" and r.end=="ADJ" and s.has("TAM_IMP") and s.p.root=="ol":
            return 2,"bağlaç ile sıfat ve üçüncü kişi emri arasında iyelikli özne"
        if q.tags==(P2,) and l.raw=="," and r.finite and r.has("TAM_AOR") and s.end=="ADV" and u.has("INF_MAK"):
            return 1,"ara sınır ve geniş zaman arasında ikinci kişi öznesi"
        if q.tags==("POSS_1_SING",) and l.has("CONV_INCA") and r.has("TAM_PROG1") and r.has(PASS) and s.end=="ADV":
            return 2,"zarf-fiili izleyen iyelikli özne ve üçüncü kişi yüklemi"
        if q.tags==("POSS_1_PLUR",ACC) and l.pos=="ADP" and m.has(ABL) and r.has("TAM_IMP") and r.has("AGR_2_PLUR"):
            if any(z.pos=="NOUN" and z.tags==q.tags and root.startswith(z.p.root) and len(root)>len(z.p.root)
                   for z in rivals):
                return 1,"zaman öbeği ve emir arasındaki iyelikli nesnede uzun kök"
        if q.tags==(PL,LOC) and l.pos=="CONJ" and m.has(P3) and r.nominal and s.raw==",":
            if any(z.has("A_NESS") and z.has(LOC) for z in rivals):
                return 1,"sıralı ad öbeğinde sözlüksel çoğul ve bulunma"
        if q.tags==(DAT,) and l.has(PASS) and l.has("PART_AN") and m.has(LOC) and r.raw[:1].isdecimal():
            if any(z.has("VN_IS") and z.has(DAT) for z in rivals):
                return 1,"edilgen sıfat-fiil ve sayı arasında sözlüksel yönelme"
    if q.pos=="ADJ" and not q.tags:
        if r.has("CONV_INCA") and r.p.root=="ol" and s.end=="ADV" and u.end=="ADJ" and l.has(LOC):
            return 1,"ol- zarf-fiili ile nitelik ve ardından derece öbeği"
        if not left and q.raw.istitle() and r.raw.istitle() and not r.key and s.has(P3) and s.has(LOC) and u.has(DAT):
            return 1,"başta niteleyici, ardından iyelikli yer öbeği"
    if q.pos=="DET" and not q.tags:
        if l.end=="ADJ" and l.has("WITH") and m.has("CASE_INS") and r.nominal and s.has("ABILITY") and s.starts("AGR_1_"):
            return 2,"ilişki sıfatı, ad başı ve birinci kişi yeterliği"
        if l.part and l.has("PART_FUT") and r.form.endswith(("lar","ler")) and s.nominal and u.has(PASS):
            return 1,"sıfat-fiil ve çoğul baş arasında belirleyici"
    if q.pos=="PRON" and q.tags==(P3,) and l.starts("COP_") and m.pos=="DET" and r.pos=="DET" and s.nominal:
        return 2,"ad yükleminin ardından bağımsız yer zamiri ve yeni ad öbeği"
    if q.pos=="CONJ" and not q.tags:
        if any(z.has("COP_COND") for z in rivals):
            if r.has("CASE_INS") and s.pos=="PART" and u.raw=="?" and l.form.endswith(("mı","mi","mu","mü")):
                return 2,"iki soru seçeneği arasında bağlaç"
            if not left and r.has("TAM_EVID") and s.part and s.has(PL) and s.has(ABL) and u.end=="ADV":
                return 1,"cümle başında adlaşmış sıfat-fiilden önce alternatif"
        if l.has(LOC) and m.finite and r.pos=="CONJ" and r.form in {"da","de"} and s.nominal and u.part:
            return 2,"yüklemden sonra bağlaç çifti ve ikinci öbek"
        if l.pos==m.pos=="PROPN" and ("'" in r.raw or "’" in r.raw) and s.has("REL_KI_ADJ") and u.has(PL) and u.has(ACC):
            return 1,"özel adları ortak iyelikli başa bağlama"
    if q.pos=="ADV" and not q.tags:
        if l.has(GEN) and r.nominal and s.has("VN_MA") and s.has(ACC) and u.part and u.has(P3):
            return 2,"tamlayan ile yan cümle arasında soru zarfı"
        if not left and r.end=="ADJ" and s.has(PL) and s.has("COP_PAST") and u.pos=="PRON":
            return 2,"cümle başında sıfat ve çoğul ad yüklemine derece desteği"
        if l.has("VN_MA") and l.has(ABL) and r.has("VN_MA") and r.has(DAT) and s.end=="ADV":
            return 2,"ayrılmalı ve yönelmeli eylem adları arasında tarz zarfı"
        if l.pos=="ADP" and l.form=="ile" and r.has(DAT) and s.has("ABILITY") and u.pos=="PART":
            return 2,"birliktelik ilgecini izleyen zarf ve yönelme"
        if l.raw=="," and r.has("ZERO_NOUN") and r.has(P3) and s.nominal and u.finite:
            return 1,"adlaşmış sıfat öncesinde derece belirteci"
        if l.part and l.has("PART_FUT") and r.pos=="DET" and s.nominal and u.starts("COP_"):
            return 1,"sıfat-fiili izleyen nicelik zarfı ve belirleyicili ad"
        if l.has("TAM_IMP") and l.has("AGR_2_SING") and r.pos=="CONJ" and s.nominal and u.raw==":":
            return 1,"emirden sonra sıralı tarz bildirimi"
        if m.has("REL_KI_ADJ") and l.has("WITH") and not r.key and r.form.endswith(("ıp","ip","up","üp")) and s.end=="ADJ":
            return 1,"zarf-fiil biçimi öncesinde yön zarfı"
    return 0,"ayırıcı bağlam kanıtı yok"


def resolve(scores,base_key,base_paths,base_score,hold):
    d = dict(arms=[],mode="erteleme",alt="",ids=[],reason="ek kanıt yok",strength=0)
    if hold:
        return dict(d,mode="koruma",reason=hold)
    best,second = sorted(scores,key=lambda x:-x["score"])[:2]
    if not best["score"]:
        return d
    if best["score"]==second["score"]:
        return dict(d,mode="eşit",reason="liderler arasında destek eşit")
    d.update(alt=best["key"],strength=best["score"],reason=best["reason"])
    if best["key"]==base_key or best["score"]<=base_score:
        return dict(d,mode="taban")
    if len(best["paths"])!=1 or not best["paths"][0]:
        return dict(d,mode="tekil yol yok")
    ids = best["paths"][0]
    if ids in base_paths:
        return dict(d,mode="ortak dizi")
    shared = any(ids in z["paths"] for z in scores if z["key"]!=best["key"])
    narrow = best["score"]==2 and not second["score"] and not base_score and not shared
    return dict(d,mode="öneri",arms=list(ARMS) if narrow else ["genis"],ids=ids)


def decide(t,tie,choices,left,right,prior):
    top = tie["scores"]
    words = {z["key"]:Word(t.raw,z["key"],t.keys) for z in top}
    words[t.key] = t
    options = list(words.values())
    evidence = {k:support(q,options,left,right) for k,q in words.items()}
    base_score,base_reason = evidence[t.key]
    scores = [dict(key=x["key"],paths=x["paths"],score=evidence[x["key"]][0],
                   reason=evidence[x["key"]][1]) for x in top]
    hold = tie["lock"]
    if not hold and tie["mode"]!="erteleme":
        hold = "P582 veya P583 kararı sabit"
    if not hold and prior and (prior["arms"] or prior["hold"] or prior["base_score"]):
        hold = "P584 önerisi, kilidi veya taban desteği"
    if not hold and any(previous(t,x["key"],left,right)[0]!=x["grade"] for x in choices):
        hold = "P584 komşularıyla puan değişti"
    base_paths = next(x["paths"] for x in choices if x["key"]==t.key)
    d = resolve(scores,t.key,base_paths,base_score,hold)
    return dict(d,scores=scores,hold=hold,base_score=base_score,base_reason=base_reason,
                base_in_top=any(s["key"]==t.key for s in scores))
