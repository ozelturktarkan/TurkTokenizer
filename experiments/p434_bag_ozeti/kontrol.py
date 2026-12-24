"""Küçük yapay yapılar. Öğrenme veya etiket değişimi içermez."""
import json
from .hazirla import require
from .kanit import branch, index, identity, anchors, stats


def tests():
    checks = []
    def test(name,ok):
        require(ok,name)
        checks.append(name)
    def fails(name,fn):
        try:
            fn()
        except ValueError:
            test(name,True)
            return
        raise ValueError(name)
    sample = dict(sid="a",document="a",signature="s",addresses=["a/0","a/1"],
                  i=0,j=1,slot=[2,3],applied=False)
    identity(sample,sample.copy())
    test("Adres ve söz birimi sırası ayrımı",stats([sample,sample])["unique"]==1)
    fails("Yinelenen anahtar",lambda:index([sample,sample]))
    for key,val in [("slot",[0,1]),("signature","t"),("document","b"),("addresses",["a/1","a/0"]),("applied",True)]:
        fails("Uyuşmazlık "+key,lambda:identity(sample,dict(sample,**{key:val})))
    for review in ("quantifier","outer_case"):
        test(review,branch("modifier",True,review,{},{})==review)
    test("Uygun değil",branch("unlinked",False,"outside",{},{})=="outside")
    for flag in (False,True):
        test("Yüzey "+str(flag),branch("unresolved",flag,"not_flagged",{},{})==("weak" if flag else "no_rival"))
        test("Adıl "+str(flag),branch("pronoun",True,"rival",{"LOCAL":flag},{})==
             ("verb_alt" if flag else "pronoun_open"))
    for name in ("LOCAL","LATER","OWNER_ALT","modifier_open"):
        flags = {k:k==name for k in ("LOCAL","LATER","OWNER_ALT")}
        test(name,branch("modifier",True,"rival",{},flags)==name.lower())
    fails("Çelişkili uyarı",lambda:branch("modifier",True,"rival",{},dict(flags,LOCAL=True,LATER=True)))
    def path(t):
        return json.dumps(["x","VERB",[[t,"-"]],"VERB"])
    verbs = dict(j=1,sites=[dict(flags=dict(LOCAL=True),distance=1,matches=[["a",path("VN_MA")]])])
    site = dict(raw="X",index=3,kept=[path("TAM_IMP")])
    test("İyelikli eylem adı ardından emir adayı",anchors(verbs,[site])[0]["vn_imp"])
    test("Komşu olmayan emir adayı",not anchors(verbs,[dict(site,index=4)])[0]["vn_imp"])
    test("Emir dışı çekim",not anchors(verbs,[dict(site,kept=[path("TAM_COND")])])[0]["vn_imp"])
    test("Tutulmayan iz",anchors(verbs,[dict(site,kept=[])])==[])
    return checks
