"""Yalnız kullanıcı koşusundaki sentetik karşılaştırmalar."""
import json
from copy import deepcopy
from .bag import CONV,COP,family,project,signature
from .hazirla import require


def tests():
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def k(tag,root="bak",pos="VERB",events=("TAM_AOR",),boundary="ADV",end="ADV"):
        return json.dumps([root,pos,[[t,"-"] for t in events]+[[tag,boundary]],end],ensure_ascii=False)
    def path(tag,lex="L1",tail=None):
        rid=tail or tag
        return dict(parts=[dict(kind="ROOT",surface="bak",key=lex),dict(kind="AFFIX",surface="ar",key="aor"),
                           dict(kind="AFFIX",surface="ken",record_id=rid,morpheme_id=tag)],
                    registry_analysis=dict(lexeme_id=lex,record_ids=["R1",rid],morpheme_ids=["TAM_AOR",tag]))
    a,b=k(CONV),k(COP)
    def cache(x=a,y=b):
        return dict(complete=True,paths={x:[path(CONV)],y:[path(COP)]})
    def apply(keys,c,mode="verb"):
        return project("bakarken",keys,c)["modes"][mode]
    def untouched(keys,c):
        return all(v==keys for v in project("bakarken",keys,c)["modes"].values())

    check("Fiil çifti",apply([a,b],cache())==[a])
    check("Ters tercih",apply([a,b],cache(),"reverse")==[b])
    check("İki dal",apply([a,b],cache(),"both")==[a])
    check("Önceki küme",apply([a,b],cache(),"base")==[a,b])
    check("Yol sırası",apply([b,a],cache())==[a])
    check("Tek fiil",untouched([b],cache()))
    check("Boş öneri",untouched([],None))
    check("Eksik arama",untouched([a,b],dict(cache(),complete=False)))
    check("Önbellek yok",untouched([a,b],None))
    c=cache()
    del c["paths"][a]
    check("Fiziksel yol yok",untouched([a,b],c))
    c=cache()
    c["paths"][b]=[path(COP,lex="L2")]
    check("Ayrı sözlük kaydı",untouched([a,b],c))
    c["paths"][b].append(path(COP))
    check("Kısmi kesişim yeterli değil",untouched([a,b],c))
    c=cache()
    c["paths"][b][0]["registry_analysis"]["record_ids"][0]="R2"
    check("Önceki ek kaydı farklı",untouched([a,b],c))
    c=cache()
    c["paths"][b][0]["registry_analysis"]["morpheme_ids"][0]="TAM_PAST"
    check("Önceki morfem farklı",untouched([a,b],c))
    c=cache()
    c["paths"][a][0]["parts"][0]["key"]="başka"
    check("Kök anahtarı farklı",untouched([a,b],c))
    c=cache()
    c["paths"][a][0]["parts"][-1]["surface"]="iken"
    check("Yazım bozuk",untouched([a,b],c))
    c=cache()
    c["paths"][a][0]["parts"][-1]["record_id"]="yok"
    check("Kayıt zinciri bozuk",untouched([a,b],c))
    c=cache()
    c["paths"][a][0]["parts"][-1]["morpheme_id"]=COP
    check("Son morfem farklı",untouched([a,b],c))
    c=cache()
    c["paths"][a][0]["parts"]=[]
    check("Boş parça",untouched([a,b],c))
    c=cache()
    c["paths"][b]=[path(COP,tail=CONV)]
    check("Ortak son kayıt numarası",apply([a,b],c)==[a])
    check("Farklı son kayıt numarası",signature(path(COP),"bakarken",COP)==signature(path(CONV),"bakarken",CONV))
    check("Gövde farkı",untouched([a,k(COP,"bakıl")],cache()))
    check("Ek sınırı farklı",family(k(CONV,boundary="-")) is None)
    check("Son tür farklı",family(k(COP,end="VERB")) is None)
    check("Kip farklı",family(k(CONV,events=("TAM_PAST",))) is None)
    check("Olumsuzluk eklenmiş",family(k(CONV,events=("POLARITY_NEG","TAM_AOR"))) is None)
    check("Ad kökünde geniş zaman",family(k(COP,pos="NOUN")) is None)
    check("Yalın fiil",family(k(CONV,events=())) is None)
    check("Başka zarf-fiil",family(k("CONV_IP")) is None)
    n,m=[k(t,"ev","NOUN",()) for t in (CONV,COP)]
    check("Ad ana kolda korunur",apply([n,m],cache(n,m))==[n,m])
    check("Ad karşılaştırması",apply([n,m],cache(n,m),"both")==[m])
    check("Ad ters fiil kolunda korunur",apply([n,m],cache(n,m),"reverse")==[n,m])
    check("Durum iyelik ve bulunma",family(k(COP,"yaş","NOUN",("POSS_3_SING","CASE_LOC")))[0][0]=="durum")
    check("Sıfat",family(k(CONV,"iyi","ADJ",()))[0][0]=="durum")
    proper=k(CONV,"Ev","PROPN",())
    check("Eşsiz özel ad kalır",apply([proper,n,m],cache(n,m),"both")==[proper,m])
    x,y=[k(t,"ba","VERB",("VOICE_CAUS","TAM_AOR")) for t in (CONV,COP)]
    c=cache()
    c["paths"].update(cache(x,y)["paths"])
    orig=deepcopy(c)
    check("İki gövde korunur",apply([x,b,y,a],c)==[x,a])
    check("Çatı eşleşmesi şart",untouched([x,b],c))
    check("Gövde rakibi silinmez",apply([a,x,b],c)==[a,x])
    check("Önbellek salt okunur",orig==c)
    check("Kök türü karışmaz",untouched([n,k(COP,"ev","ADJ",())],cache(n,m)))
    check("Desteksiz iki aday",untouched([k("COP_PAST"),k("TAM_PAST")],None))
    check("Ad ve fiil kümeleri ayrı",family(n)[0]!=family(a)[0])
    return passed
