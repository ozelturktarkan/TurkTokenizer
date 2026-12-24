"""Bağlamı bütün anahtarlar için değerlendir. Girdi yalnız sözcükler ve P21 adayları."""
from experiments.p597_coklu_fiziksel_yol.kural import Word, parse
from .hazirla import ARMS

P2, P3, PP = "POSS_2_SING", "POSS_3_SING", "POSS_3_PLUR"
PL, ACC, GEN, DAT = "NUMBER_PL", "CASE_ACC", "CASE_GEN", "CASE_DAT"
NOMINAL = {"NOUN","PROPN"}
PRONOUN = {"ben":"POSS_1_SING","sen":P2,"o":P3,"biz":"POSS_1_PLUR","siz":"POSS_2_PLUR"}
STOP = {".",",",":",";","?","!","…","(",")","—"}
EMPTY = Word()


def root(w):
    return parse(w.key)[0] if w.key else ""


def poss(tags):
    marked = [s for s in tags if s.startswith("POSS_")]
    return marked[0] if len(marked)==1 else ""


def finite(w):
    return w.end=="VERB" and any(s.startswith("AGR_") for s in w.tags)


def owner(left,wide):
    """Bir ilgi ekini en çok iki niteleyicinin gerisinde ara. Çoğul tamlayan sayıyı dayatmaz."""
    for w in left[:3 if wide else 1]:
        if not w.key or w.raw in STOP:
            break
        if GEN in w.tags:
            if w.end=="PRON" and not w.tags[:-1]:
                return PRONOUN.get(root(w),""),"zamir"
            if w.end in NOMINAL and not poss(w.tags):
                return ("üçüncü" if PL in w.tags else P3),"ad"
            break
        if w.end not in {"ADJ","DET","NUM"} or any(x.startswith("PART_") for x in w.tags):
            break
    return "",""


def score(t,k,left,right,wide):
    """En güçlü işareti kullan. Eşitlikte aday sayısı ve sözlük sırası üstünlük sağlamaz."""
    stem,pos,tags,end = parse(k)
    l,ll = (list(left[:2])+[EMPTY,EMPTY])[:2]
    r,s = (list(right[:2])+[EMPTY,EMPTY])[:2]
    who,kind = owner(left,wide)
    p = poss(tags)
    part = any(x.startswith("PART_") for x in tags)
    verb = end=="VERB" and any(x.startswith("AGR_") for x in tags)
    out = []
    def add(level,label):
        out.append((level,label))

    if p and who and end in NOMINAL:
        if p==who:
            add(3 if kind=="zamir" else 2,"ilgi eki ve iyelik kişisi uyuşuyor")
        elif who=="üçüncü" and p in {P3,PP}:
            add(2,"çoğul ad tamlayan üçüncü kişiyi destekliyor, sahip sayısı açık")
    if p==P3 and end=="NOUN" and l.end in NOMINAL and not l.tags and not part:
        add(2,"eksiz ad ile iyelikli baş yan yana")
    if end=="NOUN" and not tags:
        if l.end=="DET":
            add(2,"belirleyicinin ardından yalın ad")
        if r.end=="NOUN" and poss(r.tags) in {P3,PP}:
            add(2,"sağdaki iyelikli adla belirtisiz tamlama")
    if end=="ADJ" and r.end in NOMINAL:
        add(2 if part or l.end=="DET" else 1,"sağdaki ad için niteleyici")
    if end=="DET" and r.end in NOMINAL and not any(x.startswith("PART_") for x in r.tags):
        add(2,"belirleyiciye bağlı ad başı")
    if end=="PRON" and not tags and (r.raw in STOP or finite(r)):
        add(2,"bitişik ad başı yok, zamir bağımsız öge olabilir")
    if end=="PROPN" and t.raw.istitle():
        if (l.end=="PROPN" or r.end=="PROPN") and GEN not in l.tags:
            add(2,"komşu özel ad")
        if tags==(GEN,) and any(x.startswith("PART_") for x in r.tags):
            add(2,"ilgi ekli özel adı izleyen sıfat-fiil")
    if end=="ADV" and (r.end in {"ADJ","ADV"} or r.raw.lower() in {"mi","mı","mu","mü"}):
        add(2,"derece ya da soru odağında zarf")
    if verb and "TAM_AOR" in tags and r.raw.lower().startswith(("misi","mısı","musu","müsü")):
        add(2,"kişi ekli soru parçacığından önce geniş zaman")
    if end=="ADP" and DAT in l.tags:
        add(1,"solda yönelme tümleci olabilir")
    if not wide:
        return best(out)

    if end=="ADJ" and not tags and (r.end=="PRON" or (r.end=="NOUN" and r.raw.islower())):
        add(2,"niceleme veya niteleme var, büyük harf tek başına özel ad kanıtı sağlamıyor")
    if end=="PROPN" and t.raw.istitle() and r.raw.lower()=="ise" and poss(s.tags)==P3:
        add(2,"karşıtlık ve iyelikli ad önünde kişi adı olasılığı")
    if end=="ADV" and any(w.raw and w.raw.lower()==t.raw.lower() for w in (l,r)):
        add(2,"zarf ikilemesi olası")
    if end=="ADV" and r.end=="ADJ" and s.end=="DET":
        add(2,"sıfat öbeğinde derece")
    if end=="ADP" and ((root(l)=="ne" and stem=="kadar") or
                       (stem=="ile" and l.end in NOMINAL and any(x.startswith("PART_") for x in r.tags))):
        add(2,"miktar veya araç bildiren ilgeç öbeği")
    if end=="NOUN" and tags==(DAT,) and root(r)=="al" and stem=="kalem":
        add(2,"kaleme almak birleşik eylemi")
    if verb and stem=="bulun" and "CASE_LOC" in l.tags and "VOICE_PASS" not in tags:
        add(2,"bulunma hâlli tümleç ve sözlüksel fiil")
    if verb and stem=="dile" and ACC in l.tags and "TAM_PROG1" in tags:
        add(2,"belirtili nesneyle dilek bildirme olası")
    if verb and "TAM_IMP" in tags and "AGR_2_PLUR" in tags and (
            "CASE_LOC" in l.tags or (r.end=="PRON" and finite(s))):
        add(2,"açıklama veya talimat bağlamında ikinci çoğul emir")
    if verb and "TAM_FUT" in tags:
        if r.end=="CONJ" and any("TAM_FUT" in w.tags and finite(w) for w in right[1:5]):
            add(2,"bağlaç sonrasında paralel gelecek zaman")
        if any(root(w)=="nasıl" for w in left[:3]) and r.end not in NOMINAL:
            add(2,"soru zarfı ve açık ad başı olmadan çekimli gelecek olasılığı")
    if verb and "AGR_3_PLUR" in tags and any("COP_COND" in w.tags for w in left[:2]):
        add(2,"koşulu izleyen çoğul yüklem")
    if end=="NOUN" and tags==(PL,ACC) and l.end=="ADJ" and "PART_DIK" in r.tags:
        add(2,"sıfat ve yan cümle fiili arasında belirtmeli nesne olasılığı")
    if end=="NOUN" and tags[:2]==(PL,P3) and root(r)=="ara" and "CASE_LOC" in r.tags:
        add(2,"aralık veya liste adında ayrı çoğul eki")
    if end=="NOUN" and tags==(PL,P3,DAT) and "CONV_ARAK" in r.tags and root(r).startswith(stem):
        add(1,"aynı kök ailesiyle yönelme, sahip sayısı belirsiz")
    if (end=="NOUN" and "PART_DIK" in tags and p in {P3,PP} and ACC in tags
            and r.raw=="," and l.end in NOMINAL):
        add(1,"adlaşmış yan cümlede özne sayısı yerel bağlamdan kesinleşmiyor")
    return best(out)


