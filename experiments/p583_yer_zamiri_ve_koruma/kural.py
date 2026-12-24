"""Yalnız P582 geniş koluna özgü alternatifler için ek bağlam kanıtı."""
from experiments.p582_esit_adaylar.kural import Word, P3, P2, DAT, GEN, ABL, ACC

ARMS = ("ertele","baglam")
LOC = "CASE_LOC"
END = {".","!","?","…"}
PLACES = {"bura","şura","ora"}


def place(t,q):
    return (t.pos==t.end=="NOUN" and q.pos==q.end=="PRON" and t.p.root==q.p.root
            and q.p.root in PLACES and q.tags==t.tags and q.has(DAT,LOC,ABL))


def location(t,left,right):
    l,m = (*left,Word(),Word())[:2]
    r,s = (*right,Word(),Word())[:2]
    if l.has(GEN) or (l.p and l.p.root in PLACES and l.has(ABL)):
        return False,"tamlayan veya çıkış ve varış ikilisi"
    if t.has(DAT):
        if (r.finite and r.starts("AGR_3_") and r.p.root in {"git","var","ulaş","yönel","dön"}
                and not r.has("VOICE_CAUS","VOICE_PASS") and (not s.raw or s.raw in END)
                and l.nominal and m.pos=="DET" and not l.has(ACC,ABL,DAT)):
            return True,"belirleyicili ad öbeği ardından yönelme ve son hareket fiili"
        return False,"yönelme için bağımsız yön ve öbek kanıtı eksik"
    if t.has(LOC):
        # -ıp/-ip zincirinin ardından tamlayan ve aynı öbekte ayrı bir bitimli fiil.
        tail = []
        for w in right[2:]:
            if w.raw in END or w.raw in {",","/",";",":"} or w.pos=="CONJ":
                break
            tail.append(w)
        if (r.has("CONV_IP") and s.nominal and s.has(GEN) and tail and tail[-1].finite
                and not any(w.finite for w in tail[:-1])):
            return True,"bulunma hâli, sıralama zarf-fiili, tamlayan ve ayrı yüklem"
        return False,"bulunma hâlinde yalnız fiil komşuluğu yeterli değil"
    return False,"ayrılma hâlinde bağımsız yer kanıtı eksik"


def secondary(t,q,left,right):
    l,m = (*left,Word(),Word())[:2]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    if q.pos==q.end=="NOUN":
        if t.pos=="ADV" and q.tags==(P3,ABL) and l.has(GEN) and r.part and s.nominal:
            if r.has("VOICE_PASS") or u.starts("POSS_"):
                return True,"tamlayan ve sıfat-fiilli ad öbeği arasında iyelik ve ayrılma"
        if t.end=="ADJ" and r.finite and r.p.root=="ol":
            return False,"yardımcı fiilden önce sıfat korunur"
        if t.pos=="NOUN" and t.p.root==q.p.root:
            if (t.tags==(P3,DAT) and q.tags==(P2,DAT) and l.part and l.has(P2)
                    and m.raw=="," and r.raw==","):
                return True,"iki sınır arasında ikinci kişi sıfat-fiili ve yönelme"
            if (t.p.chain[:-1]==q.p.chain[:-1] and t.has(P3) and q.has(ACC)
                    and q.has("NUMBER_PL") and not q.starts("POSS_") and l.end=="ADJ"
                    and r.has("CONV_KEN") and s.part and u.has(GEN)):
                return True,"çoğul nesne, zarf-fiil ve sonraki tamlayan"
            if t.tags==(ACC,) and q.tags==(P3,) and l.nominal:
                if r.pos=="ADP":
                    return False,"ilgeç etiketi tek başına iyeliği doğrulamıyor"
                if m.raw=="," and r.pos=="CONJ" and s.has("NUMBER_PL") and s.has(LOC):
                    return True,"sıralama ve çekimli çoğul öğe öncesinde tamlama"
                if l.has("A_NESS") and r.raw in {"'","”",'"',"''","»"}:
                    after = right[2:] if r.raw==s.raw=="'" else right[1:]
                    if after and after[0].starts("CONV_"):
                        return True,"tırnakla kapanan türemiş tamlama ve zarf-fiil"
    if (q.pos=="ADP" and not q.tags and t.has(DAT) and l.pos=="PRON" and l.has(ABL)
            and r.end=="ADJ" and s.pos=="DET" and u.nominal):
        return True,"ayrılma hâlli zamir ile nitelemeli ad öbeği arasında ilgeç"
    if (q.finite and q.has("TAM_IMP") and q.starts("AGR_2_") and t.nominal
            and l.has("CASE_INS") and l.starts("POSS_2_")
            and any(w.has("TAM_IMP") and w.starts("AGR_2_") for w in right[:5])):
        return True,"ikinci kişi iyelikli araç tümleci ve sıralı emir"
    if (q.pos=="ADV" and t.pos=="ADJ" and l.form=="en" and m.starts("VN_")
            and r.end=="ADV" and s.nominal and u.starts("VN_")):
        return True,"iki eylem adı arasında üstünlük ve soru zarfı"
    if (q.finite and q.has("TAM_EVID") and t.has("PART_MIS") and l.end=="ADJ"
            and r.finite and q.p.root==r.p.root and r.has("ABILITY") and r.starts("AGR_2_")):
        return True,"sıfat ardından aynı kökte yeterlik bildiren çekimli fiil"
    if (q.end=="ADJ" and q.has("PART_FUT") and t.has("TAM_FUT") and l.has(DAT)
            and s.finite and s.p.root=="ol" and s.has("TAM_IMP") and s.has("POLARITY_NEG")):
        # Eksik çözümlenmiş başta yalnız yüzey desteği. Sözcüğün yolu değiştirilmez.
        if r.nominal and r.has(LOC):
            return True,"gelecek sıfat-fiili ve bulunma hâlli ad başı"
        if not r.key and r.form.endswith(("lıkta","likte","lukta","lükte","lıkda","likde","lukda","lükde")):
            return True,"yönelme ve olumsuz emir arasında türemiş başın yüzey ipucu"
    if q.pos=="DET" and t.pos=="ADJ":
        return False,"ad ve yüklem tek başına belirleyiciyi ayırmıyor"
    return False,"ek bağlam yetersiz"


def decide(t,q,left,right):
    if place(t,q):
        keep,reason = location(t,left,right)
        return dict(family="yer",reason=reason,arms=["baglam"] if keep else [])
    keep,reason = secondary(t,q,left,right)
    return dict(family="diğer",reason=reason,arms=list(ARMS) if keep else [])
