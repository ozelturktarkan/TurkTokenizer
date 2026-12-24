"""Sentetik karşı örnekler. Kullanıcı başlatıcısı çalıştırır."""
from dataclasses import replace
from experiments.p546_ortak_baglam.baglam import Word,path
from .hazirla import require,pack,A1
from .kapi import Vote,Context,decide_slot
from .izler import materialize
from .olcum import group,section

def tests(cfg):
    passed=[]
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)
    check("Sabit aday motoru",all(m["a1"]==A1 for m in cfg["models"].values()))
    check("Ayrı kapılar",len({m["a2"] for m in cfg["models"].values()})==3)
    check("Dört grup ve 110",sum(cfg["groups"].values())==258)
    check("Panel",sum(cfg["panel"].values())==515)
    check("Yalnız kayıt",cfg["offline"] and not any(cfg[k] for k in ("training_applied",
          "threshold_search","calibration_applied","sealed_test_used","alternate_path_accepted")))
    def key(root,pos,*tags):
        return pack([root,pos,[[t,"-"] for t in tags],pos])
    adv=key("pek","ADV")
    adj=key("güzel","ADJ")
    noun=key("araba","NOUN")
    det=key("şu","DET")
    pron=key("şu","PRON")
    abl=key("yol","NOUN","CASE_ABL")
    def word(raw,k):
        return Word(raw,(path(k),))
    a=Vote(adv,(42,),"MORPH","P562_ACCEPT")
    b=replace(a,route="BPE",reason="P180_BPE")
    deny=replace(b,reason="P562_BELOW_THRESHOLD")
    base=Context("pek",(adv,),True,(),(word("güzel",adj),),None,path(adj),b,(a,deny))
    counts={"words":{"pek":{adv:4}},"paths":{adv:4}}
    empty={"words":{},"paths":{}}
    def test(c=base,mode="dar",freq=counts):
        return decide_slot(c,freq)[mode]
    check("Aynı yol",a.backs(b))
    check("Ayrı kimlik",not replace(a,ids=(43,)).backs(b))
    check("Ayrı anahtar",not replace(a,key=noun).backs(b))
    check("Ret kabul desteği vermez",not deny.backs(b))
    check("Derece zarfı",test()=="MORPH")
    check("Sağ baş yok",test(replace(base,right=(),next=None))=="BPE")
    check("Sağ ad",test(replace(base,right=(word("araba",noun),),next=path(noun)))=="BPE")
    check("Solda ayrılma",test(replace(base,left=(word("yoldan",abl),),prev=path(abl)))=="BPE")
    check("Eksik iz",test(replace(base,ready=False))=="BPE")
    check("Boş fiziksel yol",test(replace(base,base=replace(b,ids=())))=="BPE")
    check("Destek yok",test(replace(base,pair=(deny,deny)))=="BPE")
    check("Rakip kimlik",test(replace(base,pair=(a,replace(deny,ids=(76,)))))=="BPE")
    check("Veto geri açılmaz",test(replace(base,base=replace(b,reason="P181_PATH_VETO")))=="BPE")
    check("Kısa yazım",test(replace(base,raw="a",pair=(a,a)),"baglam")=="BPE")
    check("Büyük yazım",test(replace(base,raw="PEK",pair=(a,a)),"baglam")=="BPE")
    check("Sıklık yoksa dar",test(replace(base,pair=(a,a)),freq=empty)=="BPE")
    check("İki tanık ve bağlam",test(replace(base,pair=(a,a)),"baglam",empty)=="MORPH")
    check("Rakip baskın",test(replace(base,pair=(a,a)),"baglam",
          {"words":{"pek":{adv:1,adj:3}},"paths":{}})=="BPE")
    stay=replace(base,base=replace(a,reason="P181_PAIRED_ACCEPT"),pair=(deny,deny))
    check("İki ret yetmez",test(stay,"baglam")=="MORPH")
    alt=replace(deny,key=pron,ids=(18,))
    voter=replace(a,key=det,reason="P181_PAIRED_ACCEPT")
    missing=Context("şu",(det,pron),True,(),(),None,None,voter,(replace(deny,key=det),)*2)
    check("Başsız belirleyici",test(missing,"baglam")=="BPE")
    check("Dar belirleyici",test(missing)=="MORPH")
    check("İki ret gerekli",test(replace(missing,pair=(alt,replace(a,key=det))),"baglam")=="MORPH")
    check("Sabit engel ret sayılmaz",test(replace(missing,pair=(alt,replace(alt,reason="BOUNDARY"))),"baglam")=="MORPH")
    check("Açık ad başı",test(replace(missing,right=(word("araba",noun),),next=path(noun)),"baglam")=="MORPH")
    opposite=replace(missing,base=replace(voter,key=pron),right=(word("araba",noun),),
                     next=path(noun),pair=(replace(deny,key=det),alt))
    check("P546 seçiciyle birleşir",test(opposite)=="BPE")
    check("Öneri seçimi değiştirmez",decide_slot(opposite,empty)["shadow"]==det and opposite.base.key==pron)
    s=dict(chosen=adv,chosen_ids=[42],boundary=True,complete=True,keys=[adv],route="BPE",ids=[1,2],reason="P180_BPE")
    yes=dict(s,route="MORPH",ids=[42],reason="P562_ACCEPT")
    no=dict(s,reason="P562_BELOW_THRESHOLD")
    check("Kimlik aynen kaldı",materialize(yes,[no,no],"MORPH")==yes)
    check("Fiziksel kabul",materialize(s,[yes,no],"MORPH")["ids"]==[42])
    check("Eksiksiz BPE",materialize(yes,[no,no],"BPE")["ids"]==[1,2])
    def rejects(src,others,target):
        try:
            materialize(src,others,target)
        except ValueError:
            return True
        return False
    check("BPE dizisi farklı",rejects(yes,[no,dict(no,ids=[1])],"BPE"))
    check("Yabancı yol alamaz",rejects(s,[dict(yes,chosen=adj),no],"MORPH"))
    check("Sınır ihlali",rejects(dict(s,boundary=False),[yes,no],"MORPH"))
    check("Eksik arama",rejects(dict(s,complete=False),[yes,no],"MORPH"))
    def g(x,y,z,support="present"):
        return group(dict(states={k:dict(state=v) for k,v in zip(("P185","A","B"),(x,y,z))},a1=support))
    check("Fırsat",g("bpe","bpe","correct")=="opportunity")
    check("Eksik aday",g("bpe","wrong","wrong","absent")=="absent")
    check("Aday mevcut",g("bpe","wrong","bpe")=="present")
    check("Belirsiz",g("bpe","unknown","bpe")=="unknown")
    check("Yanlış ret hedefi",g("wrong","bpe","bpe")=="veto")
    check("Eski doğru hedef dışında",g("correct","bpe","bpe")=="")
    row=dict(subset="original",P185_state="correct",P185_ids=[42],dar_state="bpe",dar_ids=[1,2],
             shadow_hit=True,dar_same=False,dar_right_bpe=True)
    v=section([row],"dar")
    check("Öneri ve kabul ayrı",v["shadow"]==1 and v["same"]==0 and v["lost"]==1)
    check("Kayıp doğruda ret",v["correct_rejected"]==1 and not v["blocked"])
    return passed
