"""Adayı kendi yolu ve iki sabit bağlam görünümüyle değerlendir. Etiket veya adres kullanma."""
from experiments.p585_esit_liderler.kural import Word, support as prior_support, PL, PASS, ACC, DAT, GEN, LOC, ABL, P3

ARMS = ("yerel","ipucu")
END = {".","?","!","…",";"}
TIME = {"gün","hafta","ay","yıl","sene","saat","dakika"}
COUNT = {"defa","kere","kez","tane"}
CONTRAST = {"ama","fakat","ancak","oysa","lakin"}


def root(w):
    return w.p.root if w.key else ""


def support(q,options,left,right):
    """2 güçlü destek, 1 ek ipucu, 0 karar yok. Aynı puanlama tüm adaylara uygulanır."""
    l,m = (*left,Word(),Word())[:2]
    r,s,u,v = (*right,Word(),Word(),Word(),Word())[:4]
    end = not r.raw or r.raw in END
    if q.pos==q.end=="ADV" and not q.tags and q.form=="ne":
        # 'ne alaka' tepkisi ile 'ne kadar', 'ne de' ve sıradan ad sorularını ayır.
        if (l.pos=="CONJ" and l.form in CONTRAST and r.pos=="NOUN" and not r.tags
                and root(r) in {"alaka","alâka"} and m.finite and s.nominal
                and u.has("CONV_KEN")):
            return 2,"karşıtlık bağlacından sonra tepki kalıbı ve zarf-fiilli açıklama"
    if q.pos==q.end=="NUM" and not q.tags and q.form=="bir" and r.nominal and root(r) in COUNT:
        if not r.tags and l.has(LOC) and (s.finite or (s.form=="daha" and u.finite)):
            return 2,"bulunma öbeği ve yüklem arasında sayma birimi"
        if not r.tags and l.form in {"de","da"} and l.pos=="CONJ" and s.form=="daha" and u.has(DAT):
            return 1,"sayma biriminden sonra artış ve yönelme"
    if q.pos==q.end=="ADP" and not q.tags:
        if q.form=="aşkın" and m.pos=="NUM" and root(l) in TIME and l.has(ACC) and r.nominal and s.finite:
            return 2,"sayı ve belirtmeli süreden sonra miktar ilgeci"
        if q.form=="başka" and l.has(ABL) and r.has(PL) and s.form in {"da","de"} and u.part:
            return 2,"ayrılma tümleci ile çoğul öbek arasında dışlama"
        if q.form in {"önce","sonra"}:
            if l.has(ABL) and l.has("VN_MA") and r.has(P3) and s.has("CASE_INS"):
                return 2,"ayrılmalı eylem adını izleyen zaman ilgeci ve yeni öbek"
            if root(l) in TIME and l.has(PL) and r.part and s.has(ACC):
                return 1,"çoğul süre ve sıfat-fiil arasında zaman ilgeci"
    if q.pos==q.end=="CONJ" and not q.tags:
        if q.form=="ile" and l.nominal and r.nominal and s.form in {"arasında","arasındaki"}:
            return 2,"ortak aralık bildiren iki adın bağlanması"
        if q.form=="yalnız" and not left and r.has("TAM_OPT") and r.starts("AGR_1_") and s.end=="ADJ":
            return 1,"cümle başında birinci kişi istek kipine geçiş"
    if q.pos==q.end=="PRON" and not q.tags and q.form in {"bu","o","şu"}:
        if l.has(ABL) and l.part and r.form in {"yana","beri"} and s.raw==",":
            return 2,"ayrılmalı yan cümle ile zaman sınırı arasında gösterme zamiri"
        if r.nominal and r.has(P3) and s.pos=="PRON" and s.starts("COP_") and u.raw=="?":
            return 1,"ad ve soru yükleminden önce bağımsız gösterme olasılığı"
    if q.pos=="VERB" and q.end=="ADJ" and q.has("PART_FUT","PART_DIK") and q.starts("POSS_"):
        if r.nominal and (r.has(ACC,GEN) or s.finite) and any(
                z.pos=="VERB" and z.end=="NOUN" and z.tags==q.tags and root(z)==root(q) for z in options):
            return 2,"çekimli ad başını niteleyen sıfat-fiil, son tür ayrımı"
    if q.pos==q.end=="VERB" and q.has("TAM_FUT") and q.finite:
        if l.has(DAT) and r.has("COP_COND") and root(r)=="ol" and r.starts("AGR_1_"):
            return 1,"yönelme ardından koşullu yardımcı eylem"
    if q.pos=="ADJ" and q.end=="VERB" and q.starts("COP_") and l.has("VN_MA") and l.has(P3) and end:
        if m.has("CASE_INS") and any(z.finite and z.has("POLARITY_NEG") for z in options):
            return 2,"eylem adlı öznenin ardından ek fiilli nitelik"
    if q.pos==q.end=="ADJ" and not q.tags:
        if not left and root(r)=="ol" and r.has("PART_AN") and s.pos=="PRON" and s.starts("COP_") and u.form=="ki":
            return 2,"adlaşmış yardımcı fiil ve zamir yüklemi önünde nitelik"
    if q.pos=="PROPN" and not q.tags and q.raw.istitle() and not left:
        if r.pos=="PROPN" and r.has(GEN) and s.has(DAT) and not l.raw:
            return 1,"tamlayan ekli özel adın ilk bileşeni"
    if q.pos==q.end=="NOUN":
        if q.tags==(P3,):
            if l.nominal and not l.tags and m.has(LOC) and r.has("TAM_PROG1") and root(r)=="bulun" and end:
                return 2,"varlık bildiren yüklemden önce belirtisiz tamlama"
            if l.nominal and not l.tags and m.end=="ADV" and root(r)=="ol" and r.has("TAM_PAST") and s.end=="ADV":
                return 1,"yalın ad ve oluş yüklemi arasında iyelikli baş"
            if l.raw=="," and r.nominal and s.pos=="ADP" and s.form=="gibi" and u.end=="ADJ" and root(v)=="ol":
                return 2,"benzetmeli ad yükleminin öznesinde iyelik"
        if q.tags==(PL,) and l.pos=="DET" and r.has(ABL) and s.has(DAT) and root(r)==root(s) and u.finite:
            return 2,"belirleyicili çoğul özne ve tekrarlı hâl öbeği"
        if not q.tags and l.has(ACC) and l.has(PL) and r.has("ABILITY") and root(r)=="say" and end:
            return 1,"belirtili nesne ardından birleşik yüklemin ad bileşeni"
        if q.tags==(PL,P3,ABL) and l.has("PART_AN") and m.has("VN_MA") and m.has(P3) and (
                r.pos=="PRON" and r.has(P3) and r.starts("COP_")):
            return 1,"iyelikli eylem adından sonra parçayı belirten ayrılma"
    return 0,"ayırıcı bağlam yok"