def best(signals):
    level = max((n for n,_ in signals),default=0)
    return [level,", ".join(dict.fromkeys(t for n,t in signals if n==level))]


def pair(a,b):
    """Yalnız kişi yerini maskele. Adın sayısı, dış hâli, kökü ve türetimi korunur."""
    import json
    def form(k):
        stem,pos,chain,end = json.loads(k)
        return stem,pos,[("*" if t.startswith("POSS_") else t,q) for t,q in chain],end
    return form(a)==form(b) and poss(parse(a)[2]) and poss(parse(b)[2])


def decide(t,paths,left,right,lock):
    evidence = {k:[score(t,k,left,right,w) for w in (False,True)] for k in paths}
    votes = {}
    for i,arm in enumerate(ARMS):
        level = max(proof[i][0] for proof in evidence.values())
        winners = sorted(k for k in paths if level and evidence[k][i][0]==level)
        alt = winners[0] if len(winners)==1 else ""
        who,kind = owner(left,bool(i))
        current = poss(t.tags)
        status = "kanıt yok"
        ids = []
        if lock:
            status = "önceki müdahale sabit"
        elif len(winners)>1:
            status = "eşit destek"
        elif alt==t.key:
            status = "mevcut seçim destekli"
        elif alt:
            status = "inceleme önerisi"
            # Tek başına daha yüksek kanıt düzeyi bir müdahale izni oluşturmaz.
            explicit = kind=="zamir" and level==3 and current and current!=who
            nominal = (arm=="genis" and kind=="ad" and who==P3 and level>=2 and
                       current==P2 and left[0].end=="PROPN" and left[0].tags==(GEN,))
            if (explicit or nominal) and pair(t.key,alt) and poss(parse(alt)[2])==who:
                seq = paths[alt]
                if (len(seq)==1 and seq[0] and all(seq[0] not in vv for k,vv in paths.items() if k!=alt)):
                    ids = seq[0]
                    status = "kişi düzeltmesi"
                else:
                    status = "ortak veya belirsiz yol"
        votes[arm] = dict(level=level,winners=winners,alt=alt,mode=status,ids=ids,owner=who)
    return evidence,votes
