"""Yalnız BASLAT.cmd koşusunda işletilen örnekler."""
from .bag import group,chain,narrow,family,parts,tags,effect,overlap
from .hazirla import require


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    key='["ev","NOUN",[["NUMBER_PL","-"]],"NOUN"]'
    sh=parts(key)
    labels={tags(sh)}
    base=dict(surface="new",comparable=True,reference=dict(lemma=True,typed=True,path=False),
              lexicon="typed",pool=dict(lemma=False),positive=dict(shape=True,lemma=False),inflected=True,pos="NOUN")
    novel=dict(base,reference=dict(lemma=False,typed=False,path=False))
    check("Olay sırası",tags(sh)==("NUMBER_PL",))
    check("Kök çıkarılır",parts(key.replace("ev","oda"))==sh)
    check("Başlangıç türü",parts(key.replace("NOUN","ADJ"))!=sh)
    check("Yalın",chain(("NOUN",(),"NOUN"),labels,False)=="yalin")
    check("Yeni zincir",chain(sh,set(),False)=="zincir_yeni")
    check("Yeni desen",chain(sh,labels,False)=="desen_yeni")
    check("Aynı desen",chain(sh,labels,True)=="desen_bilinen")
    check("Kapsam dışı",group(dict(comparable=False),None)=="disarida")
    check("Görülmüş yüzey",group(dict(base,surface="folded"),sh)=="bilinen")
    check("Yeni çekim",group(base,sh)=="yeni_cekim")
    check("Eski yol",group(dict(base,reference=dict(base["reference"],path=True)),sh)=="ayni_yol")
    check("Yeni tür",group(dict(base,reference=dict(lemma=True,typed=False)),sh)=="yeni_tur")
    check("Türetim ayrı",group(base,("VERB",(("VN_MA","NOUN"),),"NOUN"))=="diger_yeni_yol")
    check("Yeni kök sözlükte",group(novel,sh)=="yeni_kok_sozluk")
    check("Yalnız başka tür",group(dict(novel,lexicon="other_pos"),sh)=="yeni_kok_baska_tur")
    check("Sözlük dışı",group(dict(novel,lexicon="missing"),sh)=="yeni_kok_yok")
    check("Kaynakta kök",family(base)=="kaynak")
    check("Olumlu örnekte kök",family(dict(novel,positive=dict(lemma=True),pool=dict(lemma=True)))=="hedef")
    check("Adayda kök",family(dict(novel,pool=dict(lemma=True)))=="yalniz_aday")
    check("Dar grup",narrow(novel))
    check("Özel ad",not narrow(dict(novel,pos="PROPN")))
    check("Önceki aday",not narrow(dict(novel,pool=dict(lemma=True))))
    check("Hedefte desen yok",not narrow(dict(novel,positive=dict(shape=False,lemma=False))))
    old=dict(status="multiple",gold_key=key,selector="match")
    def test(ix,ref=old):
        return effect(ref,dict(paths=ix,conflict=False),[key,"x"])
    check("Aynı öneri",test([0])==[1,True,"koru"])
    check("Eski doğru bozulur",test([1])[2]=="boz")
    check("Eski hata düzelir",test([0],dict(old,selector="different"))[2]=="duzelt")
    check("Yanlış sürer",test([1],dict(old,selector="different"))[2]=="yanlis")
    check("Çoklu destek",test([0,1])==[2,True,"yok"])
    check("Öneri yok",test([])==[0,False,"yok"])
    check("Aday eksik",test([1],dict(old,status="root_gap",selector="absent"))==[1,False,"yok"])
    check("Eski karar yok",test([0],dict(old,selector=None))[2]=="yok")
    check("Çelişki",effect(old,dict(paths=[],conflict=True),[])==[-1,False,"ertele"])
    a=dict(document="d",signature="s",old="o",folded="f",role="fit",group=1)
    b=dict(a,document="e",role="ranker_fit",group=0)
    check("Ayrı belge ortak içerik",overlap([a,b])["fit+ranker_fit"]==dict(document=[],signature=["s"],old=["o"],folded=["f"]))
    check("Dışlanan rol",not overlap([a,dict(b,group=-1)]))
    return passed
