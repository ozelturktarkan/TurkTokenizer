"""Yapay karşı örnekler yalnız BASLAT.cmd koşusunda değerlendirilir."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from experiments.p527_gelecek_sifat_fiil.bag import alternatives, features
from .bag import refine_change
from .hazirla import require
from .olcum import state, transition, cell


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def unit(raw,*keys):
        return dict(raw=raw,keys=keys,joined=True,group=1,complete=bool(keys),word=bool(keys))
    def word(raw,head,*tags):
        return unit(raw,key(head,"NOUN",*tags))
    def part(*tags,end="ADJ"):
        return key("çık","VERB","PART_FUT",*tags,end=end)
    def trial(base,old,*rs,raw="çıkacak",left=(),right=(),allowed=()):
        seq=[*left,unit(raw,base,old,*rs),*right]
        i=len(left)
        paths=parse(seq[i]["keys"])
        pools=alternatives(paths[0],paths)
        rivals={n:sorted({v.key for v in vs}) for n,vs in zip(("finite","nominal","other"),pools)}
        return refine_change(seq,i,[base],[old],list(allowed),rivals,features(seq,i,paths[0]))
    def both(r,k):
        return r["dar28"]==r["ek28"]==[k]
    def wide(r,x,y):
        return r["dar28"]==[x] and r["ek28"]==[y]

    p=part()
    name=key("çıkacak","NOUN")
    fin=key("çık","VERB","TAM_FUT","AGR_3_SING")
    plain=word("sonuç","sonuç")
    acc=word("sonucu","sonuç","CASE_ACC")
    owned=word("sonucu","sonuç","POSS_3_SING")
    abl=word("evden","ev","CASE_ABL")
    loc=word("evde","ev","CASE_LOC")
    gen=word("evin","ev","CASE_GEN")
    third=word("evinin","ev","POSS_3_SING","CASE_GEN")
    placc=word("sonuçları","sonuç","NUMBER_PL","CASE_ACC")
    noun=word("kişi","kişi")
    person=unit("sen",key("sen","PRON"))
    de=unit("de",key("de","CONJ"))
    conj=unit("ve",key("ve","CONJ"))
    wh=unit("ne",key("ne","PRON"))
    adjunct=unit("önceden",key("önceden","ADV"))
    cmd=unit("alın",key("al","VERB","TAM_IMP","AGR_2_PLUR"),key("alın","NOUN"))
    verb=unit("gördü",key("gör","VERB","TAM_PAST","AGR_3_SING"))
    adj=unit("yeni",key("yeni","ADJ"))
    derived=unit("tuzsuz",key("tuz","NOUN","WITHOUT",end="ADJ"))
    det=unit("bir",key("bir","DET"))
    weekday=word("cuma","cuma")
    title=unit("Ada",key("ada","PROPN"))
    group=unit("Ekibinin",key("ekip","PROPN","POSS_3_SING","CASE_GEN"))
    inf=unit("görmek",key("gör","VERB","INF_MAK",end="NOUN"))
    participle=unit("gördüğü",key("gör","VERB","PART_DIK","POSS_3_SING",end="ADJ"))
    obj=unit("gördüğünü",key("gör","VERB","PART_DIK","POSS_3_SING","CASE_ACC",end="NOUN"))
    def lex(*right,left=(),allowed=()):
        return trial(p,name,fin,left=left,right=right,allowed=allowed)
    check("Eksiz ve iyeliksiz",wide(lex(plain),name,p))
    check("Ayrılma ve baş",both(lex(plain,left=[abl]),p))
    check("Ayrılma ve belirtme",both(lex(acc,left=[abl]),p))
    check("Tek başına iyelik",both(lex(owned,left=[abl]),name))
    check("Bulunma ve baş",both(lex(plain,left=[loc]),p))
    check("Takvim",both(lex(weekday),p))
    check("Takvim için ad yolu",both(lex(unit("cuma",key("cuma","ADV"))),name))
    check("Eksiz niteleyici",both(lex(plain,left=[adj]),name))
    check("Türemiş niteleyici",both(lex(plain,left=[derived]),name))
    check("Belirleyici",both(lex(plain,left=[det]),name))
    check("Sağdaki emir",both(lex(cmd),name))
    check("İyelikli baş",both(lex(owned),name))
    check("Yüklem ve çoğul nesne",wide(lex(placc,verb,left=[noun]),name,p))
    check("Miktar ve özel adlar",both(lex(title,group,left=[unit("20",key("20","NUM")),noun]),p))
    check("Kopuk öbek",both(lex(dict(plain,joined=False)),name))
    check("Farklı grup",both(lex(dict(plain,group=2)),name))
    check("Sağ bağlaç",both(lex(conj,weekday),name))
    check("Sol bağlaç",wide(lex(plain,left=[abl,conj]),name,p))
    check("Kişi engeli",both(lex(weekday,allowed=[name]),name))
    check("Engel kaydı",lex(weekday,allowed=[name])["rule28"]["blocked"])
    check("İzinli rakip",both(lex(weekday,allowed=[name,p]),p))
    check("Aday sırası",trial(p,name,fin,part(end="NOUN"),right=[plain])==
          trial(p,name,part(end="NOUN"),fin,right=[plain]))

    q=unit("mısın",key("mı","PART","COP_PRESENT","AGR_2_SING",end="VERB"),
           key("mıs","NOUN","POSS_2_SING"))
    ask=trial(p,fin,left=[person,de],right=[q])
    check("Soru parçacığı",both(ask,fin))
    check("Soru kişisi",ask["facts28"]["question_person"]==["AGR_2_SING"])
    check("Soru öznesi",ask["facts28"]["agreement"]=="uyumlu")
    check("Kişi farkı",trial(p,fin,left=[unit("biz",key("biz","PRON"))],right=[q])["facts28"]["agreement"]=="uyuşmaz")
    check("Özne açık",trial(p,fin,right=[q])["facts28"]["agreement"]=="açık")
    check("Parçacıkta ad rakibi",not trial(p,fin,right=[word("misin","mis","POSS_2_SING")])["facts28"]["question_person"])
    check("Soruya taşmayan bağ",not trial(p,fin,right=[conj,q])["facts28"]["question_person"])
    check("Söz aktarımı",both(trial(p,fin,right=[unit("dedi",key("de","VERB","TAM_PAST","AGR_3_SING"))]),fin))
    passive=key("yap","VERB","VOICE_PASS","PART_FUT",end="ADJ")
    passive_fin=key("yap","VERB","VOICE_PASS","TAM_FUT","AGR_3_SING")
    check("Edilgen niteleme",both(trial(passive,passive_fin,raw="yapılacak",left=[abl],right=[title,group]),passive))
    check("Etken yargı",both(trial(p,fin,left=[abl],right=[title,group]),fin))
    check("Eksik ilgi",both(trial(passive,passive_fin,raw="yapılacak",left=[abl],right=[title,title]),passive_fin))
    split=unit("Ekibinin",key("ekip","PROPN"),key("ekip","NOUN","POSS_3_SING","CASE_GEN"))
    check("Özel ad ve ilgi farklı yollarda",both(trial(passive,passive_fin,raw="yapılacak",
          left=[abl],right=[title,split]),passive_fin))

    she=part("POSS_3_SING")
    action=part("POSS_3_SING",end="NOUN")
    def nom(*right,left=()):
        return trial(she,action,raw="çıkacağı",right=right,left=left)
    content=word("anlamına","anlam","POSS_3_SING","CASE_DAT")
    check("Nesne mastar bağı",both(nom(acc,inf),she))
    check("Yalnız belirtme",both(nom(acc),action))
    check("İyelik ve mastar",both(nom(owned,inf),action))
    check("İyelikli tamlayan",wide(nom(loc,left=[third]),action,she))
    check("Yalın tamlayan",both(nom(loc,left=[gen]),action))
    check("İçerik adı",wide(nom(content,verb),action,she))
    mixed=unit("anlamına",key("anlam","NOUN","POSS_3_SING"),key("baş","NOUN","POSS_3_SING","CASE_DAT"))
    check("İçerik ve yönelme farklı yollarda",both(nom(mixed,verb),action))
    check("Bitişik tamlayan",both(nom(content,verb,left=[gen]),action))
    check("Çekimli fiil yok",both(nom(content,inf),action))
    check("Mastar öncesi sınır",both(nom(acc,conj,inf),action))
    you=part("POSS_2_SING")
    you_n=part("POSS_2_SING",end="NOUN")
    gen_alt=key("çıkacak","NOUN","CASE_GEN")
    def second(*right,left=()):
        return trial(you,you_n,gen_alt,raw="çıkacağın",right=right,left=left)
    check("İç tamlama",wide(second(plain,owned),you_n,gen_alt))
    check("Açık ikinci kişi",both(second(plain,owned,left=[person]),you_n))
    check("İç başın iyeliği yok",both(second(plain,acc),you_n))
    check("Soru ve yan cümle",both(second(de,wh,obj),gen_alt))
    check("Yan cümlede belirtme yok",both(second(de,wh,participle),you_n))
    check("Nesne ve yüklem",wide(trial(you,gen_alt,you_n,raw="çıkacağın",left=[loc],right=[acc,verb]),gen_alt,you_n))
    check("Sabit ilgi eki",both(trial(you,gen_alt,you_n,raw="çıkacağın",right=[owned]),gen_alt))
    they=part("POSS_3_PLUR")
    simple=part("POSS_3_PLUR",end="NOUN")
    expanded=part("NUMBER_PL","CASE_ACC",end="NOUN")
    lexical=key("çıkacak","NOUN","NUMBER_PL","CASE_ACC")
    def plural(*right,left=(),extra=(expanded,lexical)):
        return trial(they,simple,*extra,raw="çıkacakları",left=left,right=right)
    check("Sıfat-fiil ve çokluk",both(plural(de,obj,left=[participle]),lexical))
    check("Adlaşmış nesne",both(plural(adjunct,participle),expanded))
    check("Çoğul ve tamlayan",both(plural(adjunct,participle,left=[gen]),simple))
    check("Yetersiz çokluk",both(plural(plain),simple))
    check("Ad yolu eksik",both(plural(de,obj,left=[participle],extra=(expanded,)),simple))
    check("Çoğul yolu eksik",both(plural(adjunct,participle,extra=(lexical,)),simple))
    check("Çoklu rakip",both(plural(adjunct,participle,extra=(expanded,expanded.replace('"-"','"X"'))),simple))
    check("Önceki adlaşma kaydı",plural(de,obj,left=[participle])["rule28"]["family"]=="adlaşmış")
    ref=dict(status="multiple",gold_key=fin,selector="match")
    check("Düzeltme",transition([p],[fin],ref)["fixed"]==1)
    check("Kayıp",transition([fin],[p],ref)["lost"]==1)
    check("Farklı yanlış",transition([p],[name],ref)["wrong_again"]==1)
    check("Kök eksiği",state([p],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Boş seçici hücresi",cell(None)=="None")
    return passed
