"""Görünen öbekten rol öner. Kaynak etiketi, adres ve karşıt örnekler karar girdisi olamaz."""
from experiments.p593_baglam_ve_ucuncu_okuma.kural import (
    Word, PL, P2, P3, PPL, GEN, ACC, ABL, DAT, DIK, root, QUOTES, STRONG, WEAK, REVIEW, HOLD
)
from .hazirla import ARMS

INS = "CASE_INS"
FIN, PART, ADP, OPT = "çekimli gelecek","sıfat-fiil","ilgeç","istek"
EMPTY = (HOLD,"","")
NOUN_FORMS = {(PL,P3,INS),(P3,DAT),(PL,P3,DAT),(PL,P3)}
CLAUSE = (DIK,PL,PPL,ACC)


def owner(w):
    """Sayıyı yalnız ilgi ekinin bulunduğu yoldan oku."""
    if w.tags not in ((GEN,),(PL,GEN)):
        return ""
    if w.pos==w.end=="PRON":
        if root(w)=="sen" and w.tags==(GEN,):
            return P2
        if root(w)!="o":
            return ""
    elif not (w.nominal and w.pos==w.end):
        return ""
    return PPL if w.has(PL) else P3


def evidence_for(t,left,right,after=()):
    """Komşular yakın olandan uzağa sıralıdır. Bir rol, birbirinden farklı adaylara uyabilir."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s = (*right,Word(),Word())[:2]
    if t.pos=="ADP" and t.form=="göre":
        if l.has(DAT) and (l.nominal or l.end=="PRON"):
            return STRONG,ADP,"yönelme tümleci ilgeci destekliyor"
        if l.has(ACC) and r.raw in {".","!"} and any(
                x.form in {"dilerim","inşallah","keşke"} for x in left[1:] if x.key):
            return WEAK,OPT,"dilek ifadesi, belirtili nesne ve cümle sonu"
        if root(l)=="göz" and r.has("VN_IS") and r.has(DAT):
            return HOLD,"eksilti","olası eksik ikileme, yönelme tümleci ve bağımsız dilek kanıtı yok"
        return EMPTY
    if t.pos=="VERB" and t.tags==("PART_FUT",) and t.end=="ADJ":
        if (m.form in {"nasıl","niçin","neden","nereden"} and l.end=="ADV" and n.nominal
                and (r.has("CONV_MADAN") or (r.has("VN_MA") and r.has(ABL)))
                and s.finite and s.has("POLARITY_NEG")):
            return REVIEW,FIN,"soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek olasılığı"
        if l.has(ACC) and r.nominal and not r.tags and s.finite:
            return STRONG,PART,"açık ad başı ve ayrı çekimli yüklem"
        if l.has(ACC) and m.form=="kim" and r.raw=="?":
            return REVIEW,FIN,"soru zamiri ve nesne ardından gelecek zaman yüklemi"
        return EMPTY
    clause = t.pos=="VERB" and t.end=="NOUN" and t.tags==CLAUSE
    if not (clause or (t.pos==t.end=="NOUN" and t.tags in NOUN_FORMS)):
        return EMPTY
    person = owner(l)
    if person:
        if m.form in {"ve","veya","ile"} or m.has(GEN):
            return HOLD,"zincir","birden çok tamlayan olasılığı"
        return STRONG,person,"hemen soldaki tamlayanın kişi ve sayı bilgisi"
    if clause:
        if r.raw=="," and any(w.tags==CLAUSE and z.finite and z.has("AGR_3_PLUR")
                              for w,z in zip(after,after[1:])):
            return HOLD,"paralel","paralel yan cümle ve çoğul yüklem, örtük öznenin tekilliği belirsiz"
        return HOLD,"yan cümle","aktaran kişinin sayısı, yan cümlenin öznesini belirlemiyor"
    if t.tags==(PL,P3):
        if l.has("PART_AN") and r.has(DIK) and r.has(ACC) and r.has(P3,PPL) and s.finite:
            return REVIEW,ACC,"niteleyici ve adlaşmış yüklem arasında iç nesne olasılığı"
        if l.pos=="DET" and l.form in {"bu","şu"} and r.finite and r.starts("AGR_1_"):
            return REVIEW,ACC,"gösterme belirleyicisi ve birinci kişi yüklemi önünde nesne olasılığı"
        if l.form=="ve" and m.nominal and n.nominal and not m.tags and not n.tags:
            if r.end=="ADJ" and any(w.nominal for w in right[1:]) and any(w.finite for w in right[1:]):
                return WEAK,PPL,"risk sınaması, ortak tamlayanlı eş görevli iki baştan çoğul sahip çıkarımı"
            return HOLD,"eş görev","eş görevli başların sayısı sahip sayısını göstermiyor"
    if t.tags==(PL,P3,INS) and l.tags==(PL,P3) and m.nominal and not m.tags:
        if n.form=="ve" and len(left)>3 and left[3].nominal and left[3].has(PL):
            return WEAK,PPL,"risk sınaması, eş görevli çoğul öbeklerden dış başa çoğul sahip aktarımı"
        return HOLD,"iç öbek","iç baştaki çoğul tek başına dış sahibi belirlemiyor"
    if t.tags==(P3,DAT) and r.raw in QUOTES:
        return HOLD,"alıntı","alıntı sonunda ikinci kişi için açık tamlayan yok"
    if t.tags==(PL,P3,DAT) and l.raw in {"#","*"} and r.starts("CONV_"):
        return HOLD,"işaret","tuş dizisindeki işaretler sahibin sayısını göstermiyor"
    return EMPTY


def compatible(t,q,role):
    """Kök ve dış hâli sabit tut. Sahip sayısı, adın sayısını tek başına çözmez."""
    if role==OPT:
        return q.pos==q.end=="VERB" and q.tags==("TAM_OPT","AGR_3_SING") and root(q)=="gör"
    if role==ADP:
        return q.pos==q.end=="ADP" and q.key==t.key
    if root(t)!=root(q) or t.pos!=q.pos:
        return False
    if role==FIN:
        return q.finite and q.tags==("TAM_FUT","AGR_3_SING")
    if role==PART:
        return q.end=="ADJ" and q.tags==("PART_FUT",)
    if t.end!=q.end or q.end!="NOUN":
        return False
    if role==ACC:
        return q.pos=="NOUN" and q.tags==(PL,ACC)
    if role not in {P2,P3,PPL}:
        return False
    if t.pos=="VERB":
        return q.tags in ((DIK,PL,role,ACC),(DIK,"ZERO_NOUN",PL,role,ACC))
    if t.tags not in NOUN_FORMS:
        return False
    prefix,tail = t.tags[:t.tags.index(P3)],t.tags[t.tags.index(P3)+1:]
    # -ları / -leri hem ayrı çokluk hem de tek bir iyelik biçimiyle çözülebilir.
    return q.tags==prefix+(role,)+tail or (prefix==(PL,) and role==PPL and q.tags==(PPL,)+tail)


def compare(t,q,signal):
    score,role,why = signal
    if not role or t.key==q.key:
        return EMPTY
    if score==HOLD:
        return signal if (q.pos==t.pos or role=="eksilti") else EMPTY
    if compatible(t,q,role):
        # Zayıf aktarım kolu yalnız iyeliği sınar, başın açık çoğul ekini silemez.
        if score==WEAK and role==PPL and t.has(PL) and not q.has(PL):
            return HOLD,role,"zayıf ipucuyla adın çokluğu da değiştirilemez"
        return signal
    if compatible(t,t,role):
        return HOLD,role,why
    return EMPTY


def decide(t,ids,paths,left,right,sl,sr,lock,before=(),after=()):
    """İki kol aynı havuzu tarar. Tek bir destekli aday ve ayrık yol gereklidir."""
    evidence = {}
    main = evidence_for(t,left,right,after)
    wide = evidence_for(t,sl,sr,after) if sl!=left or sr!=right else main
    for k in sorted(paths):
        if k==t.key or lock:
            continue
        q = Word(t.raw,k)
        local = compare(t,q,main)
        soft = compare(t,q,wide) if wide!=main else local
        if local[1] or soft[1]:
            evidence[k] = [local,soft]
    votes = {}
    for arm in ARMS:
        v = dict(arms=[],key=t.key,alt="",ids=[],strength=0,mode="erteleme",family="",
                 reason="ayırıcı kanıt yok",hint=False)
        votes[arm] = v
        if lock:
            v.update(mode="koruma",reason=lock)
            continue
        options,review,holds = [],[],[]
        for k,(local,soft) in evidence.items():
            hint = arm=="genis" and not local[1] and bool(soft[1])
            score,kind,why = soft if hint else local
            if kind:
                bucket = options if score>0 else review if score==REVIEW else holds
                bucket.append((k,score,kind,why,hint))
        if review:
            # Böyle bir okuma yalnız üçüncü aday tablosuna girer.
            v.update(mode="inceleme",family=review[0][2],reason=review[0][3],hint=review[0][4])
        elif len(options)>1:
            v.update(mode="rakip",family=options[0][2],reason=options[0][3]+", birden çok uyumlu aday")
        elif options:
            k,score,kind,why,hint = options[0]
            v.update(alt=k,strength=score,family=kind,reason=why,hint=hint)
            if arm=="dar" and score<STRONG:
                v.update(mode="zayıf")
            elif not ids or ids not in paths.get(t.key,[]) or len(paths[k])!=1 or not paths[k][0]:
                v.update(mode="belirsiz yol")
            elif any(paths[k][0] in seq for other,seq in paths.items() if other!=k):
                v.update(mode="ortak dizi")
            else:
                v.update(arms=[arm],mode="öneri",ids=paths[k][0])
        elif holds:
            v.update(family=holds[0][2],reason=holds[0][3],hint=holds[0][4])
    return votes,evidence
