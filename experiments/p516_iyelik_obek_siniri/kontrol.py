"""Yapay sınamalar koşu sırasında çalışır."""
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p514_iyelik_train_aktarimi.bag import paired,scope
from .bag import SECOND,THIRD,GEN,ACC,INS,noun_type,examine,combine
from .olcum import compare,counts
from .hazirla import require


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def form(pos,*seq,root="örnek",end=None):
        return key([root,pos,[(m,"-") for m in seq],end or pos])
    def noun(*seq):
        return form("NOUN",*seq)
    def make(*prefix,case=ACC):
        return [noun(*prefix,p,case) for p in (SECOND,THIRD)]
    direct=make()
    plural=make("NUMBER_PL")
    derived=[form("ADJ","ZERO_NOUN",p,ACC,end="NOUN") for p in (SECOND,THIRD)]
    part=[form("VERB","PART_DIK",p,ACC,end="NOUN") for p in (SECOND,THIRD)]
    pr=form("PRON",GEN,root="sen")
    adj=form("ADJ")
    det=form("DET")
    imp=form("VERB","TAM_IMP","AGR_2_SING")
    gen=noun(GEN)
    ins=noun(SECOND,INS)
    finite=form("VERB","TAM_PAST","AGR_3_SING")
    chain=make(case=GEN)
    def sample(prefix="Senin ara",middle=(),target=None,others=None):
        keys=direct if target is None else target
        lex={"Senin":[pr],"senin":[pr],"ara":list(middle),"son":keys,
             "öbek":[noun(SECOND)],"sınır":[finite],"kadar":[form("ADP")],**(others or {})}
        words=prefix.split()+["son"]
        return examine(words,len(words)-1,[p for p in paired(keys) if scope(p[0])],lex)
    check("Tekil ad",noun_type(direct[0])=="tekil")
    check("Çoğul ad",noun_type(plural[1])=="çoğul")
    check("Adlaşma",noun_type(derived[0])=="tekil")
    check("Fiilimsi ayrımı",not noun_type(part[0]))
    check("Sol sınır",not sample("")["raw_hint"])
    check("Çift eksik",not sample(middle=[adj],target=direct[:1])["raw_hint"])
    check("Bitişik kişi",sample("senin")["raw_hint"]==SECOND and not sample("senin")["signal"])
    check("Zamir yolu yok",not sample(middle=[adj],others={"Senin":[gen]})["raw_hint"])
    check("Kişi kapsamı",not sample("bizim",others={"bizim":[gen]})["raw_hint"])
    check("Sıfat tek okuma",sample(middle=[adj])["signal"]==SECOND)
    check("Sıfat ve emir",sample(middle=[adj,imp])["rival"]=="emir adayı")
    check("Emir kararı engeller",not sample(middle=[adj,imp])["signal"])
    check("Yalnız emir",not sample(middle=[imp])["raw_hint"])
    check("Ad ve sıfat",not sample(middle=[adj,noun()])["signal"])
    check("Birleşik ad olasılığı",sample(middle=[noun()])["raw_hint"]==SECOND)
    check("Birleşik adı zorlamaz",not sample(middle=[noun()])["signal"])
    check("Belirleyici ve çoğul",sample(middle=[det],target=plural)["signal"]==SECOND)
    check("Belirleyici tek başına",not sample(middle=[det])["raw_hint"])
    mixed=sample(middle=[det,adj,noun()],target=direct+plural+part)
    check("Çoğul yolunu ayırır",mixed["target_keys"]==[plural[0]])
    check("Karma yolu kabul etmez",not mixed["signal"])
    check("Çift dışı hedef",not sample(middle=[adj],target=direct+[form("ADV")])["signal"])
    check("Fiilimsiyle ad yarışıyor",not sample(middle=[adj],target=part+direct)["signal"])
    check("Çıplak fiilimsi",not sample(middle=[adj],target=part)["raw_hint"])
    shared=sample(middle=[ins])
    check("Ortak sahip işareti",shared["reason"]=="ortak sahip olasılığı" and shared["raw_hint"]==SECOND)
    check("Araç rakibi",not shared["signal"] and bool(shared["rival"]))
    check("Başka kişiyle araç",not sample(middle=[noun(THIRD,INS)])["raw_hint"])
    check("Ortak sahip dış hâli",not sample(middle=[ins],target=make(case="CASE_LOC"))["raw_hint"])
    check("Daha yakın baş",sample("senin öbek ara",[adj])["reason"]=="daha yakın tamlayan veya iyelikli baş")
    check("İlgeç",sample("senin öbek kadar")["reason"]=="ilgeç sınırı")
    check("Araya yüklem girdi",sample("senin sınır ara",[adj])["reason"]=="çekimli eylem sınırı")
    check("Noktalama",sample("senin öbek , ara",[adj])["reason"]=="öbek sınırı")
    check("Bağlaç",not sample("senin ve ara",[adj])["raw_hint"])
    check("Yeni zamir",not sample("senin onun ara",[adj])["raw_hint"])
    check("Eksik ara okuma",sample()["reason"]=="ara aday eksik")
    check("Pencerenin sonu",sample("senin ara ara ara ara",[adj])["gap"]==4)
    check("Pencere dışı",sample("senin ara ara ara ara ara",[adj])["gap"]==-1)
    nested=sample(middle=chain)
    check("İçte ikinci dışta üçüncü",nested["signal"]==THIRD)
    check("Dış hedef desteği",nested["target_keys"]==[direct[1]])
    check("Dış hâl rakibi",not sample(middle=chain+[noun(SECOND)])["signal"])
    check("İyelikli fiilimsi rakibi",not sample(middle=chain,target=direct+part)["signal"])
    check("Sade ilgi adayı",sample("ara",[gen])["raw_hint"]==THIRD)
    check("İlgi tek başına öneri vermez",not sample("ara",[gen])["signal"])
    check("İyelikli tamlayan",sample("ara",chain)["reason"]=="iç iyelikten bağımsız dış ilgi")
    check("İç kişi çoğul",sample("ara",[noun("POSS_2_PLUR",GEN)])["raw_hint"]==THIRD)
    check("Eylem adının dış ilgisi",sample("ara",[form("VERB","VN_MA",GEN,end="NOUN")])["reason"]=="eylem adı tamlayanı")
    check("Kesme işareti",sample("Deniz’in",others={"Deniz’in":[form("PROPN",GEN)]})["reason"]=="kesmeli özel ad tamlayanı")
    title={"Örnek":[form("PROPN")],"Kurulu":[noun(THIRD)]}
    check("Özel ad öbeği",sample("Örnek Kurulu",others=title)["reason"]=="özel ad öbeği")
    check("Başlık tek başına yetmez",not sample("KENT Kurulu",others=title)["raw_hint"])
    check("Başın ilgisi yok",not sample("ara",[noun(SECOND)])["raw_hint"])
    check("Eski ikinci korunur",combine(SECOND,nested)["person"]==SECOND and combine(SECOND,nested)["conflict"])
    check("Eski üçüncü korunur",combine(THIRD,shared)["person"]==THIRD and combine(THIRD,shared)["conflict"])
    check("Yeni işaret",combine("",nested)["person"]==THIRD)
    check("Ortak sahip ertelenir",not combine("",shared)["person"])
    check("Kaynakla uyum",compare(direct[0],paired(direct),SECOND,[direct[0]])=="uyum")
    check("Karşı kişi",compare(direct[1],paired(direct),SECOND,[direct[0]])=="ters yön")
    check("Aynı yazım farklı çift",compare(direct[1],paired(direct+plural),SECOND,[plural[0]])=="başka çift")
    check("Eksik yol",compare(noun(),paired(direct),SECOND,[direct[0]])=="çift dışı")
    check("Boş işaret",compare(direct[1],paired(direct),"",[])=="işaret yok")
    check("Boş grup",counts([])["n"]==0)
    return passed
