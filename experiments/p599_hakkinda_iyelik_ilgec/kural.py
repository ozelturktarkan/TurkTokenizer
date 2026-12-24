"""Kişi kanıtını silmeden ilgeç işlevi ile iyelikli adı ayır."""
from experiments.p598_kaynak_ve_baglam.kural import (
    Word, parse, root, poss, P2, P3, GEN, STOP, EMPTY, ARMS
)

LOC = "CASE_LOC"
ROLE = "ilgeç işlevi"
NOUN = "iyelikli ad"
HOLD = "belirsiz"
OUT = "kapsam dışı"
# Bilgi ve aktarım bağlamı için P21 kökleri. Yalnız sağdaki kısa öbekte kullanılır.
TOPIC = {"bilgi","haber","değerlendirme","iddia","dedikodu","yorum","söyle","anlat","konuş",
         "yaz","açıklama","duy","düşün","karar","rapor","görüş","soruşturma","araştırma"}
# Geniş kolda sadece çözümlemesi kabul edilmemiş komşular için yüzey ipucu.
PREFIXES = ("söyledi","söyleyece","konuştu","konuşuyor","anlattı","yazdı","bilgiler","değerlendirme")
PREMOD = {"yasal","temel","anayasal","kazanılmış","meşru"}
NOUN_CUES = {"ısrar","kısıtlama","kısıtla","sınırlama","kesinti"}


def lower(s):
    return s.translate(str.maketrans("Iİ","ıi")).lower()


def reading(k):
    lemma,pos,tags,end = parse(k)
    if (lemma=="hak" and pos==end=="NOUN" and tags in ((P2,LOC),(P3,LOC))):
        return "ad"
    if lemma=="hakkında" and not tags and pos==end and end in {"ADV","ADP"}:
        return "sözlüksel"
    return "diğer"


def classify(t,paths,left,right,wide):
    """İşlev, kişi ve kabul edilen morfolojik yol üç ayrı gözlemdir."""
    if lower(t.raw)!="hakkında":
        return OUT,"",""
    kinds = {reading(k) for k,options in paths.items() if options}
    if not {"ad","sözlüksel"}<=kinds:
        return HOLD,"aday","işlev karşılaştırması için iki okuma yok"
    l = left[0] if left else EMPTY
    if not l.raw or l.raw in STOP or not l.raw[0].isalpha():
        return HOLD,"sınır","solda bitişik bir tamlayıcı yok"
    words = []
    for w in right[:5 if wide else 3]:
        if w.raw in STOP or not w.raw or not w.raw[0].isalpha():
            break
        words.append(w)
        if w.end=="VERB" and any(x.startswith("AGR_") for x in w.tags):
            break
    speaker = l.end=="PRON" and GEN in l.tags
    head = l.end in ("NOUN","PROPN") and not any(x.startswith("CASE_") and x!="CASE_ACC" for x in l.tags)
    modifier = (l.end=="ADJ" and lower(l.raw) in PREMOD)
    ordinary = modifier and any(root(w) in NOUN_CUES for w in words)
    # Bir sıfatı ya da sözlükteki zarf adayını tek başına ilgeç kanıtı sayma.
    complement = speaker or head
    if wide and not l.key and lower(l.raw).endswith(("lar","ler","ları","leri")):
        complement = True
    def cue(i,w):
        if root(w) in TOPIC:
            return "kabul edilmiş kök",w.raw
        if wide and not w.key and lower(w.raw).startswith(PREFIXES):
            return "yüzey ipucu",w.raw
        if wide and i and (lower(words[i-1].raw),lower(w.raw)) in {
                ("yasal","işlem"),("son","durum"),("işlem","başlatıldı")}:
            return "sağ öbek",words[i-1].raw+" "+w.raw
        return None
    positive = next((m for i,w in enumerate(words) if (m:=cue(i,w))),None)
    if ordinary and positive:
        return HOLD,"çatışma","hem hak adı hem konu ilişkisi için işaret var"
    if ordinary:
        return NOUN,"niteleyici",l.raw+" ve hakka ilişkin sınırlama veya ısrar"
    if complement and positive:
        origin,token = positive
        if not l.key:
            origin = "yüzey ipucu"
        return ROLE,origin,l.raw+" ile "+token+" arasında konu ilişkisi"
    return HOLD,"eksik","tamlayıcı ve konu ilişkisi birlikte doğrulanamadı"


def separate(t,paths,left,right,prior):
    """P598 kişi önerisini işlev belirsizken uygulama. Yeniden puanlama ve yeni aday yok."""
    votes = {}
    for arm in ARMS:
        proposal = prior[arm]
        role,basis,why = classify(t,paths,left,right,arm=="genis")
        v = dict(proposal,role=role,basis=basis,why=why,prior_ids=proposal["ids"],
                 prior_mode=proposal["mode"],base_person=poss(t.tags))
        if proposal["ids"] and role in (ROLE,HOLD):
            v.update(ids=[],mode="işlev nedeniyle erteleme" if role==ROLE else "kanıt yetersiz")
        votes[arm] = v
    return votes
