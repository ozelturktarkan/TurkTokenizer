"""İki liderde kök, tür ve çekim için ortak bağlam ipuçları."""
import re
from experiments.p578_tum_adaylar.kural import Word, evidence as previous

ARMS = ("dar","genis")
GEN, ACC, DAT = "CASE_GEN","CASE_ACC","CASE_DAT"
P2, P3 = "POSS_2_SING","POSS_3_SING"
END = {".","!","?","…",":"}
ABL_END = re.compile(r"['’](?:dan|den|tan|ten)[ \t\u00a0]+\Z",re.I)
NESS = ("lık","lik","luk","lük","lığa","liğe","luğa","lüğe")


def evidence(q,others,left,right,before,parallel):
    """Aynı işlev tabana ve iki lidere uygulanır. Eşit destekte karar ertelenir."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s,u,v = (*right,Word(),Word(),Word(),Word())[:4]
    end = not r.raw or r.raw in END
    root = q.p.root
    rivals = [o for o in others if o.key!=q.key]
    if q.pos=="VERB":
        # Ek zincirindeki ortak parçalar ve nesne/yüklem bağlantısı.
        if q.has("TAM_PROG1") and q.finite and any(
                z.pos=="VERB" and z.tags==q.tags and z.p.root in (root+"e",root+"a") for z in rivals):
            if l.part and l.has(ACC) and l.starts("POSS_") and r.pos=="PART" and s.raw=="?":
                return 2,"iyelikli yan cümle nesnesi ve soru parçacığı"
            if r.pos=="CONJ" and r.form=="ki" and s.nominal:
                return 1,"bildirme cümlesini başlatan bağlaç"
        if q.part and q.end=="ADJ" and q.has("PART_DIK") and q.has(P2) and r.has(P2) and r.has(DAT):
            if not q.starts("VOICE_") and l.raw==s.raw==",":
                return 1,"iki sınırda kişi uyumlu ad başı ve yalın fiil kökü"
        if q.has("VOICE_PASS") and any(z.pos=="VERB" and z.p.root!=root and
                not z.has("VOICE_PASS") and z.p.root.endswith("n") for z in rivals):
            if q.has("ABILITY") and q.finite and end and l.nominal and not l.tags and m.has(DAT):
                return 2,"yönelme ve yalın özneyle edilgen yeterlik"
            if q.has("VN_MA") and q.has(P3) and l.has(DAT) and l.has(P3) and m.nominal:
                return 2,"iyelikli yönelme öbeğini izleyen edilgen eylem adı"
            if q.has("PART_AN") and q.end=="ADJ" and r.nominal and l.form=="satın":
                return 1,"birleşik eylemden edilgen niteleme"
        if q.finite and not q.has("VOICE_CAUS") and any(z.has("VOICE_CAUS") and
                z.p.root!=root and tuple(x for x in z.tags if x!="VOICE_CAUS")==q.tags for z in rivals):
            if q.has("VOICE_PASS") and l.has("CONV_IP") and l.has("VOICE_PASS") and end:
                return 2,"sıralı iki edilgen eylem ve ortak çatı"
            if q.has("ABILITY") and l.has("VN_IS") and l.has(DAT) and end:
                return 1,"eylem adlı yönelme öbeğinden sonra yeterlik"
        if q.finite and q.has("TAM_PROG1") and not q.starts("VOICE_") and any(
                z.has("VOICE_PASS") and z.p.root!=root for z in rivals) and end:
            if m.end=="ADV" and not l.key and l.raw.isalpha():
                return 1,"derece öbeğinden sonra sözlüksel fiil olasılığı"
        if q.tags==("TAM_IMP","AGR_2_SING") and r.end=="ADJ" and s.pos=="CONJ" and v.raw==":":
            return 1,"sıralı tarz öbeği ve emir"
    if q.pos==q.end=="NOUN":
        if not q.tags and l.pos=="DET" and r.pos=="ADP":
            return 2,"belirleyici ve ilgeç arasında eksiz ad"
        if any(z.end=="ADV" and z.p.root!=root for z in rivals):
            if q.tags==("CASE_LOC",) and l.end=="ADJ" and r.form=="herkes" and s.pos=="PRON":
                return 1,"niteleyici ardından yer bildiren ad ve yeni özne"
            if q.tags==("CASE_ABL",) and l.finite and r.has("NUMBER_PL") and s.raw in END:
                return 1,"bitimli fiil ardından ayrılma ve çoğul ad"
        if q.tags==(ACC,) and any(z.p.root==root and z.tags==(P3,) for z in rivals):
            if (l.end=="ADJ" and m.pos=="CONJ" and r.end in {"ADJ","ADV"} and s.has("VN_MA")
                    and u.has(DAT) and u.has(P3)):
                return 2,"sıralı sıfatlar ve eylem adının nesnesi"
            if l.raw=="," and r.end=="ADV" and s.finite and s.has("POLARITY_NEG") and s.starts("AGR_1_"):
                return 2,"sınırdan sonra nesne, zarf ve olumsuz birinci kişi"
            if m.raw.isdecimal() and r.raw.isdecimal() and l.form.endswith(NESS) and s.form.endswith(NESS):
                if u.has("INF_MAK") and v.pos=="ADP":
                    return 2,"iki sayılı ölçü öbeği ve amaç bildiren mastar"
        if q.tags==(P3,) and any(z.p.root==root and z.tags==(ACC,) for z in rivals):
            if l.nominal and not l.tags and m.nominal and r.has("CASE_LOC") and r.has(P3) and s.has(P3):
                return 2,"iki adın ardından iyelikli ilişki öbeği"
            if (l.nominal and not l.tags and m.form in {"biraz","birkaç"} and
                    (r.has("TAM_IMP") or (not r.key and r.form.endswith(("ınız","iniz","unuz","ünüz"))))):
                return 1,"miktar öbeği ve emir arasında tamlama"
            if q.raw.istitle() and l.end=="PROPN" and r.end=="PROPN" and u.starts("COP_"):
                return 2,"özel adlar arasında iyelikli baş ve ad yüklemi"
            if r.pos=="ADP" and r.form=="ile" and not l.key and l.raw.isalpha():
                if l.raw[1:].lower()!=l.raw[1:] and s.has(ACC):
                    return 2,"karma büyük harfli tamlayan ve ilgeçten sonraki nesne"
                if m.pos=="DET" and not s.key and s.form.endswith(("ılmaz","ilmez","ulmaz","ülmez")):
                    return 1,"belirleyicili tamlama ve edilgen olumsuzluk"
        if q.tags==(P2,DAT) and parallel and r.nominal and s.finite and s.starts("AGR_1_"):
            if l.has(P2) or (not l.key and l.form.endswith(("dığın","diğin","duğun","düğün","tığın","tiğin","tuğun","tüğün"))):
                return 1,"virgülle sıralı iki ikinci kişi yönelmesi"
    if q.pos=="ADJ" and q.end=="ADJ" and not q.tags:
        if l.has(GEN) and r.part and r.p.root=="ol" and r.has(ACC) and s.finite:
            return 2,"tamlayan ve nesne olan yardımcı fiil arasında sıfat"
        if r.part and r.p.root=="ol" and r.has("CASE_ABL") and s.pos=="ADP" and u.has(GEN):
            return 1,"ayrılma ve ilgeçle kurulan yan cümlede sıfat"
    if q.pos=="NOUN" and q.end=="ADJ" and q.tags==("WITH",):
        if l.pos=="DET" and r.has(DAT) and s.nominal and u.has("PART_FUT"):
            return 1,"belirleyici ve yönelmeli ad arasında türemiş sıfat"
        if l.part and r.has("NUMBER_PL") and r.has(ACC) and s.pos=="CONJ" and u.pos=="PART":
            return 1,"sıfat-fiil ve çoğul nesne arasında türemiş sıfat"
    if q.pos=="PRON" and not q.tags and any(z.pos=="DET" for z in rivals):
        if r.end=="ADJ" and s.p and s.p.root=="ol" and s.has("PART_MIS","TAM_EVID") and u.raw in END:
            return 2,"sıfat ve yardımcı eylemden önce bağımsız zamir"
        if not left and r.end=="ADJ" and s.pos=="PROPN" and s.has(GEN):
            return 1,"cümle başında sonraki tamlayandan ayrı zamir"
    if q.pos=="ADV":
        if q.end=="ADV" and q.has("WITH") and r.finite and r.has("TAM_COND") and l.end=="ADV":
            return 1,"koşullu fiil öncesinde tarz okuması"
        if not q.tags:
            if l.end=="ADV" and s.part and u.nominal and u.has("NUMBER_PL") and v.finite:
                return 2,"soru zarfı ve nitelemeli çoğul baş"
            if r.nominal and s.raw=="-" and u.nominal and v.has("CASE_LOC"):
                return 2,"aralık bildiren zaman öbeği öncesinde sınırlama"
            if end and l.has("ABILITY") and l.finite and m.pos=="CONJ":
                return 1,"yeterlik eyleminden sonra cümle sonu zarfı"
    if q.pos=="ADP" and not q.tags and r.pos=="DET" and s.nominal and u.finite:
        if not left and ABL_END.search(before) and u.has("POLARITY_NEG"):
            return 2,"korunan aralıktaki ayrılma eki ve olumsuz yüklem"
    return 0,"ayırt edici ek kanıt yok"


def resolve(scores,base_key,base_paths,base_score,hold):
    d = dict(arms=[],mode="erteleme",alt="",ids=[],reason="destek yok",strength=0)
    if hold:
        return dict(d,mode="koruma",reason=hold)
    best,second = sorted(scores,key=lambda x:-x["score"])
    if not best["score"]:
        return d
    if best["score"]==second["score"]:
        return dict(d,mode="eşit",reason="iki aday aynı desteği aldı")
    d.update(alt=best["key"],strength=best["score"],reason=best["reason"])
    if best["key"]==base_key or best["score"]<=base_score:
        return dict(d,mode="taban")
    if len(best["paths"])!=1 or not best["paths"][0]:
        return dict(d,mode="tekil yol yok")
    ids = best["paths"][0]
    if ids in base_paths or ids in second["paths"]:
        return dict(d,mode="ortak dizi")
    arms = ARMS if best["score"]==2 and not second["score"] and not base_score else ("genis",)
    return dict(d,mode="öneri",arms=list(arms),ids=ids)


def decide(t,pair,choices,left,right,before,parallel):
    top = pair["scores"]
    words = {x["key"]:Word(t.raw,x["key"],t.keys) for x in top}
    words[t.key] = t
    evidence_by_key = {k:evidence(q,list(words.values()),left,right,before,parallel) for k,q in words.items()}
    base_score,base_reason = evidence_by_key[t.key]
    scores = [dict(key=x["key"],paths=x["paths"],score=evidence_by_key[x["key"]][0],
                   reason=evidence_by_key[x["key"]][1]) for x in top]
    hold = pair["lock"]
    if not hold and pair["mode"]!="erteleme":
        hold = "P582–P583 seçimi veya önceki puan değişimi"
    if not hold and any(previous(t,x["key"],left,right)[0]!=x["grade"] for x in choices):
        hold = "P583 komşularıyla puan değişti"
    base_paths = next(x["paths"] for x in choices if x["key"]==t.key)
    d = resolve(scores,t.key,base_paths,base_score,hold)
    return dict(d,scores=scores,hold=hold,base_score=base_score,base_reason=base_reason,
                base_in_pair=any(s["key"]==t.key for s in scores))
