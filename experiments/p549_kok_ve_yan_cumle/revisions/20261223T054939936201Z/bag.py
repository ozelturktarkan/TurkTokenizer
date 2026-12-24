"""Kaynak, adres, grup veya önceki başarımı görmeyen ortak -DIK çözümlemesi."""
from experiments.p546_ortak_baglam.baglam import Word,lower,path,window,DET,OWN,POST,CASES
from experiments.p548_dik_iki_yon.bag import (pairs,pair_for,side,physical,TIME,REL,FRAME,match_frame)

CONTENT={"mesaj","haber","iddia","duygu","görüş","kanı","inanç","düşünce","olasılık",
         "ihtimal","beklenti","bilgi","soru","sinyal","tespit","kanaat","izlenim","söylenti","fikir"}
SAY={"bildir","söyle","açıkla","duyur","belirt","belirle","düşün","anla","öğren","gör","bil","aktar","san"}
REPORT={"beyan","açıklama","iddia","haber","ifade","bilgi","görüş","söylenti"}
DETERMINERS=DET|{"tüm","bütün","birçok","başka","hiçbir","bazı","aynı","onca","şu"}
P3={"POSS_3_SING","POSS_3_PLUR"}


def nominal(w):
    # Bir adayın kökü ile başka bir adayın eki birleştirilemez.
    if not w.complete:
        return []
    return [p for p in w.paths if p.pos in ("NOUN","PROPN") and p.end in ("NOUN","PROPN")
            and all(t in CASES or t=="NUMBER_PL" or t.startswith("POSS_") for t in p.tags)]


def finite(p):
    return p.end=="VERB" and any(t.startswith("TAM_")for t in p.tags) and any(
        t.startswith("AGR_")for t in p.tags)


def passive_report(w):
    return w.complete and any(p.pos=="VERB" and lower(p.root) in SAY and "VOICE_PASS"in p.tags
                              and finite(p) for p in w.paths)


def genitives(keys):
    return sorted(k for k in keys if path(k).pos==path(k).end=="NOUN" and path(k).tags==("CASE_GEN",))


def root_test(left,right,keys):
    # Özel bir yüzeye bağlanmadan yalın ad kökü + ilgi olasılığını denetle.
    candidates=genitives(keys)
    clue=dict(options=candidates,choice="",basis="",link="",determiner=False,echo=False)
    if len(candidates)!=1:
        return clue
    alt=candidates[0]
    stem=lower(path(alt).root)
    l,r=window(left),window(right)
    det=bool(l and (l[0].form in DETERMINERS or (len(l)>1 and l[1].form in DETERMINERS and
                 any(p.end=="ADJ" for p in l[0].paths))))
    echo=any(any(lower(p.root)==stem and p.tags!=("CASE_GEN",)for p in nominal(w))for w in r[:8])
    clue.update(determiner=det,echo=echo)
    if not r or (l and l[0].form in OWN):
        return clue
    # Yakın iyelikli baş veya açık soldaki belirleyiciyle bir yan cümle öznesi.
    j=1 if r[0].form in DETERMINERS else 0
    if j<len(r) and any(P3.intersection(p.tags)for p in nominal(r[j])):
        clue.update(choice=alt,link=r[j].raw,basis="İlgi eki ve aynı ad yolunda üçüncü kişi iyeliği")
    elif det:
        for w in r[:8]:
            if any(p.pos=="VERB" and len(p.chain)>=2 and p.chain[-2][0]=="PART_DIK"
                   and p.tags[-1]in P3 for p in w.paths):
                clue.update(choice=alt,link=w.raw,basis="Solda belirleyici, sağda iyelikli yan cümle")
                break
            if w.finite():
                break
    return clue


