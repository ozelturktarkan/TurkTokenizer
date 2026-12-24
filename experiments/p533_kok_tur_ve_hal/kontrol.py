"""Yalnız kullanıcı koşusunda çalıştırılacak yapay sınamalar."""
import json
from .bag import AXES, MODES, applicable, choose, resolve
from .kaynak import family
from .hazirla import require
from .olcum import state, transition, pack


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

    def trial(cur,alt,raw,left=(),right=(),allow=(),support=None):
        seq=[*left,u(raw,cur,*alt),*right]
        return choose(seq,len(left),[cur],allow,support or {})
    def pick(r,mode="ek33"):
        return r[mode][0]

    acc="CASE_ACC"
    p3="POSS_3_SING"
    gen="CASE_GEN"
    det=u("bir",key("bir","DET"))
    degree=u("çok",key("çok","ADV"))
    head=noun("kitap","kitap")
    compound=noun("rengi","renk",p3)
    finite=u("açtı",key("aç","VERB","TAM_PAST","AGR_3_SING"))
    pas=u("açıldı",key("aç","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING"))
    owner=noun("çocuğun","çocuk",gen)
    verb=u("okuması",key("oku","VERB","VN_MA",p3,end="NOUN"))
    adv=u("hemen",key("hemen","ADV"))
    stop=u(".")
    forword=u("için",key("için","ADP"))
    plain=key("yen","NOUN",p3)
    adj=key("yeni","ADJ")
    check("Tek önerili K02",applicable("K02.2",[plain]))
    check("Tek önerili K04",applicable("K04.2",[plain]))
    check("K16 sabit",not applicable("K16.2",[plain]))
    check("K15 sabit",not applicable("K15.3",[plain]))
    check("Boş yol",not applicable("K02.2",[]))
    check("Çoklu yol",not applicable("K02.2",[plain,adj]))
    check("Çelişki",not applicable("K04.2",["!"]))
    check("Koşul adları",len(set(MODES))==7 and len(AXES)==4)
    n=trial(plain,[adj],"yeni",[det],[head])
    check("Açık ad önünde sıfat",pick(n)==adj)
    check("Güçlü kanıt",pick(n,"dar33")==adj)
    check("Tek başına eksiz",pick(n,"eksiz33")==adj)
    check("Diğer kurallar bağımsız",all(pick(n,m)==plain for m in AXES[1:]))
    check("Aday yok",pick(trial(plain,[],"yeni",[det],[head]))==plain)
    check("İzinli yol",pick(trial(plain,[adj],"yeni",[det],[head],[plain]))==plain)
    check("Eksiz yazım eşleşmeli",pick(trial(plain,[adj],"yenisi",[det],[head]))==plain)
    check("Baş gereksinimi",pick(trial(plain,[adj],"yeni",[det]))==plain)
    check("Derece ve ad",pick(trial(plain,[adj],"yeni",[degree],[head]),"dar33")==adj)
    check("Zayıf kanıt",pick(trial(plain,[adj],"yeni",[owner],[head]),"dar33")==plain)
    check("Geniş koşul",pick(trial(plain,[adj],"yeni",[owner],[head]))==adj)
    check("Ara sıfat",pick(trial(plain,[adj],"yeni",[det],[u("büyük",key("büyük","ADJ")),head]))==adj)
    check("Edat sınırı",pick(trial(plain,[adj],"yeni",[forword],[head]))==plain)
    check("Bağlaç sınırı",pick(trial(plain,[adj],"yeni",[det],[u("ve",key("ve","CCONJ")),head]))==plain)
    check("Noktalama sınırı",pick(trial(plain,[adj],"yeni",[det],[stop,head]))==plain)
    check("Öbek sınırı",pick(trial(plain,[adj],"yeni",[det],[dict(head,group=2)]))==plain)
    check("Bitişiklik sınırı",pick(trial(plain,[adj],"yeni",[det],[dict(head,joined=False)]))==plain)
    check("Baş ve yüklem belirsiz",pick(trial(plain,[adj],"yeni",[det],
          [u("yazar",key("yazar","NOUN"),key("yaz","VERB","TAM_AOR","AGR_3_SING"))]))==plain)
    word=key("yazı","NOUN")
    short=key("yaz","NOUN",p3)
    nn=trial(short,[word],"Yazı",[owner],[compound],support={"yazı":3})
    check("İyelikli baş",pick(nn,"dar33")==word)
    check("Çekim çeşitliliği",pick(trial(short,[word],"yazı",[owner],[compound]),"dar33")==short)
    check("Açık hâl yöneticisi",pick(trial(short,[word],"yazı",[owner],[forword]))==short)
    check("Eşit öneri",pick(trial(short,[word,key("yazı","ADJ")],"yazı",[owner],[compound]))==short)
    check("Tekrarlanan anahtar",pick(trial(short,[word,word],"yazı",[owner],[compound]))==word)
    ins=key("bakış","NOUN","CASE_INS")
    vn=key("bak","VERB","VN_IS","CASE_INS",end="NOUN")
    check("Eylem adı ve araç",pick(trial(ins,[vn],"bakışla",[det]),"dar33")==vn)
    check("Dış ek uyumsuz",pick(trial(ins,[key("bak","VERB","VN_IS","CASE_LOC",end="NOUN")],
          "bakışla",[det]))==ins)
    check("İç içe türetim yasak",pick(trial(ins,[key("bak","VERB","VN_IS","VN_MA","CASE_INS",end="NOUN")],
          "bakışla",[det]))==ins)
    check("Belirleyici yok",pick(trial(ins,[vn],"bakışla"))==ins)
    check("Yanlış başlangıç türü",pick(trial(ins,[key("bak","ADJ","VN_IS","CASE_INS",end="NOUN")],
          "bakışla",[det]))==ins)
    pl=key("değişiklik","NOUN","NUMBER_PL")
    ness=key("değişik","ADJ","A_NESS","NUMBER_PL",end="NOUN")
    check("Sıfattan ad",pick(trial(pl,[ness],"değişiklikler",[det]),"ekli33")==ness)
    ma=key("çalış","VERB","VN_MA",p3,end="NOUN")
    old=key("çalışma","NOUN",p3)
    check("İyelikli eylem adı",pick(trial(old,[ma],"çalışması",[owner]))==ma)
    check("Aynı iyelik",pick(trial(old,[ma],"çalışması",[owner]),"dar33")==old)
    aor=key("başla","VERB","TAM_AOR","AGR_3_SING")
    check("Geniş zaman",pick(trial(key("baş","NOUN","NUMBER_PL"),[aor],
          "başlar",[u("o",key("o","PRON"))],[stop]))==aor)
    nounadj=key("zor","NOUN","CASE_LOC")
    zero=key("zor","ADJ","ZERO_NOUN","CASE_LOC",end="NOUN")
    check("Adlaşmış sıfat",pick(trial(nounadj,[zero],"zorda",[degree]),"tur33")==zero)
    check("Adlaşma bağlamı",pick(trial(nounadj,[zero],"zorda"))==nounadj)
    rare=key("ara","NOUN","POSS_1_SING","CASE_DAT")
    vm=key("ara","VERB","VN_MA",end="NOUN")
    check("Eylem adı türü",pick(trial(rare,[vm],"arama",[det],[compound]),"tur33")==vm)
    check("Uzak tamlayan",pick(trial(rare,[vm],"arama",[owner,det],[compound]))==rare)
    pro=key("ben","PRON",acc)
    check("Kişi zamiri",pick(trial(key("ben","NOUN",p3),[pro],"beni",[],[finite]))==pro)
    cop=key("öğretmen","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")
    check("Ad yüklemi",pick(trial(key("öğretmen","NOUN","POSS_1_SING"),[cop],"öğretmenim",
          [u("ben",key("ben","PRON"))],[stop]))==cop)
    poss=key("kitap","NOUN",p3)
    obj=key("kitap","NOUN",acc)
    def case(right,left=None):
        return trial(poss,[obj],"kitabı",[owner] if left is None else left,right)
    check("Sağdaki iyelikli eylem adı",pick(case([verb]),"dar33")==obj)
    check("Doğrudan iyelik",pick(case([finite]))==poss)
    check("Tamlayan yok",pick(case([verb],[]))==poss)
    check("Tamlayan ve zarf",pick(case([adv,verb]))==obj)
    check("Araya zarf girince dar koşul",pick(case([adv,verb]),"dar33")==poss)
    check("Araya ad girince",pick(case([head,verb]))==poss)
    check("İki zarf",pick(case([adv,adv,verb]))==poss)
    check("Edat engeli",pick(case([forword,verb]))==poss)
    check("Çatı engeli",pick(case([u("okunması",key("oku","VERB","VOICE_PASS","VN_MA",p3,end="NOUN"))]))==poss)
    check("Fiilimsi kendi yolunda",pick(case([u("okuma",key("oku","VERB","VN_MA",end="NOUN"),poss)]))==poss)
    check("Birinci kişi",pick(case([u("okumam",key("oku","VERB","VN_MA","POSS_1_SING",end="NOUN"))]))==poss)
    check("Kök korunur",pick(trial(poss,[key("kit","NOUN",acc)],"kitabı",[owner],[verb]))==poss)
    check("İç çekim korunur",pick(trial(poss,[key("kitap","NOUN","NUMBER_PL",acc)],"kitabı",[owner],[verb]))==poss)
    check("Belirtmeden iyeliğe",pick(trial(obj,[poss],"kitabı",[owner],[stop]))==poss)
    check("Belirtme ve fiilimsi",pick(trial(obj,[poss],"kitabı",[owner],[verb]))==obj)
    pn=key("Ece","PROPN",p3)
    pa=key("Ece","PROPN",acc)
    check("Kesme",pick(trial(pn,[pa],"Ece’yi",[],[finite]))==pa)
    check("Edilgen yüklem",pick(trial(pn,[pa],"Ece’yi",[],[pas]))==pn)
    check("Kesmeye bağlı kanıt",pick(trial(pn,[pa],"Eceyi",[],[finite]))==pn)
    votes=[dict(mode="hal33",level=2,key=obj,reason="a"),dict(mode="tur33",level=1,key=pro,reason="b")]
    check("Güç sırası",resolve(votes,[poss],"ek33")[0]==[obj])
    check("Sıra bağımsızlığı",resolve(votes,[poss],"ek33")==resolve(votes[::-1],[poss],"ek33"))
    votes[1]["level"]=2
    check("İki güçlü rakip",resolve(votes,[poss],"dar33")[1]["tied"])
    check("Çakışmada eski anahtar",resolve(votes,[poss],"ek33")[0]==[poss])
    check("Dar koşulda kanıt şartı",resolve([],[poss],"dar33")[0]==[poss])
    def diff(a,b):
        return family(dict(ek32=pack([a]),gold=b))
    check("Kök eksiz grubu",diff(plain,adj)=="kök ve eksiz yol")
    check("Kök ekli grubu",diff(ins,vn)=="kök ve ekli yol")
    check("Tür grubu",diff(rare,vm)=="tür")
    check("Ek grubu",diff(poss,obj)=="ek zinciri")
    ref=dict(status="multiple",gold_key=obj,selector="match")
    check("Düzeltme",transition([poss],[obj],ref)["fixed"]==1)
    check("Kayıp",transition([obj],[poss],ref)["lost"]==1)
    check("Başka yanlış",transition([poss],[pro],ref)["wrong_again"]==1)
    check("Eski doğru",transition([obj],[obj],ref)["retained"]==1)
    check("Aday eksikliği",state([obj],dict(ref,status="root_gap"))=="ölçülemedi")
    return passed
