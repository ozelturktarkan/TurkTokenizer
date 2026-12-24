"""Başlatıcıdaki yapay denetimler. Kayıtlı etiketlere veya hedef adreslere erişmez."""
from dataclasses import replace
from .hazirla import pack,require
from .kural import Word,PAIR,OTHER,HEAD,describe,decision
from .olcum import label_review,counts

def tests(cfg):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def unit(raw,pos,tags=(),reason="sabit",veto=False):
        k=pack([raw,pos,[[t,"-"] for t in tags],pos])
        return Word(raw,k,(k,),True,"MORPH","BPE" if veto else "MORPH",reason)
    def pair(w,v,head):
        return (decision(w,(),(v,head)),decision(v,(w,),(head,)))
    def routes(items):
        return tuple(d["route"] for d in items)
    check("Kapsam",sum(cfg["groups"].values())==cfg["focus"]==27)
    check("Kontroller",cfg["groups"]=={"kayıp":9,"engel":10,"kontrol":8})
    check("Toplam",cfg["focus"]+cfg["outside"]==sum(cfg["words"].values())==28450)
    check("Koruma",(cfg["protected"],cfg["current"],cfg["historical"])==(22021,22012,489))
    check("Sabit modeller",not cfg["rescore"] and not cfg["alternative_emitted"])
    w=unit("uzun","ADJ",reason=PAIR,veto=True)
    v=replace(w,raw="Uzun")
    head=unit("anlattı","VERB",("TAM_PAST","AGR_3_SING"))
    amb=replace(head,keys=(head.key,unit("anla","VERB",("VOICE_CAUS","TAM_PAST","AGR_3_SING")).key))
    rejected=replace(head,route="BPE",before="BPE")
    noun=unit("bina","NOUN")
    name=unit("Kent","PROPN",("CASE_DAT",))
    check("Tek yüklem",describe(head)=="tek çekimli fiil")
    check("Çoklu çözüm",describe(amb)=="çok adaylı baş")
    check("Adaylık ve kabul ayrı",describe(rejected)=="baş kabul edilmemiş")
    check("Sınır",describe(None)=="sınır")
    check("İyelik yüklem olamaz",describe(unit("evim","NOUN",("POSS_1_SING",)))=="diğer tek baş")
    check("Kişi eksik",describe(unit("geldi","VERB",("TAM_PAST",)))!="tek çekimli fiil")
    check("Kip eksik",describe(unit("gel","VERB",("AGR_2_SING",)))!="tek çekimli fiil")
    check("Belirsiz özel ad",describe(replace(name,keys=(name.key,noun.key)))=="çok adaylı baş")
    check("Arama tamamlanmadı",describe(replace(head,ready=False))=="baş kabul edilmemiş")
    check("Aday sırası",describe(replace(amb,keys=tuple(reversed(amb.keys))))==describe(amb))
    check("Ortak sağ baş",all(d["head_key"]==head.key for d in pair(v,w,head)))
    check("İki ret korunuyor",routes(pair(v,w,head))==("BPE","BPE"))
    check("İki kabul geri geliyor",routes(pair(v,w,amb))==("MORPH","MORPH"))
    check("Reddedilen yüklem",routes(pair(w,w,rejected))==("MORPH","MORPH"))
    check("Tek yanlı ret açılmaz",decision(w,(),(replace(v,route="MORPH"),amb))["route"]=="BPE")
    check("Önceki ret açılmaz",decision(replace(w,before="BPE"),(),(v,amb))["route"]=="BPE")
    check("Ortak koşul gerekir",decision(w,(),(replace(v,reason=OTHER),amb))["route"]=="BPE")
    check("Üçlü ilk",decision(w,(),(w,w,amb))["route"]=="BPE")
    check("Üçlü orta",decision(w,(w,),(w,amb))["route"]=="BPE")
    check("Üçlü son",decision(w,(w,w),(amb,))["route"]=="BPE")
    check("Eş yok",decision(w,(),(noun,))["route"]=="BPE")
    check("Sıfat dışı",decision(w,(),(replace(v,key=noun.key,keys=noun.keys),amb))["route"]=="BPE")
    control=replace(w,reason=OTHER,route="MORPH")
    check("İki kontrol değişmez",routes(pair(control,control,amb))==("MORPH","MORPH"))
    check("Kontrol başı",all(d["head"]==amb.raw for d in pair(control,control,amb)))
    part=unit("duran","NOUN",reason=HEAD,veto=True)
    left=unit("hazır","ADJ")
    def choose(h):
        return decision(part,(left,),(h,))["route"]
    check("Özel adda daralt",choose(name)=="MORPH")
    check("Yalın ad",choose(unit("Deniz","PROPN"))=="BPE")
    check("Cins adı",choose(noun)=="BPE")
    check("Bağlaç",choose(unit("ve","CONJ"))=="BPE")
    check("Baş kabul edilmemiş",choose(replace(name,route="BPE"))=="BPE")
    check("Karışık baş",choose(replace(name,keys=(name.key,noun.key)))=="BPE")
    check("Sol parça yok",decision(part,(),(name,))["route"]=="BPE")
    check("Diğer ret korunur",decision(replace(part,reason="başka"),(left,),(name,))["route"]=="BPE")
    check("Özel ad önceki reddi açmaz",decision(replace(part,before="BPE"),(left,),(name,))["route"]=="BPE")
    check("Sabit kabul",decision(noun,(),())["route"]=="MORPH")
    ref=dict(prior_reason=PAIR,pattern="uzun uzun",panel="DEV",address="DEV/1/1",reference=w.key,contrast=False)
    same=dict(ref,address="DEV/1/2")
    info=label_review([ref,same])
    check("Cümle tekil",info[0]["sentences"]==1 and info[0]["positions"]==2)
    check("İki aynı etiket",not info[0]["different"] and not ref["contrast"])
    another=dict(ref,address="P225/2/1",panel="P225",reference=unit("uzun","ADV").key)
    info=label_review([ref,same,another])
    check("Olası etiket farkı",info[0]["different"] and same["contrast"] and another["contrast"])
    check("Etiket değişmez",ref["reference"]==w.key and ref["reference"]!=another["reference"])
    check("Başka aile",not label_review([dict(ref,prior_reason="başka")]))
    ex=dict(p566_state="correct",p566_ids="[1]",p567_state="bpe",p567_ids="[2]",p567_route="BPE",
            p567_root="",p568_state="correct",p568_ids="[1]",p568_route="MORPH",p568_root="",
            previous="stable",subset="")
    check("Eski doğru",counts([ex],"p568")["retained"]==1 and counts([ex],"p568")["same567"]==0)
    check("Yanlış yeniden kabul",counts([dict(ex,p566_state="wrong",p568_state="wrong")],"p568")["reopened"]==1)
    check("Farklı kimlik",counts([dict(ex,p568_ids="[3]")],"p568")["retained"]==0)
    return passed
