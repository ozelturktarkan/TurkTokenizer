"""P529 yapay denetimleri yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from experiments.p527_gelecek_sifat_fiil.bag import alternatives, features
from .bag import decide_future, LOC_RULE, MODES
from .hazirla import require
from .olcum import cell, state, transition


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def u(raw,*keys):
        return dict(raw=raw,keys=keys,joined=True,group=1,word=bool(keys),complete=bool(keys))
    def noun(raw,root,*tags):
        return u(raw,key(root,"NOUN",*tags))
    def part(*tags,end="ADJ",root="yaz"):
        return key(root,"VERB",*tags,end=end)
    def sample(base,*extra,left=(),right=(),raw="yazacak",old=None,prev=None,allowed=(),pair=False):
        seq=[*left,u(raw,base,*extra),*right]
        i=len(left)
        paths=parse(seq[i]["keys"])
        pools=alternatives(paths[0],paths)
        rivals={n:sorted({v.key for v in vs}) for n,vs in zip(("finite","nominal","other"),pools)}
        rule=dict(selected=True,reason=LOC_RULE) if pair else None
        return decide_future(seq,i,[base],[prev or old or base],[old or base],list(allowed),
                             rivals,features(seq,i,paths[0]),rule)
    def same(r,k):
        return all(r[m]==[k] for m in MODES[1:])
    def extra_only(r,x,y):
        return r["kapali29"]==r["bag29"]==r["dar29"]==[x] and r["ek29"]==[y]
    def narrow(r,x,y):
        return r["kapali29"]==r["bag29"]==[x] and r["dar29"]==r["ek29"]==[y]

    p=part("PART_FUT")
    v=key("yaz","VERB","TAM_FUT","AGR_3_SING")
    poss="POSS_3_SING"
    pas=part("VOICE_PASS","PART_FUT",poss)
    act=part("VOICE_PASS","PART_FUT",poss,end="NOUN")
    plain=part("PART_FUT",poss)
    nom=part("PART_FUT",poss,end="NOUN")
    owner=noun("notlarının","not","NUMBER_PL",poss,"CASE_GEN")
    loc=noun("defterde","defter","CASE_LOC")
    action=u("durması",key("dur","VERB","VN_MA",poss,end="NOUN"))
    rel=u("gereken",part("PART_AN",root="gerek"))
    head=noun("not","not")
    items=noun("notları","not","NUMBER_PL","CASE_ACC")
    verb=u("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    adj=u("kısa",key("kısa","ADJ"))
    conj=u("ve",key("ve","CONJ"))
    period=u(".")
    def pair(*tail):
        return sample(pas,act,raw="yazılacağı",prev=act,pair=True,left=[owner],right=[loc,*tail])
    full=pair(action,rel)
    check("Edilgen zincir",same(full,act))
    check("Bulunma düzeyi",full["rule29"]["level"]==3 and full["rule29"]["locative"])
    check("Kuralı kapatma",pair()["kapali29"]==[act])
    check("Eksik sağ zincir",pair()["bag29"]==pair()["dar29"]==pair()["ek29"]==[pas])
    check("Etken gövde",sample(plain,nom,raw="yazacağı",prev=nom,pair=True,left=[owner],
          right=[loc,action,rel])["ek29"]==[plain])
    check("Tek eylem adı",pair(action)["ek29"]==[pas])
    check("Sıfat-fiil yerine sıfat",pair(action,adj)["bag29"]==[pas])
    check("İyelik yok",pair(u("durma",key("dur","VERB","VN_MA",end="NOUN")),rel)["bag29"]==[pas])
    split=u("durması",key("dur","VERB","VN_MA",end="NOUN"),key("durma","NOUN",poss))
    check("İyelik ayrı yolda",pair(split,rel)["ek29"]==[pas])
    check("Arada bağlaç",pair(action,conj,rel)["ek29"]==[pas])
    check("Noktalama sınırı",pair(period,action,rel)["ek29"]==[pas])
    check("Kopuk öbek",pair(dict(action,joined=False),rel)["bag29"]==[pas])
    check("Grup sınırı",pair(action,dict(rel,group=2))["ek29"]==[pas])
    check("Önceki gerekçe yok",sample(pas,act,prev=act,left=[owner],right=[loc,action,rel])["kapali29"]==[pas])
    check("Eski yol korundu",same(sample(pas,act,old=act,left=[owner],right=[loc,action,rel]),act))
    check("Baş uzaklığı",full["facts29"]["head"]==1)
    check("İkinci fiilimsi",full["facts29"]["dependent"]==2 and full["facts29"]["after_event"])

    def future(*rs,left=(),raw="yazacak",allowed=()):
        return sample(p,v,raw=raw,left=left,right=rs,allowed=allowed)
    title=u("Ada",key("ada","PROPN"))
    dat=noun("okula","okul","CASE_DAT")
    check("Yalın baş",same(future(head),p))
    check("Çoğul baş",same(future(items),p))
    check("Üçüncü konumda yüklem",future(head,adj,verb)["facts29"]["predicate"]==3)
    check("Beş sözcük sınırı",not future(head,adj,adj,adj,adj,verb)["facts29"]["predicate"])
    check("Sağ baş ve yüklem",future(head,verb)["facts29"]["after_head"])
    check("Bağlaç ötesine geçme",not future(conj,verb)["facts29"]["predicate"])
    check("Bağlaç karşılaştırması",extra_only(future(conj,verb),p,v))
    check("Kesintili bağlaç",same(future(dict(conj,joined=False),verb),p))
    check("Başlık değişimi",narrow(future(title,head,raw="YAZACAK"),p,v))
    check("Başlık ve kişi engeli",same(future(title,head,raw="YAZACAK",allowed=[p]),p))
    check("Engel kaydı",future(title,head,raw="YAZACAK",allowed=[p])["rule29"]["blocked"])
    check("Özel ad ve yönelme",narrow(future(title,head,left=[dat]),p,v))
    check("Özel ad olasılığı",extra_only(future(title,head),p,v))
    check("Miktar başlığı",same(future(title,head,left=[u("5",key("5","NUM")),head]),p))
    check("Çekimli fiil",extra_only(future(verb),p,v))
    check("Zaman başı",same(future(noun("hafta","hafta"),verb),p))
    check("Tarz",same(future(noun("biçimde","biçim","CASE_LOC"),verb),p))
    check("İçerik sorusu",narrow(future(noun("sorusu","soru",poss),left=[u("nasıl",key("nasıl","ADV"))]),p,v))
    check("Eksik çekim yolu",same(sample(p,right=[verb]),p))
    check("Emir yargı sayılmaz",same(future(u("git",key("git","VERB","TAM_IMP","AGR_2_SING"))),p))
    check("İki rakip",same(sample(p,v,v.replace('"-"','"X"'),right=[verb]),p))
    check("Aday sırası",sample(p,v,nom,right=[verb])==sample(p,nom,v,right=[verb]))

    you=u("sen",key("sen","PRON"))
    de=u("de",key("de","CONJ"))
    q=u("mısın",key("mı","PART","COP_PRESENT","AGR_2_SING",end="VERB"))
    def ask(*ls,rs=(q,)):
        return sample(p,v,old=v,left=ls,right=rs)
    check("Parçacık kişisi",ask(you,de)["facts29"]["question_person"]==["AGR_2_SING"])
    check("Açık özne karşılaştırması",extra_only(ask(you,de),v,p))
    check("Özne yok",same(ask(),v))
    check("Özne uyumsuz",same(ask(u("ben",key("ben","PRON"))),v))
    check("Ad yolundan soru kişisi alınmaz",same(ask(you,rs=[noun("misin","mis","POSS_2_SING")]),v))
    check("Soruya geçiş kapalı",same(ask(you,rs=[period,q]),v))
    check("Parçacıkta iki kişi",same(ask(you,rs=[u("mısın",*q["keys"],
          key("mı","PART","COP_PRESENT","AGR_1_SING",end="VERB"))]),v))

    me=part("PART_FUT","POSS_1_SING")
    me_v=key("yaz","VERB","TAM_FUT","AGR_1_SING")
    point=u("bu",key("bu","DET"))
    an=u("bir",key("bir","DET"))
    check("İşaret öbeği",narrow(sample(me,me_v,right=[point,head]),me,me_v))
    check("Birinci kişi ve tamlayan",same(sample(me,me_v,left=[owner],right=[point,head]),me))
    check("Belirleyici",extra_only(sample(me,me_v,right=[an,head]),me,me_v))
    second=part("PART_FUT","POSS_2_SING")
    second_n=part("PART_FUT","POSS_2_SING",end="NOUN")
    gen=key("yazacak","NOUN","CASE_GEN")
    derived=u("satıcılığı",key("satı","NOUN","N_AGENT","N_NESS_PLACE",poss))
    check("Türemiş baş",narrow(sample(second,gen,right=[derived]),second,gen))
    check("İyelik eksik",same(sample(second,gen,right=[u("satıcılık",key("satı","NOUN","N_AGENT","N_NESS_PLACE"))]),second))
    check("Baş ve ikinci yüklem",narrow(sample(second,second_n,right=[items,verb]),second,second_n))
    check("Belirleyicili adlaşma",extra_only(sample(second,second_n,right=[an,head]),second,second_n))
    check("Tamlayan ve bağlaç",extra_only(sample(plain,nom,left=[owner],right=[conj]),plain,nom))
    check("İyelikli ad başı ve yargı",extra_only(sample(plain,nom,left=[owner],right=[items,verb]),plain,nom))
    check("Öbek bölündü",same(sample(plain,nom,left=[owner],right=[items,period,verb]),plain))
    check("Çift iyelik ve ilgeç",narrow(sample(plain,nom,left=[owner],right=[u("için",key("için","ADP"))]),plain,nom))
    check("İkinci kişi çoğul",extra_only(sample(part("PART_FUT","POSS_2_PLUR"),
          part("PART_FUT","POSS_2_PLUR",end="NOUN"),right=[items,action]),
          part("PART_FUT","POSS_2_PLUR"),part("PART_FUT","POSS_2_PLUR",end="NOUN")))

    bare=key("yazacak","NOUN")
    lexical_adj=key("yazacak","ADJ")
    ki=u("haftaki",key("hafta","NOUN","REL_KI_ADJ",end="ADJ"))
    check("Zaman ve ilgi sıfatı",narrow(sample(p,lexical_adj,right=[ki]),p,lexical_adj))
    check("Sözlük adı ve eylem adı",narrow(sample(p,bare,right=[action]),p,bare))
    check("Belirtmeli nesne",same(sample(p,bare,left=[items],right=[action]),p))
    check("İyelikli başla araç adı",same(sample(p,bare,old=bare,right=[noun("suyu","su",poss)]),bare))
    check("Tercih sırası",same(sample(p,bare,old=bare,right=[verb]),bare))
    ref=dict(status="multiple",gold_key=v,selector="match")
    check("Düzeltme",transition([p],[v],ref)["fixed"]==1)
    check("Kayıp",transition([v],[p],ref)["lost"]==1)
    check("Başka yanlış",transition([p],[bare],ref)["wrong_again"]==1)
    check("Kök eksiği",state([p],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Boş seçici",cell(None)=="None")
    return passed
