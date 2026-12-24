"""Yalnız kullanıcı başlatıcısında çalışan yapay karşıt örnekler."""
from experiments.p575_iyelik_ve_ek_kararlar.kontrol import tests as earlier
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from .hazirla import require
from .kural import Word,ARMS,WIDE,decide
from .izler import require_both,parallel

def tests():
    done=["P575 · "+v for v in earlier()]
    def check(label,ok):
        require(ok and label not in done,label)
        done.append(label)
    def key(root,pos,*tags,end=None):
        return pack([root,pos,[[v,"-"] for v in tags],end or pos])
    def w(raw,pos,*tags,end=None,root=None,also=()):
        k=key(root or raw,pos,*tags,end=end)
        return Word(raw,k,(k,*also))
    def choice(t,a,left=(),right=(),**kw):
        return decide(t,a,left,right,**kw)[0]
    def pair(raw,p,q):
        a,b=key(raw,p),key(raw,q)
        return Word(raw,a,(a,b)),b
    noun=w("kitap","NOUN")
    finite=w("okudu","VERB","TAM_PAST","AGR_3_SING")
    head=w("evi","NOUN","POSS_3_SING")
    part=w("verdiği","VERB","PART_DIK","POSS_3_SING",end="ADJ")
    alt=key("verdiği","VERB","PART_DIK","POSS_3_SING",end="NOUN")
    t=Word(part.raw,part.key,(part.key,alt))
    check("Aynı kimlikler",not choice(t,alt,right=[noun],same_ids=True))
    check("Aynı kimlikte baş incelemesi","ad başı" in decide(t,alt,[],[noun],same_ids=True)[1])
    check("Eksik rakip",not choice(part,alt))
    check("Özdeş anahtar",not choice(part,part.key))
    a,b=pair("şu","DET","PRON")
    heard=w("kalmış","VERB","TAM_EVID","AGR_3_SING",also=(key("kal","VERB","PART_MIS",end="ADJ"),))
    check("Çift okuma ve iyelik",choice(a,b,right=[heard,head,Word("!")])==WIDE)
    check("Yalın baş",not choice(a,b,right=[heard,noun,Word("!")]))
    check("Açık son yok",not choice(a,b,right=[heard,head]))
    pro,det=pair("o","PRON","DET")
    check("Virgülden önce zamir",not choice(pro,det,right=[Word(","),noun]))
    link,conj=pair("ile","ADP","CONJ")
    loc=w("arasında","NOUN","POSS_3_SING","CASE_LOC",root="ara")
    num=w("üç","NUM")
    end=w("güz","NOUN")
    check("Ölçülü aralık",choice(link,conj,[w("yaz","NOUN")],[end,loc,num])==WIDE)
    check("Ölçü yok",not choice(link,conj,[noun],[end,loc]))
    check("Ortak baş",not choice(link,conj,[end],[end,loc,num]))
    cop=key("veya","CONJ")
    verb=key("iste","VERB","TAM_AOR","AGR_3_SING")
    conj=key("ister","CONJ")
    verbword=Word("ister",verb,(verb,conj))
    abl=w("evden","NOUN","CASE_ABL")
    earlier_conj=w("ister","CONJ")
    check("Paralel ayrılma",choice(verbword,conj,[abl,earlier_conj],[abl,finite])==ARMS)
    check("İkinci ayrılma yok",not choice(verbword,conj,[abl,earlier_conj],[noun,finite]))
    check("Yüklem yok",not choice(verbword,conj,[abl,earlier_conj],[abl]))
    check("Kesme tek başına yetmez",not choice(verbword,conj,[noun,earlier_conj],[Word("Bolu’dan"),finite]))
    adj,adv=pair("erken","ADJ","ADV")
    actor=w("döndüğüm","VERB","PART_DIK","POSS_1_SING",end="ADJ")
    det=w("bir","DET")
    check("Kişili sıfat-fiil",choice(adj,adv,right=[actor,det,noun])==ARMS)
    check("Baş eksik",not choice(adj,adv,right=[actor,det]))
    check("Açık tamlayan",not choice(adj,adv,[w("benim","PRON","CASE_GEN")],[actor,det,noun]))
    modifier=w("gelen","VERB","PART_AN",end="ADJ")
    plural=w("haberler","NOUN","NUMBER_PL")
    check("Niteleyici öbeği",choice(adj,adv,right=[modifier,plural])==WIDE)
    check("Yalın ad",not choice(adj,adv,right=[modifier,noun]))
    check("İkileme",choice(adj,adv,right=[adj,noun,modifier,plural])==WIDE)
    check("İkilemede başsız",not choice(adj,adv,right=[adj,noun,modifier]))
    parts={"a":{"arms":list(ARMS)},"b":{"arms":list(WIDE)}}
    require_both(parts,[("a","b")])
    check("İkileme ortak kol",parts["a"]["arms"]==parts["b"]["arms"]==list(WIDE))
    require_both(parts,[("b","c")])
    check("İkilemede tek tarafı engelle",not parts["b"]["arms"])
    parts={j:{"arms":list(ARMS)} for j in ("a","b")}
    require_both(parts,[("a","b"),("b","c")])
    check("Üçlü tekrarda tek yönü engelle",not parts["a"]["arms"] and not parts["b"]["arms"])
    acc=key("çay","NOUN","CASE_ACC")
    p=w("çayı","NOUN","POSS_3_SING",root="çay",also=(acc,))
    check("Paralel yüklem",choice(p,acc,right=[finite],parallel=True)==ARMS)
    check("Edilgen engeli",not choice(p,acc,right=[w("yazıldı","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING")],parallel=True))
    check("İyelik ispatı",not choice(p,acc,[w("onun","PRON","CASE_GEN")],[finite],parallel=True))
    check("Boş öbek",not choice(p,acc))
    check("Virgülsüz paralellik yok",not parallel([],[],[],[]))
    check("Ayrı kök önerisi gerekli",not choice(verbword,cop,[abl,earlier_conj],[abl,finite]))
    return done
