"""İki kol aynı P588 görünümünü kullanır. Referans, adres ve ölçüm grubu girdi değildir."""
from experiments.p587_dort_grup.kural import Word, PL, P3, LOC, ACC, GEN, DAT, ABL, PASS, root
from .hazirla import ARMS

PPL = "POSS_3_PLUR"
P2 = "POSS_2_SING"
DIK = "PART_DIK"
ZERO = "ZERO_NOUN"
END = {".","?","!","…"}
QUOTES = {"'",'"',"’","”","»"}


def noun(w):
    return w.pos==w.end=="NOUN"


def named_gen(w):
    return (w.has(GEN) and w.pos=="PROPN") or (
        w.raw[:1].isupper() and w.form.endswith(("'in","'ın","'un","'ün")))


def ownership(t,q,left,right):
    """Aynı ad kökünde iyelik kişisi, başın sayısı ve dış hâli ayır."""
    if root(t)!=root(q):
        return 0,""
    l,m,n,o = (*left,Word(),Word(),Word(),Word())[:4]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    if t.tags[:2]==(PL,P3) and q.tags==(PPL,)+t.tags[2:]:
        if (l.has("REL_KI_ADJ") and named_gen(m) and n.pos=="CONJ" and n.form in {"ve","ile"}
                and o.pos=="PROPN" and q.has(ACC) and r.has("INF_MAK")):
            return 2,"iki özel adın ortak tamlananı ve belirtmeli nesne"
        if (l.part and m.has("VN_MA") and n.has(PL) and n.has(GEN) and r.pos=="CONJ"
                and r.form=="ve" and s.nominal and s.has(P3,PPL) and u.finite and u.has(PASS)):
            return 1,"çoğul tamlayan, sıfat-fiil ve edilgen yüklemden önce bağlı iki ad"
    if (t.tags==(PL,ACC) and q.tags==(PPL,) and l.form=="ve" and l.pos=="CONJ"
            and m.nominal and m.has(PL) and t.raw.istitle() and m.raw.istitle()
            and r.raw in QUOTES and any(w.raw in QUOTES for w in left[2:5]) and s.has(LOC)):
        return 1,"alıntı başlığında çoğul ilk ad ve ona bağlı ikinci ad"
    if (t.tags==(PL,GEN) and q.tags==(PL,P2) and l.pos=="PART" and m.finite
            and l.form in {"mi","mı","mu","mü"} and
            (r.raw=="?" or (s.raw=="?" and (r.end=="ADV" or r.form.startswith(("böyl","şöyl","öyl")))))):
        return 1,"soru yükleminden sonra tamlananı bulunmayan ikinci kişi"
    if t.tags in ((P3,),(PL,P3)) and q.tags==t.tags[:-1]+(ACC,):
        if (l.pos=="PRON" and l.has(GEN) and root(l) in {"biz","siz"}
                and r.has("VN_MA") and r.has(DAT) and not r.starts("POSS_")):
            return 1,"kişi uyumsuzluğu ve yönelme ekli eylem adından önce nesne"
        if (l.has(DIK) and l.has("POSS_2_PLUR") and l.has(LOC)
                and (r.has("CONV_IP") or (not r.key and r.form.endswith(("ıp","ip","up","üp"))))
                and any(w.has(ACC) for w in right[1:4])
                and any(w.has("TAM_IMP") and w.has("AGR_2_PLUR") for w in right[2:])):
            return 1,"ikinci kişili zaman öbeği, zarf-fiil ve yönergede ikinci nesne"
        if (l.has("PART_AN") and r.raw in {"-","–"} and not any(w.has(GEN) for w in left)
                and any(noun(w) and not w.tags and root(w)==root(t) for w in right[1:5])
                and any(w.raw==r.raw for w in right[2:])):
            return 1,"sıfat-fiil sonrası ara sözde yinelenen yalın ad ve nesne olasılığı"
    return 0,""


