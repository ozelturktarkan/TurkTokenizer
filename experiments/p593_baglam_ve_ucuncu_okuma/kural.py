"""Yalnız görünen sözcük, aday ve komşularla karşılaştırma. Kaynak ölçümü ayrı."""
from experiments.p587_dort_grup.kural import Word, PL, P3, GEN, ACC, ABL, DAT, LOC, root
from .hazirla import ARMS

PPL = "POSS_3_PLUR"
P2 = "POSS_2_SING"
DIK = "PART_DIK"
# Öneri puanı yalnız karar türünü ayırır. Olasılık olarak yorumlanmaz.
STRONG, WEAK, REVIEW, HOLD = 2, 1, -1, 0
QUOTES = {"'",'"',"“","”","‘","’","«","»"}
TIME = {"gün","hafta","ay","yıl","sabah","akşam","gece","sene","hafta sonu"}


def quoted(left,right):
    def width(side):
        n = 0
        for w in side:
            if w.raw not in QUOTES:
                break
            n += 1
        return n
    n = width(left)
    return n in (1,2) and n==width(right) and len(right)>n and right[n].finite


def temporal_head(w):
    if w.nominal:
        return root(w) in TIME
    # Dar kapsamlı yüzey ipucu. Komşu sözcükte yazım düzeltmesi yapılmaz.
    return not w.key and w.form in {"gun","gunde","gün","günde","günü","sabah","gece"}


