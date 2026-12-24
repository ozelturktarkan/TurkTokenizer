"""Yapay denetimleri yalnız kullanıcı koşusu başlatır."""
import json
from .bag import REASONS, MODES, GROUPS, pair_index, decision, evaluate_sentence
from .kaynak import classify, counts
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
    def rejected(call):
        try:
            call()
        except ValueError:
            return True
        return False

    third="POSS_3_SING"
    bare=key("yaz","VERB","PART_FUT",end="ADJ")
    fin=key("yaz","VERB","TAM_FUT","AGR_3_SING")
    adj=key("yaz","VERB","PART_FUT",third,end="ADJ")
    nom=key("yaz","VERB","PART_FUT",third,end="NOUN")
    owner=noun("yazarın","yazar","CASE_GEN")
    who=u("kim",key("kim","PRON"))
    shape=noun("şeklinde","şekil",third,"CASE_LOC")
    meaning=noun("anlamına","anlam",third,"CASE_DAT")
    head=noun("yazı","yazı")
    passive=u("açıklandı",key("açıkla","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING"))
    verb=u("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    det=u("bir",key("bir","DET"))
    adjword=u("yeni",key("yeni","ADJ"))
    poss=noun("Kitapları","kitap","NUMBER_PL",third)
    imp=u("gel",key("gel","VERB","TAM_IMP","AGR_2_SING"))
    stop=u(".")
    conj=u("ve",key("ve","CONJ"))
    def make(i,group="aktarım",prior=adj,now=nom,offset=0):
        label=next(name for name,code in GROUPS.items() if code==group)
        echo=dict(offset=offset,words=["bunu","kim","yazacak"]) if offset else {}
        return dict(i=i,raw="yazacak" if group=="başlık" else "yazacağı",
            ek30=[prior],ek31=[now],dar26=[prior],allowed=[],facts31=dict(echo=echo),
            rule31=dict(reason=label,selected=True))
    def sample(*right,left=(owner,),group="aktarım",allowed=(),prior=adj,now=nom,reverse=False,offset=0):
        r=make(len(left),group,prior,now,offset)
        r["allowed"]=list(allowed)
        keys=[prior,now]
        seq=[*left,u(r["raw"],*(keys[::-1] if reverse else keys)),*right]
        return decision(seq,r,{r["i"]:r})
    def headline(*right,**kw):
        return sample(*right,group="başlık",prior=bare,now=fin,**kw)
    def pair():
        first=make(2,"başlık",bare,fin,5)
        second=make(7,"başlık",bare,fin,-5)
        first["ek30"]=first["ek31"]
        seq=[head,who,u("yazacak",bare,fin),head,head,head,who,u("yazacak",bare,fin),poss]
        return seq,first,second
    check("Beş koşul",len(MODES)==len(set(MODES))==5 and MODES[0]=="ek31")
    check("Altı gerekçe",len(GROUPS)==6 and set(GROUPS.values())==set(REASONS))
    check("Bulunma ve edilgen",sample(shape,passive)["dar32"]==[adj])
    check("Yönelme ve yüklem",sample(meaning,verb)["ek32"]==[adj])
    check("Yönelme ve dar koşul",sample(meaning,verb)["dar32"]==[nom])
    check("Yönelme ve yerel koşul",sample(meaning,verb)["yerel32"]==[adj])
    check("Kapalı koşul",sample(head)["kapali32"]==[adj])
    check("Aday sırası",sample(meaning,verb)==sample(meaning,verb,reverse=True))
    check("İzinli çift",sample(shape,passive,allowed=(adj,nom))["ek32"]==[adj])
    check("İzin dışı yol",rejected(lambda:sample(meaning,verb,allowed=(nom,))))
    check("Kök farkı",rejected(lambda:sample(shape,passive,now=key("bak","VERB","PART_FUT",third,end="NOUN"))))
    check("Kişi farkı",rejected(lambda:sample(shape,passive,now=key("yaz","VERB","PART_FUT","POSS_1_SING",end="NOUN"))))
    check("Çatı farkı",rejected(lambda:sample(head,group="başlık",prior=bare,now=key("yaz","VERB","VOICE_PASS","TAM_FUT","AGR_3_SING"))))
    check("Tek yol",rejected(lambda:sample(head,now=adj)))
    check("Fiil yolu",rejected(lambda:sample(head,prior=fin)))
    check("Yanlış hedef türü",rejected(lambda:sample(head,now=fin)))
    check("Tamlayansız",sample(shape,passive,left=())["ek32"]==[nom])
    check("Tamlayan uzakta",sample(meaning,verb,left=(owner,head,head,head,head))["ek32"]==[nom])
    check("Tamlayan pencerede",sample(meaning,verb,left=(owner,head,head,head))["ek32"]==[adj])
    check("Sol sınır",sample(shape,passive,left=(owner,stop))["ek32"]==[nom])
    check("Belirleyici arada",sample(shape,det,head,verb)["ek32"]==[nom])
    check("Niteleyici arada",sample(meaning,adjword,head,verb)["ek32"]==[nom])
    check("Ad arada",sample(shape,head,passive)["dar32"]==[nom])
    check("Yüklem yok",sample(shape)["ek32"]==[nom])
    check("Emir rakibi",sample(meaning,imp)["ek32"]==[nom])
    check("Bağlaç",sample(shape,conj,passive)["ek32"]==[nom])
    check("Noktalama",sample(meaning,stop,verb)["ek32"]==[nom])
    check("Kopuk komşu",sample(shape,dict(passive,joined=False))["ek32"]==[nom])
    check("Öbek sınırı",sample(meaning,dict(verb,group=2))["ek32"]==[nom])
    check("İyelik eksik",sample(noun("şekilde","şekil","CASE_LOC"),passive)["ek32"]==[nom])
    check("Dış hâl eksik",sample(noun("anlamı","anlam",third),verb)["ek32"]==[nom])
    check("Farklı ad",sample(noun("evine","ev",third,"CASE_DAT"),verb)["ek32"]==[nom])
    split=u("şeklinde",key("şekil","NOUN",third),key("şekil","NOUN","CASE_LOC"))
    check("Adaylar birleşmez",sample(split,passive)["ek32"]==[nom])
    mixed=u("geldi",*verb["keys"],key("gel","VERB","VOICE_PASS","PART_FUT",end="ADJ"))
    check("Edilgenlik aynı yolda",sample(shape,mixed)["dar32"]==[nom])
    check("Kişi ekli derece",sample(shape,passive,group="derece")["ek32"]==[nom])
    check("Durum değişimi",sample(meaning,verb,group="durum",prior=bare,now=fin)["ek32"]==[fin])
    check("Başlıkta büyük harf yetmez",headline(noun("Kitap","kitap"),offset=5)["yerel32"]==[fin])
    check("Tekrarsız başlık",headline(poss)["yerel32"]==[fin])
    check("Yerel baş",headline(poss,offset=5)["yerel32"]==[bare])
    check("Tekrar doğrulanmadı",headline(poss,offset=5)["ek32"]==[bare])
    check("Büyük harf yok",headline(dict(poss,raw="kitapları"),offset=5)["ek32"]==[fin])
    check("Soru yüklemi",headline(poss,left=[who],offset=5)["ek32"]==[fin])
    check("Yerelde soru koruması yok",headline(poss,left=[who],offset=5)["yerel32"]==[bare])
    split=u("Kitapları",key("kitap","NOUN","NUMBER_PL"),key("kitap","NOUN",third))
    check("Çoğul ve iyelik tek yolda",headline(split,offset=5)["yerel32"]==[fin])
    seq,x,y=pair()
    peers={2:x,7:y}
    check("Karşılıklı başlık",pair_index(x,peers)==7 and pair_index(y,peers)==2)
    check("Eksik karşılık",pair_index(x,{2:x}) is None)
    check("Yazım uyuşmazlığı",pair_index(x,{7:dict(y,raw="okuyacak")}) is None)
    check("Tek yön",pair_index(x,{7:dict(y,facts31={})}) is None)
    check("Farklı tekrar",pair_index(x,{7:dict(y,facts31=dict(echo=dict(offset=-5,words=["bunu","o","yazacak"])))}) is None)
    check("Sabit ilk soru",evaluate_sentence(seq,[x,y])==1 and all(x[m]==[fin] for m in MODES))
    check("Yerel ayrışma",y["yerel32"]==[bare] and y["ek32"]==[fin])
    check("Ters kayıt sırası",evaluate_sentence(seq,[y,x])==1 and y["ek32"]==x["ek32"])
    seq[6]=head
    check("Eş yargı tek başına",decision(seq,y,peers)["ek32"]==[fin])
    check("Yol havuzu eksik",rejected(lambda:decision([*seq[:7],u("yazacak",fin),poss],y,peers)))
    check("Eski kural yok",rejected(lambda:decision(seq,dict(y,rule31={}),peers)))
    def entry(record,ref):
        row=dict(address="c/"+str(record["i"]),raw=record["raw"],context="bağlam",gold=ref,
                 prior_reason="",reason="",code32="başlık",facts32=json.dumps(record.get("facts32",{})))
        for m in ("ek30",*MODES):
            row[m]=json.dumps(record[m])
            row[m+"_state"]="doğru" if record[m]==[ref] else "yanlış"
        return row
    a,b=entry(x,fin),entry(y,bare)
    flags=classify([a,b],{})
    check("Farklı etiketler",len(flags)==2 and all("tekrar" in r["issues"] for r in flags))
    check("Yerel ayrım",sum("ayrışma" in r["issues"] for r in flags)==1)
    check("Örtüşme",sum(r["n"] for r in counts(flags))==3)
    check("Aynı etiket",not any("tekrar" in r["issues"] for r in classify([a,entry(y,fin)],{})))
    check("Önceki işaret",classify([a],{"c/2":{"issues":"eski"}})[0]["prior_issues"]=="eski")
    check("Etiket korunur",a["gold"]==fin and b["gold"]==bare)
    check("Kök eksiği",not classify([dict(a,ek31_state="ölçülemedi")],{"c/2":{"issues":"eski"}}))
    ref=dict(status="multiple",gold_key=bare,selector="match")
    check("Geri kazanım",transition([fin],[bare],ref)["fixed"]==1)
    check("Kayıp",transition([bare],[fin],ref)["lost"]==1)
    check("Ölçüm dışı",state([fin],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Boş seçici değeri",cell(None)=="None")
    return passed
