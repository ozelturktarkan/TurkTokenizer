"""Yapay denetimleri yalnız kullanıcı koşusu başlatır."""
import json
from .bag import REASONS, MODES, GROUPS, echo, decide_group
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
    base=key("yaz","VERB","PART_FUT",end="ADJ")
    finite=key("yaz","VERB","TAM_FUT","AGR_3_SING")
    other=key("yazacak","NOUN")
    adj=key("yaz","VERB","PART_FUT",third,end="ADJ")
    nom=key("yaz","VERB","PART_FUT",third,end="NOUN")
    plur="POSS_3_PLUR"
    padj=key("yaz","VERB","PART_FUT",plur,end="ADJ")
    pnom=key("yaz","VERB","PART_FUT",plur,end="NOUN")
    expanded=key("yaz","VERB","PART_FUT","NUMBER_PL",plur,end="NOUN")
    able=key("yaz","VERB","ABILITY","PART_FUT",third,end="ADJ")
    able_n=key("yaz","VERB","ABILITY","PART_FUT",third,end="NOUN")
    obj=noun("mektubu","mektup","CASE_ACC")
    gen=noun("çocuğun","çocuk","CASE_GEN")
    header=noun("Gazete","gazete")
    first=noun("Çocuk","çocuk")
    name=u("Can",key("Can","PROPN"))
    name2=u("Kaya",key("Kaya","PROPN"))
    verb=u("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    head=noun("kitap","kitap")
    content=noun("haberi","haber",third)
    form=noun("şeklinde","şekil",third,"CASE_LOC")
    shape=noun("şekilde","şekil","CASE_LOC")
    limit=u("kadar",key("kadar","ADP"))
    size=u("kolay",key("kolay","ADJ"))
    state_n=noun("duruma","durum","CASE_DAT")
    time=noun("zamanı","zaman",third)
    owned=noun("suyu","su",third)
    pl=noun("eşyaları","eşya","NUMBER_PL",third)
    stop=u(".")
    conj=u("ve",key("ve","CONJ"))
    def decision(code,*right,left=(),v=base,now=None,fs=(finite,),ns=(),others=(),allowed=(),reverse=False):
        keys=[v,*fs,*ns,*others]
        seq=[*left,u("yazacak",*(keys[::-1] if reverse else keys)),*right]
        return decide_group(seq,len(left),code,[v],[now or v],list(allowed),
                            dict(finite=list(fs),nominal=list(ns),other=list(others)))
    def plain(*right,**kw):
        return decision("yalın",*right,**kw)
    def owned_path(*right,**kw):
        return decision("sağ baş",*right,v=adj,fs=(),ns=(nom,),**kw)
    def how(*right,**kw):
        return decision("zaman ve tarz",*right,**kw)
    def word(*right,**kw):
        return decision("sözlük ve diğer",*right,now=other,others=(other,),**kw)
    def repeat(**kw):
        return plain(header,first,obj,u("yazacak",base),name,left=(first,obj),**kw)

    check("Dört grup",len(REASONS)==4 and set(GROUPS.values())==set(REASONS))
    check("Beş koşul",len(set(MODES))==5 and MODES[0]=="ek30")
    check("Başlık tekrarı",all(repeat()[m]==[finite] for m in MODES[1:]))
    check("İzinli yol",repeat(allowed=[finite])["ek31"]==[finite])
    check("İzin kısıtı",all(repeat(allowed=[base])[m]==[base] for m in MODES[1:]))
    check("Engelin kaydı",repeat(allowed=[base])["rule31"]["blocked"])
    check("Tekrarda aday sırası",repeat()==repeat(reverse=True))
    check("Tekrar olmadan büyük harf",plain(header)["sinir31"]==[base])
    check("Gevşek büyük harf",plain(header)["rakip31"]==[finite])
    check("Yetersiz uzunluk",plain(header,first,u("yazacak",base),left=[first])["sinir31"]==[base])
    check("Eksik rakip",repeat(fs=())["ek31"]==[base])
    mismatch=key("gel","VERB","TAM_FUT","AGR_3_SING")
    passive=key("yaz","VERB","VOICE_PASS","TAM_FUT","AGR_3_SING")
    check("Kök tutarlılığı",repeat(fs=(mismatch,))["ek31"]==[base])
    check("Çatı tutarlılığı",repeat(fs=(passive,))["ek31"]==[base])
    check("Aynı aday bir kez",repeat(fs=(finite,finite))["ek31"]==[finite])
    check("Kişi tutarlılığı",repeat(fs=(key("yaz","VERB","TAM_FUT","AGR_1_SING"),))["ek31"]==[base])
    check("Başlık sonrası ad dizisi",plain(name,name2,verb)["ek31"]==[finite])
    check("Ad dizisinde dar yol",plain(name,name2,verb)["dar31"]==[base])
    check("Ad dizisinde tamlayan",plain(name,name2,verb,left=[gen])["ek31"]==[base])
    check("Tek ad yetmez",plain(name,verb)["ek31"]==[base])
    check("Ad dizisi yargısız",plain(name,name2)["ek31"]==[base])
    check("Özel ad sınırı",plain(name,stop,name2,verb)["ek31"]==[base])
    check("Sözlük rakibi",plain(pl,others=(other,))["ek31"]==[other])
    check("Nesne önceliği",plain(pl,others=(other,),left=[obj])["ek31"]==[base])
    split=u("eşyaları",key("eşya","NOUN","NUMBER_PL"),key("eşya","NOUN",third))
    check("Tek yolda iyelik ve çokluk",plain(split,others=(other,))["ek31"]==[base])
    check("İçerik ve yargı",owned_path(content,verb,left=[obj])["dar31"]==[nom])
    check("İçerik ve tamlayan",owned_path(content,verb,left=[gen])["ek31"]==[nom])
    check("Sınırda içerik kuralı yok",owned_path(content,verb,left=[gen])["sinir31"]==[adj])
    check("Uzak yüklem yok",owned_path(content,left=[gen])["dar31"]==[adj])
    check("Ek içerik",owned_path(content,left=[gen])["ek31"]==[nom])
    check("Sol kanıt yok",owned_path(content,verb)["ek31"]==[adj])
    check("Başka iyelikli ad",owned_path(owned,verb,left=[gen])["ek31"]==[adj])
    check("İyelik yok",owned_path(noun("haber","haber"),verb,left=[gen])["ek31"]==[adj])
    check("Noktalama engeli",owned_path(content,stop,verb,left=[obj])["dar31"]==[adj])
    check("Bağlaç engeli",owned_path(content,conj,verb,left=[obj])["dar31"]==[adj])
    check("Grup engeli",owned_path(content,dict(verb,group=2),left=[obj])["dar31"]==[adj])
    check("Kopuk bağlantı",owned_path(dict(content,joined=False),verb,left=[obj])["ek31"]==[adj])
    check("Sol bağlantı sınırı",owned_path(content,verb,left=[gen,stop])["ek31"]==[adj])
    check("Kişili aktarım",owned_path(form,left=[gen])["dar31"]==[nom])
    check("Aktarımda tamlayan eksik",owned_path(form)["ek31"]==[adj])
    check("İyelikli biçim ve tarz",owned_path(shape,left=[gen])["dar31"]==[adj])
    check("Sıradan ad başı",owned_path(head)["ek31"]==[adj])
    check("Adlaşma maliyeti",owned_path(head)["rakip31"]==[nom])
    check("Kısıtlı adlaşma",owned_path(head,allowed=[adj])["rakip31"]==[adj])
    check("Kadar ve yeterlik",decision("sağ baş",limit,size,v=able,ns=(able_n,))["ek31"]==[able_n])
    check("Gövde eki uyuşmazlığı",decision("sağ baş",limit,size,v=able,ns=(nom,))["ek31"]==[able])
    check("Yeterlik eksik",owned_path(limit,size)["ek31"]==[adj])
    check("Durum değişimi",how(state_n,verb)["ek31"]==[finite])
    check("Dar koşul durum",how(state_n,verb)["dar31"]==[base])
    check("Yüklemsiz durum",how(state_n)["ek31"]==[base])
    check("Başka yüklem",how(state_n,u("gitti",key("git","VERB","TAM_PAST","AGR_3_SING")))["ek31"]==[base])
    check("Tarz koruması",how(shape,verb)["ek31"]==[base])
    check("Tarz karşılaştırması",how(shape,verb)["rakip31"]==[finite])
    check("Sözlük adı korundu",word(owned)["ek31"]==[other])
    check("Rakip çekim",word(owned)["rakip31"]==[finite])
    check("Zaman ve nesne",word(time,verb,left=[obj])["ek31"]==[base])
    check("Nesne yok",word(time,verb)["ek31"]==[other])
    check("Çoğul rekabeti",decision("sözlük ve diğer",head,v=padj,now=pnom,ns=(pnom,expanded))["rakip31"]==[expanded])
    check("Eksik çoğul",decision("sözlük ve diğer",head,v=padj,now=pnom,ns=(pnom,))["rakip31"]==[pnom])
    check("Grup dışı",rejected(lambda:decision("x",head)))
    check("Havuz dışı",rejected(lambda:plain(head,now=other)))
    check("Geçersiz sıfat-fiil",rejected(lambda:plain(head,v=finite)))
    tokens=["5","okul","açılacak","Ajans","5","okul","açılacak","Bugün"]
    sent=[u(w if not w.isdecimal() else "") for w in tokens]
    check("Sayılı başlık",echo(sent,2,tokens).get("span")==3)
    check("İkinci başlık",echo(sent,6,tokens).get("offset")==-4)
    check("Kısa tekrar",not echo(sent,2))
    check("Sayı farkı",not echo(sent,2,["4",*tokens[1:]]))
    check("Ayrı tırnak",echo(sent[:5]+[u("'"),sent[5],u("'")]+sent[6:],2,
          tokens[:5]+["'",tokens[5],"'"]+tokens[6:]).get("span")==3)
    check("Boş bağlam",not echo([head],0))
    check("Noktalama arası",not echo(sent[:4]+[stop]+sent[4:],2,tokens[:4]+["."]+tokens[4:]))
    def row(a,g):
        r=dict(address=a,raw="yazacak",context="[yazacak] şekilde",prior_reason="",gold=g,head_link="",
               review_topic="",code31="zaman ve tarz",facts31="{}")
        for m in MODES:
            r[m]=json.dumps([base])
            r[m+"_state"]="doğru" if base==g else "yanlış"
        return r
    x,y=row("a",base),row("b",finite)
    mixed=classify([x,y])
    check("Tek başına çelişki yok",not classify([x]))
    check("İki okuma",len(mixed)==2 and all("karışık" in t["issues"] for t in mixed))
    check("İşaretler örtüşebilir",sum(t["n"] for t in counts(mixed))==3)
    check("Ayrı sağ sözcük",len(classify([x,dict(y,context="[yazacak] kadar")]))==1)
    check("Kök eksiği işaretlenmez",not classify([dict(y,ek30_state="ölçülemedi",gold="")]))
    check("Kaynağa müdahale yok",x==row("a",base) and y==row("b",finite))
    ref=dict(status="multiple",gold_key=base,selector="match")
    check("Net geri kazanım",transition([finite],[base],ref)["fixed"]==1)
    check("Yeni kayıp",transition([base],[finite],ref)["lost"]==1)
    check("Başka yanlış",transition([finite],[other],ref)["wrong_again"]==1)
    check("Ölçüm dışı",state([base],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Boş seçici",cell(None)=="None")
    return passed