def compare(t,q,left,right,before,after):
    """Önce bağımsız biçim ve bağlam kanıtı. İnceleme önerisi hiçbir kolda uygulanmaz."""
    l,m,n = (*left,Word(),Word(),Word())[:3]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    same = root(t)==root(q)
    if t.key==q.key:
        return HOLD,"taban","önceki seçim"
    if t.pos==t.end=="ADJ" and not t.tags and q.pos==q.end=="NOUN":
        if (same and not q.tags and t.raw.istitle() and r.raw.istitle() and r.nominal
                and not r.tags and quoted(left,right[1:])):
            return WEAK,"başlık","tırnaklı iki sözcüklü başlıktaki ad okuması, sıfat görevi de mümkün"
        if (q.tags==(P3,) and root(t)==root(q)+"si" and temporal_head(r)
                and s.end=="ADV" and any(x.finite for x in right[2:])):
            return STRONG,"zaman","zaman adından önce kök ve iyelik çözümlemesi, ardından zarf ve yüklem"
    if (t.pos==t.end=="ADV" and not t.tags and q.pos==q.end=="NOUN" and q.tags==(ABL,)
            and root(t) in {root(q)+"dan",root(q)+"den",root(q)+"tan",root(q)+"ten"}
            and root(q) in {"önce","sonra","erken","geç","evvel"}
            and l.has(ACC) and (r.finite or (not r.key and r.form.endswith(("mistim","mıştım","miştim","mustum","muştum"))))):
        return WEAK,"zaman","nesne ile yüklem arasında zaman bildiren ayrılma biçimi"
    if (t.pos=="ADP" and q.pos=="VERB" and q.has("TAM_OPT") and l.nominal and not l.tags
            and root(l)=="göz" and r.has("VN_IS") and r.has(DAT)):
        return HOLD,"eksilti","yönelme tümleci yok, olası eksik ikilemeden bağımsız istek kipi çıkarılamaz"
    if not (same and t.pos==q.pos):
        return HOLD,"",""
    if (t.pos=="VERB" and t.tags==("PART_FUT",) and t.end=="ADJ"
            and q.finite and q.tags==("TAM_FUT","AGR_3_SING")
            and m.form in {"nasıl","niçin","neden","nereden"} and l.end=="ADV"
            and n.nominal and r.has("CONV_MADAN","VN_MA") and (r.has(ABL) or r.has("CONV_MADAN"))
            and s.finite and s.has("POLARITY_NEG")):
        return REVIEW,"çekimli gelecek","soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek zaman"
    if t.end!=q.end or t.end!="NOUN":
        return HOLD,"",""
    if (t.pos=="VERB" and t.tags[-4:]==(DIK,PL,PPL,ACC)
            and q.tags==t.tags[:-2]+(P3,ACC) and r.raw==","):
        parallel = any(w.tags[-4:]==(DIK,PL,PPL,ACC) and z.finite and z.has("AGR_3_PLUR")
                       for w,z in zip(after,after[1:]))
        if parallel:
            return HOLD,"paralel","virgülden sonraki paralel adlaşma ve çoğul yüklem tekil sahip değişimini desteklemiyor"
        return HOLD,"iyelik","aktaranın sayısı tek başına yan cümledeki kişi ve sayıyı belirlemiyor"
    if t.pos!="NOUN":
        return HOLD,"",""
    if (t.tags==(PL,P3) and q.tags==(PL,ACC) and l.has("PART_AN")
            and r.has(DIK) and r.has(ACC) and r.has(P3,PPL) and s.finite):
        return REVIEW,"belirtme","niteleyiciden sonra iç nesne, iyelikli yan cümle ve ayrı üst yüklem"
    if t.tags==(P3,DAT) and q.tags==(P2,DAT) and r.raw in QUOTES:
        return HOLD,"kişi","alıntı sonu, ikinci kişi için açık tamlayan kanıtı aranmalı"
    if t.tags==(PL,P3,GEN) and q.tags==(PPL,GEN):
        agent = any(root(w)==root(t) and w.has("N_AGENT") and w.has(PL)
                    and w.has(LOC,GEN) for w in left[1:7])
        if (agent and l.has("TAM_COND") and (r.has(ACC) or r.form.endswith(("ını","ini","unu","ünü")))
                and s.nominal and (u.has("VN_MA") or u.form.endswith(("mesi","ması")))):
            return WEAK,"ortak kök","aynı kökten çoğul kişi adı ve onu izleyen iyelik zinciri"
        if (l.nominal and not l.tags and m.raw=="," and before and before[0].nominal
                and not before[0].tags and root(l)!=root(before[0]) and r.has(P3) and r.has(DAT)
                and s.end=="ADJ"):
            return WEAK,"sıralama","virgülle sıralı iki ad ve iyelikli yönelme başı, ortak sahip yorumu"
    if t.tags==(PL,P3) and q.tags==(PL,PPL):
        if (l.has("VN_MA") and m.form=="gibi" and n.nominal and len(left)>=5
                and left[3].form=="ve" and left[4].nominal and r.raw in {";",","}):
            return WEAK,"örnekleme","gibi öncesinde birden çok ad ve sonrasında eylem adlı tamlama"
        if l.form=="ve" and m.nominal and n.nominal:
            return HOLD,"eş görev","eş görevli başlar tek başına çoğul sahip kanıtı sağlamıyor"
    if (t.tags==(PL,P3,"CASE_INS") and q.tags==(PL,PPL,"CASE_INS")
            and l.has(P3) and l.has(PL) and m.nominal):
        return HOLD,"iç içe öbek","iç tamlamadaki ad çoğulu ile dış tamlamanın sahibi ayrı tutuldu"
    if (t.tags==(PL,P3,DAT) and q.tags==(PPL,DAT) and l.raw in {"#","*"} and r.starts("CONV_")):
        return HOLD,"işaret dizisi","işaret dizisindeki çokluk sahibin sayısını göstermiyor"
    return HOLD,"",""


def decide(t,ids,paths,left,right,sl,sr,lock,before=(),after=()):
    """İki kol aynı havuzu tarar. Tek bir destekli aday ve ayrık yol gereklidir."""
    evidence = {}
    for k in sorted(paths):
        if k==t.key or lock:
            continue
        q = Word(t.raw,k)
        local = compare(t,q,left,right,before,after)
        soft = compare(t,q,sl,sr,before,after) if sl!=left or sr!=right else local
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
            v.update(reason="birden çok destekli rakip")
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
