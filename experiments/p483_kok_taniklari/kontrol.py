"""Yalnız kullanıcı koşusu için karşıt örnekler."""
import json
from .hazirla import require
from .bag import direct, member, check_use, decide, subject_frame
from .tanik import keys_for, select


def tests():
    passed = []
    def check(label,condition):
        require(condition and label not in passed,label)
        passed.append(label)
    def key(root,pos,*steps,end=None):
        return json.dumps([root,pos,[[s,"-"] for s in steps],end or pos],ensure_ascii=False)
    def word(text,*keys,group=0):
        return dict(raw=text,word=bool(keys),complete=True,group=group,keys=list(keys))
    noun = key("genç","NOUN")
    adj = key("genç","ADJ")
    gen = key("genç","NOUN","CASE_GEN")
    poss = key("genç","NOUN","NUMBER_PL","POSS_3_SING")
    derived = key("genç","ADJ","ZERO_NOUN","CASE_GEN",end="NOUN")
    abstract = key("genç","NOUN","NESS","POSS_3_SING")
    check("Doğrudan ad",direct(noun,"genç"))
    check("İlgi",member([gen],"genç","gen")==gen)
    check("İyelik",member([poss],"genç","heads")==poss)
    check("Başka kök",not direct(gen,"iş"))
    check("Türetilmiş ad",not member([abstract],"genç","heads"))
    check("Adlaşmış sıfat",not member([derived],"genç","gen"))
    check("İyelik ilgi yerine geçmez",not member([poss],"genç","gen"))
    check("İlgi iyelik yerine geçmez",not member([gen],"genç","heads"))
    edge = dict(i=0,j=1,ek="hypothesis",gen=["genç"],heads=["ses"])
    def owner(cols,e=edge):
        return check_use(("gencin","sesi"),[e],[cols,[]],"genç","NOUN")[2]
    check("Doğrudan tamlayan",owner([derived,gen])==gen)
    check("Tek türemiş rakip",not owner([derived]))
    check("Belirsiz kök",not owner([gen],dict(edge,gen=["genç","geç"])))
    check("Ertelenen bağ",not owner([gen],dict(edge,ek="defer")))
    det = key("bir","DET")
    head = key("yazar","NOUN")
    conv = key("yaz","VERB","CONV_MADAN",end="ADV")
    def attr(words,columns):
        return check_use(words,[],columns,"genç","ADJ")[2]
    phrase = ("genç","bir","yazar")
    columns = [[noun,adj],[det],[head]]
    check("Sıfat belirleyici ad",attr(phrase,columns)==head)
    check("Derece ve baş",attr(("en","genç","yazar"),[[],[adj],[head]])==head)
    check("Sıfat anahtarı yok",not attr(phrase,[[noun],[det],[head]]))
    check("Baş yok",not attr(phrase[:2],columns[:2]))
    check("İki belirleyici",not attr(("bir",)+phrase,[[det]]+columns))
    check("Zarf-fiil engeli",not attr(("daha","genç","yazmadan"),[[],[adj],[conv,head]]))
    check("Kişi yüklemi ad başı değil",not attr(("çok","genç","geldi"),[[],[adj],[key("gel","VERB","TAM_PAST")]]))
    check("Belirleyici eksik",not attr(phrase,[[adj],[],[head]]))
    check("Derece tek başına yetersiz",not attr(("daha","genç"),[[],[adj]]))
    check("Önbellek boş",not keys_for("x",{}))
    check("Eksik arama",not keys_for("x",{"x":dict(search_complete=False,candidate_keys=[gen])}))
    records = [(sid,d,(txt,),0,0,k,"neden") for sid,d,txt,k in
               (("a1","a","bir",gen),("b1","b","iki",gen),("c1","c","üç",None),
                ("c2","c","dört",gen),("c3","c","beş",gen),("d1","d","dört",gen),("e1","e","altı",gen))]
    kept,all_docs,checks = select(records,"a",("iki",),["c1","e1"])
    check("Eski tanık elemesi",kept==["e1"])
    check("Aynı belge ve aynı cümle",all_docs==["c2","e1"])
    check("Geçersiz tanık kaydı",len(checks)==3 and not checks[0]["valid"])
    n = key("genç","NOUN","COP_WHILE",end="ADV")
    a = key("genç","ADJ","COP_WHILE",end="ADV")
    base = dict(branch="K12.2",case="kök türü",note="",proposal=[],old=[n,a],full=[n,a])
    names = {"NOUN":["s1","s2"],"ADJ":[]}
    adjectives = {"ADJ":["s1","s2"],"NOUN":[]}
    def proof(x,y):
        return dict(root="genç",filtered=x,expanded=y,other_nouns={})
    def pick(x,y):
        return decide([word("gençken",n,a)],0,base,proof(x,y))
    check("Ad daralması",pick(names,names)["shape"]==[n])
    check("Sıfat daralması",pick(adjectives,adjectives)["full"]==[a])
    check("Ayrı aşama",pick(adjectives,adjectives)["shape"]==[n,a])
    check("Karşı tanık",pick(names,dict(names,ADJ=["s3"]))["full"]==[n,a])
    check("Tür değişimi",pick(adjectives,names)["full"]==[n,a])
    check("Tek belge",pick(dict(names,NOUN=["s1"]),names)["full"]==[n,a])
    check("Tekil koruma",decide([word("gençken",n)],0,dict(base,full=[n]),{})["full"]==[n])
    me = word("Ben",key("ben","PRON"))
    plain = key("genç","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")
    other = key("genç","ADJ","COP_PRESENT","AGR_1_SING",end="VERB")
    alt = key("iş","NOUN","CASE_DAT","COP_PRESENT","AGR_1_SING",end="VERB")
    seq = [me,word("X",plain,other,alt),word(".")]
    p = dict(base,branch="K09.2",old=[plain,other,alt],full=[plain,alt])
    proof0 = proof(names,names)
    check("Yalın ad önerisi",decide(seq,1,p,proof0)["hint"]==[plain])
    check("Yönelme korunur",decide(seq,1,p,proof0)["full"]==[plain,alt])
    check("Diğer kök de destekli",not decide(seq,1,p,dict(proof0,other_nouns={"iş":["s3"]}))["hint"])
    check("Öbek sınırı",not subject_frame([dict(me,group=2)]+seq[1:],1))
    check("Süren öbek",not subject_frame(seq[:2]+[word("ve")],1))
    check("Kip önerisini koru",decide([word("x",n,a)],0,dict(base,case="emir",proposal=[a]),{})["proposal"]==[a])
    check("Emir adayı olmayan yan iz",not decide([word("x",n,a)],0,dict(base,case="emir"),{})["case"])
    try:
        decide([word("x",n)],0,base,{})
    except ValueError:
        refused = True
    else:
        refused = False
    check("Aday dışında yol",refused)
    return passed
