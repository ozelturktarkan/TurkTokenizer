"""Kullanıcının başlattığı koşuda çalışan küçük yapay sınamalar."""
import json
from .bag import boundaries,dictionary,key,shape,cues,features,fold
from .ad import nominal,spellings
from .olcum import classify,difference
from .hazirla import require


def tests():
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)

    def idx(word,pos="NOUN",flag="0"):
        return {(word,pos):[("1",flag)]}
    def packed(root,events=(),start="NOUN",end="NOUN"):
        return key([root,start,events,end])
    def path(word,steps,kind="NOUN",end="NOUN"):
        parts=[dict(kind="ROOT",surface=word)]
        events=[]
        for mid,out,s in steps:
            events.append([mid,out])
            if s is not None:
                parts.append(dict(kind="AFFIX",surface=s,morpheme_id=mid))
        return dict(key=packed(word,events,kind,end),parts=parts)
    def links(p,word,pos="NOUN"):
        return boundaries("".join(x["surface"] for x in p["parts"]),p,idx(word,pos))

    agent=("N_AGENT","NOUN","çi")
    number=("NUMBER_PL","-","ler")
    acc=("CASE_ACC","-","i")
    poss=("POSS_3_SING","-","i")
    x=path("iş",[agent,number,acc])
    a=links(x,"işçi")
    expected=packed("işçi",[number[:2],acc[:2]])
    check("Türetme sınırı",len(a)==1 and a[0]["view"]==expected and a[0]["tier"]=="dar")
    check("Yüzey kalanını koru",a[0]["stem"]=="işçi" and a[0]["rest"]=="leri")
    check("Türetme etiketi",a[0]["consumed"]==["N_AGENT"])
    check("Yalın baş",links(path("iş",[agent]),"işçi")[0]["view"]==packed("işçi"))
    check("Sözlükte farklı tür",not links(x,"işçi","ADJ"))
    check("Aksan ayrı",not links(x,"işçî"))
    check("İç harfte sınır yok",not links(x,"işç"))
    check("Çoğul kökleşemez",not links(x,"işçiler"))
    check("Hâl kökleşemez",not links(x,"işçileri"))
    check("İyelik kökleşemez",not links(path("iş",[agent,("POSS_3_SING","-","si")]),"işçisi"))
    check("Bozuk yüzey",not boundaries("işçiden",x,idx("işçi")))
    check("Özel işaret",boundaries("işçileri",x,idx("işçi",flag="1"))[0]["tier"]=="özel")
    check("Özel kök",not links(path("iş",[agent],"PROPN"),"işçi"))
    check("Miras alınan olay",not links(dict(x,inherited_events=[1]),"işçi"))
    check("Yerleşim parçası",not links(dict(x,parts=x["parts"]+[dict(kind="LAYOUT",surface="'")]),"işçi"))
    check("Fiziksel kayıtsız ek",not links(path("iş",[("N_AGENT","NOUN",None)]),"işçi"))
    check("Farklı kayıt",not links(dict(x,parts=[x["parts"][0],dict(x["parts"][1],morpheme_id="OTHER")]),"işçi"))
    check("Türetme sonrası çekim",not links(path("iş",[number,agent]),"işlerçi"))
    check("Yanlış ara tür",not links(path("iş",[("N_AGENT","ADJ","çi")],end="ADJ"),"işçi","ADJ"))
    check("Yanlış son tür",not links(path("iş",[agent],end="ADJ"),"işçi"))
    k=path("göz",[("N_NESS_PLACE","NOUN","lüğ"),("CASE_ACC","-","ü")])
    check("Kural izi olmadan yumuşatma yok",not links(k,"gözlük"))
    k["parts"][1]["realization_rules"]=["softening"]
    check("Yumuşama izi",links(k,"gözlük")[0]["change"]=="k → ğ")
    k["parts"][2]["surface"]="de"
    check("Ünsüz önünde yumuşatma yok",not links(k,"gözlük"))
    check("Çift yapım",links(path("iş",[agent,("N_NESS_PLACE","NOUN","lik")]),"işçilik")[0]["rest"]=="")
    part=path("koş",[("PART_AN","ADJ","an"),("ZERO_NOUN","NOUN",None),("NUMBER_PL","-","lar")],"VERB")
    check("Sıfır dönüşüm",links(part,"koşan")[0]["tier"]=="geniş")
    check("Sıfır dönüşüm ve çoğul",not links(part,"koşanlar"))
    check("Eylem adı",links(path("yaz",[("VN_MA","NOUN","ma")],"VERB"),"yazma")[0]["tier"]=="geniş")
    check("Bilinmeyen olay",not links(path("iş",[("OTHER","NOUN","çi")]),"işçi"))
    nodes=shape("işçileri",[x,x],idx("işçi"))
    check("Aynı anahtarı iki kez sayma",len(nodes)==1 and nodes[x["key"]]["routes"]==2 and len(nodes[x["key"]]["links"])==1)
    other=packed("işçi",[number[:2],poss[:2]])
    check("Aynı diziyi tanı",classify(expected,expected)=="tam")
    check("İyelik belirtmeden ayrılır",classify(other,expected)!="tam")
    check("Son tür denetimi",classify(packed("işçi",end="VERB"),packed("işçi"))!="tam")
    check("Aynı yazım başka tür",classify(packed("işçi",start="ADJ"),packed("işçi"))!="tam")
    check("Ek sırası",classify(packed("işçi",[acc[:2],number[:2]]),expected)!="tam")
    check("Sayı farkı",difference(x["key"],packed("işçi",[acc[:2]]))=="sayı")
    check("İyelik farkı",difference(other,expected)=="iyelik")
    check("Tür farkı",difference(packed("ev",start="PROPN"),packed("ev"))=="PROPN → NOUN")
    check("Kaynak boşluğu",difference("",expected)=="aday yok")
    check("Türkçe harf",fold("Iİ")=="ıi")
    check("Etiketle eşleştir",dictionary([dict(query="iş",headwords=[dict(headword="İş",id=1,tags=["isim","mecaz"])])])==idx("iş",flag="?"))
    check("Farklı yazımı atla",not dictionary([dict(query="kar",headwords=[dict(headword="kâr")])]))
    check("Yalın gövde",nominal("İŞ",idx("iş"))==[packed("iş")])
    check("Üç olası okuma",len(nominal("kedileri",idx("kedi")))==3)
    check("Ek fiil",packed("kedi",[("COP_PAST","VERB"),("AGR_3_SING","-")],end="VERB") in nominal("Kediydi",idx("kedi")))
    check("Bulunma ve ilgi",packed("iş",[("CASE_LOC","-"),("REL_KI_ADJ","ADJ")],end="ADJ") in nominal("işteki",idx("iş")))
    check("Ünlü uyumu",not nominal("işta",idx("iş")))
    check("Sıfat adına izin verme",not nominal("ev",idx("ev","ADJ")))
    check("Ünsüz sonrası ortak biçim",len(nominal("evi",idx("ev")))==2)
    check("Yönelme",packed("kedi",[("CASE_DAT","-")]) in nominal("kediye",idx("kedi")))
    check("Çoğul ayrılma",packed("kuş",[number[:2],("CASE_ABL","-")]) in nominal("kuşlardan",idx("kuş")))
    check("Kesme denemesi","Kedi'ye" in spellings("kediye",nominal("kediye",idx("kedi"))))
    check("Ham biçim yinelenmez","Kedi" not in spellings("Kedi",[]))
    imp=packed("bak",[("TAM_IMP","-")],"VERB","VERB")
    check("Emir ve yönelme","solda yönelme adayı" in cues("eve",".",[imp],[packed("ev",[("CASE_DAT","-")])]))
    check("Emirsiz bağlam","emir adayı" not in cues("eve",".",[expected],[]))
    check("Olayları sakla",features(other)==["NUMBER_PL","POSS_3_SING"])
    return passed