def clause(t,q,left,right):
    """Olay bildiren yan cümle ile adlaşmış çoğul sıfat-fiili karşılaştır."""
    l,m = (*left,Word(),Word())[:2]
    r,s = (*right,Word(),Word())[:2]
    if (t.end==q.end=="NOUN" and root(t)==root(q) and t.tags==(DIK,PL,PPL,ACC)
            and q.tags==(DIK,PPL,ACC) and l.has(DAT) and not l.starts("POSS_")
            and r.pos=="CONJ" and r.form in {"ama","ancak","fakat","oysa"}
            and (s.form in {"saat","gün","yıl"} or s.pos=="NUM")):
        return 2,"yönelme tümleci, karşıtlık ve yeni zaman öbeğiyle tek olay"
    if (t.end=="ADJ" and q.end=="NOUN" and root(t)==root(q) and t.tags==(DIK,PPL)
            and q.tags==(DIK,PL,PPL) and l.nominal and not l.tags and m.form=="da"
            and len(left)>2 and left[2].form=="ya" and r.has(P3) and s.has("PART_AN")
            and any(w.key==t.key for w in left[3:])):
        return 1,"ya da ile sıralanan aynı biçim ve ardından ayrı sıfat-fiil öbeği"
    return 0,""


def nominal_rival(t,q,left,right):
    l,m = (*left,Word(),Word())[:2]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    if root(t)==root(q) and t.end==q.end=="NOUN":
        if t.pos=="ADJ" and noun(q) and t.tags==(ZERO,P3) and q.tags==(P3,):
            if (l.nominal and not l.tags and m.has(LOC) and r.finite and root(r)=="bulun"
                    and any(w.pos=="NUM" or w.raw.isdigit() for w in left[2:5])):
                return 2,"sayılı miktar öbeği, yalın tamlayan ve varlık yüklemi"
            if (r.has(GEN) and s.has(P3) and s.has(DAT) and u.has("CONV_IP")
                    and l.form.endswith(("kaşığı","bardak","fincan","avuç","kova"))):
                return 1,"ölçü birimi ardından miktar adı ve yönelmeli tamlama"
        if noun(t) and q.pos=="ADJ" and q.tags==(ZERO,)+t.tags:
            if (t.tags in (("POSS_1_PLUR",LOC),("POSS_1_SING",LOC)) and
                    ((l.end=="ADV" and r.finite and root(r)=="ol") or
                     (r.end=="ADJ" and s.pos=="DET" and u.nominal and not u.tags))):
                return 1,"iyelik ve bulunma ekli konum bildiren adlaşmış nitelik"
            if t.tags==(GEN,) and l.raw in {";",":"} and r.has(P3) and s.raw==",":
                return 1,"liste başında adlaşmış tamlayan ve iyelikli baş"
    if (t.pos==t.end=="ADJ" and not t.tags and noun(q) and q.tags==(P3,) and
            root(t)==root(q)+t.form[-1:] and root(q) in {"benzer","eş","aynı"} and r.nominal):
        if l.pos=="CONJ" and l.form=="ve" and m.form in {"bu","şu","o"} and r.has(PL):
            return 2,"gösterme sözüyle sıralanmış iyelikli benzetme adı ve çoğul baş"
        if noun(l) and not l.tags and not r.tags:
            return 1,"yalın iki ad arasında iyelikli benzetme"
    if (noun(t) and not t.tags and q.pos==q.end=="ADJ" and not q.tags and root(t)==root(q)
            and l.has(ABL) and l.has("VN_MA") and m.has("TAM_COND") and r.has("VOICE_CAUS")
            and r.finite and s.raw in END):
        return 1,"koşul ve zarf-fiilden sonra ettirgen yüklemin sonuç niteliği"
    if (noun(t) and not t.tags and q.pos=="VERB" and q.end=="NOUN" and q.tags==("VOICE_CAUS","VN_MA")
            and l.nominal and not l.tags and m.pos=="DET" and r.pos=="NOUN" and r.has(P3)
            and root(r) in {"oyun","ders","kurs","eğitim","etkinlik"}):
        return 2,"yalın nesne ve etkinlik adı arasında eylem adı"
    return 0,""