def evidence(left,right):
    def ev(role,why,support="",strong=False,head="",j=0):
        return dict(role=role,why=why,support=support,strong=strong,head=head,distance=j)
    if not right or not right[0].complete:
        return ev("sınır","Sağ komşu yok veya arama eksik")
    first=right[0]
    if first.raw in ('"','“','«','‘'):
        last=next((k for k,x in enumerate(right[1:8],1) if x.raw in ('"','”','»','’')),0)
        if last>1 and all(w.complete and any(c.isalpha()for c in w.raw)for w in right[1:last]) and any(
                nominal(w) or w.raw[:1].isupper() for w in right[1:last]):
            return ev("alıntı","Sınırlı başlık öbeği niteleme adayı","ADJ",False,
                      " ".join(w.raw for w in right[1:last]),1)
        return ev("sınır","Alıntı kapanışı veya ad başı eksik")
    forms=[w.form for w in right[:2]]
    offset=2 if forms==["ya","da"] else 1 if first.form in {"ve","veya","yahut"} else 0
    if offset:
        if not all(w.complete for w in right[:offset]):
            return ev("sınır","Eksik bağlaç")
        seq=window(right[offset:])
        for j,w in enumerate(seq[:9]):
            if any(p.pos=="VERB" and len(p.tags)>1 and p.tags[-2]=="PART_DIK" and
                   p.tags[-1].startswith("POSS_") for p in w.paths):
                tail=seq[j+1:]
                if tail and (passive_report(tail[0]) or reporting(tail)):
                    return ev("eşgüdümlü içerik","İkinci yan cümle ortak bildirime bağlanıyor",
                              "NOUN",False,w.raw,offset+j+1)
                if any(nominal(t)for t in tail[:3]):
                    return ev("ortak baş","İki fiilimsi aynı ad öbeğini niteleyebilir",
                              "ADJ",False,w.raw,offset+j+1)
                break
            if w.finite():
                break
        return ev("sınır","Bağlaçtan sonra paylaşılan görev doğrulanmadı")
    seq=window(right)
    if not seq:
        return ev("sınır","Noktalama, bağlaç veya eksik arama")
    if first.form in OWN or first.form in {"var","yok"}:
        return ev("adlaşma","Yeni öbek veya varlık yüklemi başlıyor","NOUN",False,first.raw,1)
    if passive_report(first):
        return ev("özne yan cümlesi","Tek yolda edilgen bildirim ve kişi çekimi","NOUN",
                  not nominal(first),first.raw,1)
    if reporting(seq):
        return ev("içerik","İlişki sözcüğü ve bildirim adı birlikte","NOUN",True,seq[1].raw,2)
    if len(seq)>1 and (match_frame(first,seq[1]) or any(lower(p.root)=="dikkat" and P3.intersection(p.tags)
          and "CASE_ACC"in p.tags for p in nominal(first)) and any(lower(p.root)=="çek"and finite(p) for p in seq[1].paths)):
        return ev("birleşik yüklem","Sağdaki ad yüklemle birlikte okunabiliyor","NOUN",False,first.raw,1)
    for j,w in enumerate(seq[:4],1):
        ns=nominal(w)
        if w.form in TIME|REL|POST or any(lower(p.root) in {"süre","durum","tarih","zaman"} for p in ns):
            return ev("zaman veya ilişki","Kalıp ve gerçek ad kullanımı ayrışmadı",head=w.raw,j=j)
        if w.form in DETERMINERS or w.form in ("en","daha","çok"):
            continue
        if w.form in OWN or w.form in FRAME or w.form in {"var","yok"}:
            return ev("sınır","Yeni öbek veya yüklem olasılığı",head=w.raw,j=j)
        if any(lower(p.root) in CONTENT and P3.intersection(p.tags)for p in ns):
            return ev("içerik","İyelikli soyut adın bildirdiği önerme","NOUN",False,w.raw,j)
        if w.finite():
            # Yalnız türemiş eylem rakibi varsa yalın çoğul yolunu da değerlendir.
            plural={lower(p.root)for p in ns if p.tags==("NUMBER_PL",)}
            verbs=[p for p in w.paths if finite(p)]
            if j==1 and len(plural)==1 and verbs and all(p.pos=="NOUN" and lower(p.root)in plural
                    and "MAKE"in p.tags for p in verbs):
                return ev("niteleme","Aynı ad kökünde yalın çoğul ve türemiş fiil rakibi","ADJ",True,w.raw,j)
            return ev("yüklem rakibi","Çekimli fiil dışlanamadı",head=w.raw,j=j)
        if ns:
            # Hâl/çoğul tek başına tür değiştirmez. Yakın yüklem veya soru öbeği de aranır.
            selected=[p for p in ns if "CASE_DAT"in p.tags or "CASE_ACC"in p.tags]
            following=seq[j:j+4]
            question=bool(following and following[0].form in {"ne","nasıl","niçin","nerede","neden"})
            pred=any(t.finite() for t in following[:3])
            strong=bool(j==1 and selected and (question and pred or
                  w.raw[:1].isupper() and pred and any("CASE_DAT" in p.tags for p in selected)))
            return ev("niteleme","Çekimli ad ve ikinci bağlam işareti" if strong else
                      "Ad öbeği olası, niteleme tek başına zorlanmaz","ADJ",strong,w.raw,j)
        if not any(p.end=="ADJ"for p in w.paths):
            break
    return ev("açık","Baş veya yüklem doğrulanmadı")


def reporting(seq):
    return len(seq)>1 and seq[0].form in {"yolunda","yönünde","hakkında","konusunda"} and any(
           lower(p.root)in REPORT for p in nominal(seq[1]))


def inspect(left,right,keys):
    return dict(root=root_test(left,right,keys),evidence=evidence(left,right),pool=pairs(keys))


def select(first,facts):
    # Geniş okuma yalnız inceleme için. Dar öneride kök değiştirilmez.
    pair=pair_for(first,facts["pool"])
    root=facts["root"]
    e=facts["evidence"]
    if not pair:
        return dict(first=first,broad=first,selected=first,mode="çift dışında")
    if root["choice"]:
        return dict(first=first,broad=root["choice"],selected=first,mode="kök incelemesi")
    if not e["support"]:
        return dict(first=first,broad=first,selected=first,mode="ertele")
    candidate=pair[0 if e["support"]=="NOUN" else 1]
    strong=e["strong"] and not root["options"]
    return dict(first=first,broad=candidate,selected=candidate if strong else first,
                mode="destek" if first==candidate else "öneri" if strong else "yalnız inceleme")