def resolve(scores,base,lock,arm):
    """Yalnız tek ve farklı bir kimlik dizisi olan, tek başına öndeki adayı geçir."""
    column = "local" if arm=="yerel" else "hint"
    high = max(x[column] for x in scores)
    leaders = [x for x in scores if x[column]==high]
    d = dict(arms=[],key=base,alt="",ids=[],mode="erteleme",reason="destek yok",strength=high)
    if lock:
        return dict(d,mode="koruma",reason=lock)
    if not high:
        return d
    if len(leaders)!=1:
        return dict(d,mode="eşit",reason="birden fazla aday aynı desteği aldı")
    best = leaders[0]
    d.update(alt=best["key"],reason=best[column+"_reason"])
    if best["key"]==base:
        return dict(d,mode="taban")
    if len(best["paths"])!=1 or not best["paths"][0]:
        return dict(d,mode="tekil yol yok")
    ids = best["paths"][0]
    current = next(z for z in scores if z["key"]==base)
    if ids in current["paths"]:
        return dict(d,mode="ortak dizi")
    rivals = [x for x in scores if x["key"]!=best["key"]]
    if arm=="yerel" and (high<2 or any(x[column] or ids in x["paths"] for x in rivals)):
        return dict(d,mode="sınırlı destek")
    return dict(d,mode="öneri",arms=[arm],ids=ids)


def decide(t,pool,left,right,soft_left,soft_right,previous):
    choices = pool["choices"]
    options = [Word(t.raw,z["key"],t.keys) for z in choices]
    lock = ""
    if previous or pool["protected"] or pool["key"]!=t.key:
        lock = "önceki müdahale sabit"
    elif pool["why"]=="bitişik ikileme ayrı kontrol":
        lock = "ikileme kontrolü"
    scores = []
    hints = soft_left!=left or soft_right!=right
    for q,x in zip(options,choices,strict=True):
        local,why = support(q,options,left,right)
        wide,reason = local,why
        if hints:
            # BPE'de seçilmiş ama kabul edilmemiş komşuyu yalnız ek destek olarak kullan.
            plus,detail = support(q,options,soft_left,soft_right)
            old,old_reason = prior_support(q,options,soft_left,soft_right)
            if old>plus and old>prior_support(q,options,left,right)[0]:
                plus,detail = old,old_reason
            if plus>wide:
                wide,reason = plus,"komşu adayı · "+detail
        scores.append(dict(key=q.key,paths=x["paths"],grade=x["grade"],
                           local=local,local_reason=why,hint=wide,hint_reason=reason))
    return dict(key=t.key,lock=lock,hints=hints,scores=scores,
                decisions={k:resolve(scores,t.key,lock,k) for k in ARMS})
