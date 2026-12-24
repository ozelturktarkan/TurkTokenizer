"""Kuralları veri adresi kullanmadan karşıt örneklerle sına."""
import json
from .kural import proposal,Cue,ARMS
from .hazirla import require

def tests():
    done=[]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def pick(a,b,left,right):
        return proposal(a,b,(a,b),left,right)[0]
    a=key("yol","NOUN","POSS_3_SING")
    b=key("yol","NOUN","CASE_ACC")
    det=Cue("bir",key("bir","DET"))
    def verbal(*tags):
        return Cue("görme",key("gör","VERB",*tags,end="NOUN"))
    check("kişi ve yönelme",pick(a,b,[det],[verbal("VN_MA","POSS_2_SING","CASE_DAT")])==ARMS)
    check("araç hâlinde koru",pick(a,b,[det],[verbal("VN_MA","POSS_3_SING","CASE_INS")])==("dar",))
    check("belirleyici yok",not pick(a,b,[],[verbal("VN_MA","POSS_2_SING","CASE_DAT")]))
    check("yanlış kişi",pick(a,b,[det],[verbal("VN_MA","POSS_3_SING","CASE_DAT")])==("dar",))
    check("tamlayan",not pick(a,b,[det,Cue("evin",key("ev","NOUN","CASE_GEN"))],[verbal("VN_MA","POSS_2_SING","CASE_DAT")]))
    check("edilgen",not pick(a,b,[det],[verbal("VOICE_PASS","VN_MA","POSS_2_SING","CASE_DAT")]))
    check("ters yön",not pick(b,a,[det],[verbal("VN_MA","POSS_2_SING","CASE_DAT")]))
    check("eksik aday",not proposal(a,b,[a],[],[])[0])
    check("aynı aday",not proposal(a,a,[a],[],[])[0])
    d=key("şu","DET")
    p=key("şu","PRON")
    noun=Cue("ev",key("ev","NOUN"))
    check("soru",pick(d,p,[],[Cue("ne"),noun])==("ortak",))
    check("açık baş",not pick(d,p,[],[noun]))
    check("sınır",not pick(d,p,[],[Cue(":")]))
    check("iyelik ve açıklama",pick(d,p,[Cue("yolu",a)],[Cue(":")])==("ortak",))
    adp=key("ile","ADP")
    conj=key("ile","CONJ")
    check("paralel",pick(adp,conj,[noun],[noun,Cue("arasında")])==("ortak",))
    check("aralık yok",not pick(adp,conj,[noun],[noun]))
    check("bağlam yok",not pick(adp,conj,[],[]))
    return done