def modifier(t,q,left,right):
    if root(t)!=root(q) or t.tags or q.tags or t.end!=t.pos or q.end!=q.pos:
        return 0,""
    l,m,n,o = (*left,Word(),Word(),Word(),Word())[:4]
    r,s = (*right,Word(),Word())[:2]
    if (t.pos=="ADV" and q.pos=="ADJ" and l.form==o.form=="daha"
            and m.pos=="CONJ" and m.form in {"veya","ya","ve"} and n.end in {"ADJ","ADV"}
            and r.form in {"da","de"} and root(s)=="ol" and s.finite):
        return 2,"iki paralel derece öbeği ve olasılık yüklemi"
    if (t.pos=="ADJ" and q.pos=="DET" and t.form in {"bütün","tüm"}
            and (r.pos=="PROPN" or (not r.key and r.raw.istitle() and r.form.endswith(("a","e"))))
            and s.has(ACC) and s.starts("POSS_")):
        return 1,"özel ad önünde bütünlük bildiren belirleyici"
    if t.pos=="ADJ" and q.pos=="ADV" and l.nominal and l.has(PL) and not l.starts("POSS_","CASE_"):
        if (r.pos=="VERB" and r.has(DIK) and r.has(ABL) and r.has(P3,PPL)):
            return 2,"çoğul özne ve nedensel yan cümle arasında fiil nitelemesi"
        if (not r.key and r.form.endswith(("diginden","diğinden","dığından","duğundan","düğünden"))
                and s.has("CASE_INS") and any(w.finite for w in right[2:])):
            return 1,"eksik yazımlı yan cümle önünde zarf olasılığı"
    return 0,""


def support(t,q,left,right):
    if not t.key or not q.key or t.key==q.key:
        return 0,""
    if noun(t) and noun(q):
        return ownership(t,q,left,right)
    if t.pos==q.pos=="VERB":
        return clause(t,q,left,right)
    if "NOUN" in {t.pos,q.pos}:
        return nominal_rival(t,q,left,right)
    return modifier(t,q,left,right)


def resolve(t,scores,arm,lock):
    col = "local" if arm=="dar" else "wide"
    v = dict(arms=[],key=t.key,alt="",ids=[],strength=0,reason="ayırıcı kanıt yok",mode="erteleme")
    if lock:
        return dict(v,mode="koruma",reason=lock)
    active = [x for x in scores if x[col]]
    if not active:
        return v
    if len(active)!=1:
        return dict(v,mode="rakip",reason="birden çok destekli aday")
    x = active[0]
    v.update(alt=x["key"],strength=x[col],reason=x[col+"_reason"])
    if arm=="dar" and x[col]<2:
        return dict(v,mode="zayıf")
    if len(x["paths"])!=1 or not x["paths"][0]:
        return dict(v,mode="çoklu yol")
    if any(x["paths"][0] in y["paths"] for y in scores if y["key"]!=x["key"]):
        return dict(v,mode="ortak dizi")
    return dict(v,arms=[arm],ids=x["paths"][0],mode="öneri")


def decide(t,d,previous,left,right,soft_left,soft_right):
    lock = d["lock"]
    if previous or d["key"]!=t.key or d["decisions"]["ipucu"]["arms"]:
        lock = "önceki müdahale sabit"
    scores = []
    for item in d["scores"]:
        q = Word(t.raw,item["key"])
        local = wide = 0
        why = detail = ""
        if not lock and t.key!=q.key:
            local,why = support(t,q,left,right)
            wide,detail = local,why
            if soft_left!=left or soft_right!=right:
                hinted,reason = support(t,q,soft_left,soft_right)
                if hinted>local:
                    wide,detail = hinted,"komşu adayı · "+reason
        scores.append(dict(key=q.key,paths=item["paths"],local=local,local_reason=why,
                           wide=wide,wide_reason=detail))
    return dict(key=t.key,lock=lock,scores=scores,decisions={arm:resolve(t,scores,arm,lock) for arm in ARMS})
