"""Yapay denetimler. Yalnız kullanıcı başlatıcısıyla çalışır."""
from .hazirla import require,pack
from .kural import Cue,P3,PPL,ACC,GEN,pair,plural_keys,decide
from .olcum import label,matches,transition,counts
from .izler import project

def tests(cfg):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return pack([root,pos,[[x,"-"] for x in tags],end or pos])
    def word(root,pos,*tags,end=None):
        return Cue(root,key(root,pos,*tags,end=end))
    def noun(*tags,root="ev"):
        return key(root,"NOUN",*tags)
    acc=noun(ACC)
    poss=noun(P3)
    many=noun("NUMBER_PL",P3)
    many_acc=noun("NUMBER_PL",ACC)
    pll=noun("NUMBER_PL",PPL)
    keys=(acc,poss,many,many_acc,pll,noun(PPL))
    def owner(left=(),right=(),pl=False):
        return decide(many_acc if pl else acc,many if pl else poss,keys,left,right)
    def obj(left=(),right=(),pl=False):
        return decide(many if pl else poss,many_acc if pl else acc,keys,left,right)
    def hold(d):
        return not (d["dar"] or d["genis"])
    def weak(d):
        return d["genis"] and not d["dar"]
    def both(d):
        return d["genis"] and d["dar"]
    gen=word("ev","NOUN",GEN)
    name=word("Ada","PROPN",GEN)
    city=word("kent","NOUN")
    pron=word("o","PRON","NUMBER_PL",GEN)
    det=word("bu","DET")
    cv=word("taşı","VERB","CONV_IP",end="ADV")
    part=word("al","VERB","PART_AN",end="ADJ")
    owned=word("yaz","VERB","PART_DIK","POSS_2_PLUR",end="ADJ")
    neg=word("bul","VERB","POLARITY_NEG","VN_MA","POSS_2_SING","CASE_DAT",end="NOUN")
    time=word("çöz","VERB","PART_DIK","CASE_ABL",end="NOUN")
    embedded=word("aç","VERB","PART_DIK",P3,ACC,end="NOUN")
    loc=word("ev","NOUN","CASE_LOC")
    aor=word("oku","VERB","TAM_AOR","AGR_3_SING")
    inf=word("al","VERB","INF_MAK",end="NOUN")
    passive=word("ara","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING")
    conj=word("ve","CONJ")
    adj=word("sarı","ADJ")
    check("Dört grup",sum(cfg["groups"].values())==cfg["focus"]==165)
    check("İki yön",cfg["targets"]=={ACC:16,P3:4} and sum(cfg["targets"].values())==cfg["groups"]["fırsat"])
    check("Tüm konumlar",cfg["focus"]+cfg["outside"]==sum(cfg["words"].values())==28450)
    check("Sabit çalışma",not cfg["rescore"] and not cfg["output_modified"] and cfg["source_labels_fixed"])
    check("Engelleme",cfg["former_blocks"]+cfg["new_blocks"]==cfg["blocked"]==27)
    check("Ana koşul",cfg["primary"]=="dar" and cfg["arms"]==["dar","genis"])
    check("İki yönlü",pair(acc,poss) and pair(poss,acc))
    check("Çoğul",pair(many,many_acc))
    check("Sayı farkı",not pair(many,acc))
    check("İyelik sayısı farkı",not pair(pll,many_acc))
    check("Kök değişimi",not pair(acc,noun(P3,root="kapı")))
    check("Tür değişimi",not pair(acc,key("ev","VERB",P3,end="NOUN")))
    check("Son tür farklı",not pair(acc,key("ev","NOUN",P3,end="ADJ")))
    check("Eksiz",not pair(acc,noun()))
    check("Aynı yol",not pair(acc,acc))
    check("Boş aday",not pair(acc,None) and not pair("",poss))
    check("Üçüncü yolda sayı",plural_keys(many,keys)==(pll,))
    check("Tekil gövde",plural_keys(poss,keys)==(noun(PPL),))
    check("Üçüncü yol yok",not plural_keys(acc,(acc,poss)))
    try:
        decide(acc,poss,(acc,),[],[])
    except ValueError:
        check("Kayıt dışı aday engeli",True)
    else:
        raise ValueError("Kayıt dışı aday")
    check("Sahip yok",hold(owner()))
    check("Birinci kişi",hold(owner([word("ben","PRON",GEN)])))
    check("İkinci kişi",hold(owner([word("sen","PRON",GEN)])))
    check("Yalnız tamlayan",weak(owner([gen])))
    check("Zamir ve yan cümle",both(owner([pron],[owned])))
    check("Ölçü",both(owner([gen],[Cue("12cm")])))
    check("Sayı sözcüğü",both(owner([gen],[word("on","NUM")])))
    check("Çoğul ad sınırı",both(owner([name],[Cue(",")],True)))
    check("Tekil ad sınırı",weak(owner([name],[Cue(",")])))
    check("Özel adın parçası",both(owner([name,word("Deniz","PROPN")],[loc])))
    check("Rakip yüklem",weak(owner([gen],[aor])))
    check("İyelik yönü",owner([gen])["direction"]==P3)
    check("Belirtme yönü",obj()["direction"]==ACC)
    check("Yüklem yok",hold(obj([det])))
    check("Tamlayan baskın",hold(obj([det,gen],[part])))
    check("Edilgenlik",hold(obj([det],[passive])))
    check("Ek fiil",hold(obj([],[word("ol","VERB","TAM_FUT","AGR_3_SING")])))
    check("Karmaşık çoğul",hold(obj([part],[embedded],True)))
    check("İlgeç ve mastar",both(obj([word("için","ADP")],[inf])))
    check("İlgi sıfatı ve mastar",both(obj([word("ev","NOUN","CASE_LOC","REL_KI_ADJ",end="ADJ")],[inf])))
    check("Niteleme ve zarf fiil",both(obj([owned],[cv])))
    check("Türemiş niteleyici",both(obj([word("renk","NOUN","WITH",end="ADJ")],[time])))
    check("Bağlı niteleme",both(obj([conj,part],[part])))
    check("Belirleyici",both(obj([det],[part])))
    check("Çekimli eylem adı",both(obj([det],[neg])))
    check("Gelecek ve tamlayan",both(obj([loc],[word("gör","VERB","TAM_FUT","AGR_3_SING"),gen])))
    check("Derece",both(obj([adj,word("en","ADV")],[aor])))
    check("Ardışık nesne",weak(obj([word("kitap","NOUN",ACC)],[aor])))
    check("Paralel yargı",both(obj([adj,aor],[aor])))
    check("Sıralı ad",weak(obj([city,conj],[cv])))
    check("Ad tamlaması",hold(obj([city],[aor])))
    check("Tek eylem",weak(obj([],[aor])))
    check("Belirsiz kaynak",label("unknown","unknown")=="belirsiz")
    check("İki yanlış",label("wrong","wrong")=="üçüncü")
    check("Koruma",label("correct","wrong")=="koruma")
    check("Fırsat",label("wrong","match")=="fırsat")
    ref=dict(reference=acc,full_ids=[3])
    check("Aday kimliği",matches(acc,[3],ref) and not matches(acc,[2],ref))
    check("Yalnız anahtar",matches(acc,[3],dict(ref,full_ids=None)))
    check("Yanlış anahtar",not matches(poss,[3],ref))
    check("Değişmeyen yanlış",transition("wrong","wrong",False)=="aynı")
    check("Değişen yanlış",transition("wrong","wrong",True)=="farklı yanlış")
    check("Kayıp",transition("correct","wrong",True)=="kayıp")
    check("Kazanım",transition("wrong","correct",True)=="kazanım")
    check("Belirsiz",transition("unknown","unknown",True)=="belirsiz değişim")
    b=dict(start=0,end=3,chosen=poss,keys=keys,ids=[2],chosen_ids=[2],route="MORPH",prob=0.8)
    d=dict(start=0,end=3,key=poss,ids=[2],alt=acc,alt_ids=[3],dar=False,genis=True)
    x=project([b],{"0":d},"genis")[0]
    check("Öneri kopyası",x["chosen"]==acc and x["ids"]==[3] and x["prob"] is None)
    check("Asıl karar sabit",b["chosen"]==poss and b["ids"]==[2] and b["prob"]==0.8)
    check("Dar kol aynı",project([b],{"0":d},"dar")[0]==b)
    try:
        project([dict(b,route="BPE")],{"0":d},"genis")
    except ValueError:
        check("BPE korunur",True)
    else:
        raise ValueError("BPE yolu açıldı")
    check("Boş liste",counts([],"dar")["net"]==0)
    return passed
