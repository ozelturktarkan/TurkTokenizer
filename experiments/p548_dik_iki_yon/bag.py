"""İki yönlü aday karşılaştırması. Kaynak etiketi, adres, puan ve grup görmez."""
from collections import defaultdict
from experiments.p546_ortak_baglam.baglam import path,Word,POST,DET,window

# Saat, koşul ve kalıplaşmış öbekler tek başına tür seçtirmez.
TIME={"takdirde","sürece","süre","sürede","zaman","zamanlarda","vakit","vakti","gün","günü",
      "günden","anda","an","andan","tarihte","tarih","sırada","halde","hâlde","durumda"}
REL={"konusunda","hakkında","gerekçesiyle","iddiası","iddiasının","iddiasıyla","kadarıyla","şekilde",
     "için","kadar","gibi","diye","yönünde","anlamında","ölçüde","üzere","dolayı","halinde","hâlinde"}
FRAME={"ortaya":{"çık","koy"},"ileri":{"sür"},"iddia":{"et","edil"},"ifade":{"et","edil"},
       "anlamına":{"gel"},"öne":{"sür","çık"},"belli":{"ol"},"açık":{"ol"},"kabul":{"et","edil"},
       "tespit":{"et","edil"},"dikkat":{"çek"},"söz":{"et","edil"}}
TYPES=("NOUN","ADJ")


def identity(key):
    p=path(key)
    # Sadece -DIK sınırındaki tür ve sonuç türü değişebilir.
    if p.pos=="VERB" and p.end in TYPES and len(p.chain)>=2 and p.chain[-2]==("PART_DIK",p.end) and (
            p.chain[-1][0].startswith("POSS_") and p.chain[-1][1]=="-"):
        return p.root,p.pos,p.chain[:-2],p.chain[-1]
    return None


def pairs(keys):
    groups=defaultdict(dict)
    for key in keys:
        sig=identity(key)
        if sig is not None:
            groups[sig][path(key).end]=key
    return sorted((p["NOUN"],p["ADJ"])for p in groups.values()if len(p)==2)


def pair_for(first,pool):
    return next((pair for pair in pool if first in pair),None)


def side(k,pair):
    if pair and k in pair:
        return TYPES[pair.index(k)]
    return "other"


def match_frame(nominal,predicate):
    return predicate.complete and any(p.root in FRAME.get(nominal.form,()) and p.end=="VERB"
        and any(t.startswith("TAM_")for t in p.tags) and any(t.startswith("AGR_")for t in p.tags)
        for p in predicate.paths)


def signal(right):
    seq=window(right)
    def obs(group,why,kind="",j=0):
        return dict(group=group,why=why,support=kind,head=seq[j].raw if j<len(seq) else "",
                    distance=j+1 if j<len(seq) else 0)
    if not seq:
        return obs("boundary","Sağ sınır veya eksik arama")
    for j,w in enumerate(seq[:4]):
        form=w.form
        if form in TIME:
            return obs("time","Zaman, koşul veya karşıtlık",j=j)
        if form in REL or form in POST:
            return obs("relation","İlgeç veya ilişki öbeği",j=j)
        if form in FRAME:
            if j==0 and len(seq)>1 and match_frame(w,seq[1]):
                return obs("predicate","Birleşik yüklem ve çekim aynı bağlamda","NOUN",j)
            return obs("uncertain","Yüklem bağlantısı doğrulanmadı",j=j)
        if form in DET or form in ("en","daha","tek","çok","bütün","tüm"):
            continue
        if form in ("var","yok") or w.finite():
            return obs("uncertain","Yüklem veya çekimli fiil rakibi",j=j)
        noms=[p for p in w.paths if p.pos in ("NOUN","PROPN") and p.end in ("NOUN","PROPN")]
        if noms:
            if any(any(t in ("CASE_DAT","CASE_ACC","CASE_GEN","CASE_INS","NUMBER_PL")
                       for t in p.tags) for p in noms):
                return obs("modifier","Açık hâl veya çoğul taşıyan ad adayı","ADJ",j)
            return obs("weak_head","Tek başına ad adayı yetersiz",j=j)
        if not any(p.end=="ADJ"for p in w.paths):
            return obs("uncertain","Ad öbeği doğrulanmadı",j=j)
    return obs("uncertain","Baş doğrulanmadı",j=len(seq))


def consider(first,pool,evidence):
    pair=pair_for(first,pool)
    support=evidence["support"]
    return pair[TYPES.index(support)] if pair and support in TYPES else first


def physical(key,proposed,original,enc):
    if key==proposed:
        return key,original,False
    if len(enc.get(proposed,()))!=1:
        return key,original,True
    return proposed,enc[proposed][0],False
