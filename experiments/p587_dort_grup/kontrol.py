"""Kullanıcı başlattığında P586 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p586_ne_ve_kalip.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, decide, support, resolve, PL, P3, DAT, ABL, LOC


def tests():
    done = ["P586 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    def item(k,n,paths=None):
        return dict(key=k,paths=[[k]] if paths is None else paths,local=n,hint=n,
                    local_reason="yerel",hint_reason="ek")

    def pick(scores,arm="yerel",lock=""):
        d = resolve(scores,1,lock,arm)
        require(d==resolve(scores[::-1],1,lock,arm),"Aday sırası")
        return d

    a,b,c = item(1,0),item(2,2),item(3,1)
    check("Tekil güçlü",pick([a,b])["ids"]==[2])
    check("Ek ipucunda güçlü",pick([a,b],"ipucu")["ids"]==[2])
    check("Destek eşit",not pick([a,b,item(3,2)])["arms"])
    check("Çoklu rakip",not pick([a,b,c])["arms"])
    check("Daha güçlü rakip",pick([a,b,c],"ipucu")["alt"]==2)
    check("Eski seçim",not pick([item(1,2),c],"ipucu")["arms"])
    check("Önceki kilit",not pick([a,b],lock="kilit")["arms"])
    check("Aynı dizi",pick([a,item(2,2,[[1]])])["mode"]=="ortak dizi")
    check("Çoklu yol",not pick([a,item(2,2,[[2],[3]])],"ipucu")["arms"])
    check("Boş yol",not pick([a,item(2,2,[])])["arms"])
    check("Boş kimlik",not pick([a,item(2,2,[[]])])["arms"])
    check("Tek aday",not pick([a])["arms"])
    check("Zayıf ipucu",not pick([a,c])["arms"] and pick([a,c],"ipucu")["ids"]==[3])
    check("Rakiple ortak",not pick([a,b,item(3,0,[[2]])])["arms"])

    ama = w("ama","CONJ")
    said = w("dedi","VERB","TAM_PAST","AGR_3_SING")
    adv = w("ne","ADV")
    pron = w("ne","PRON")
    noun = w("masa","NOUN")
    rel = w("alaka","NOUN")
    ken = w("geçerken","VERB","TAM_AOR","CONV_KEN",end="ADV")
    left,right = [ama,said],[rel,noun,ken]
    def level(q,L,R):
        return support(q,[q],L,R)[0]

    check("Tepki kalıbı",level(adv,left,right)==2)
    check("Bağlaç yok",not level(adv,[said],right))
    check("Zarf-fiil eksik",not level(adv,left,[rel,noun]))
    check("Yalnız soru",not level(adv,left,[noun,Word("?")]))
    check("Ne kadar korunur",not level(adv,left,[w("kadar","ADP"),noun,ken]))
    check("Ne de korunur",not level(adv,left,[w("de","CONJ"),noun,ken]))
    check("Aynı biçimde zamir",not level(pron,left,right))
    pool = dict(key=pron.key,protected=False,why="kanıt zayıf",choices=[
        dict(key=pron.key,paths=[[1]],grade=0),dict(key=adv.key,paths=[[2]],grade=0)])
    def vote(L,extra,previous=False,why=None):
        p = dict(pool,why=why) if why else pool
        return decide(pron,p,L,right,extra,right,previous)["decisions"]
    check("İki kolda ortak kanıt",all(v["ids"]==[2] for v in vote(left,left).values()))
    hint = vote([ama,Word("dedi")],left)
    check("Yalnız aday desteği",not hint["yerel"]["arms"] and hint["ipucu"]["ids"]==[2])
    check("Eski kazanımı koru",not vote(left,left,True)["ipucu"]["arms"])
    check("İkileme kilidi",not vote(left,left,why="bitişik ikileme ayrı kontrol")["yerel"]["arms"])
    num = w("bir","NUM")
    loc = w("evde","NOUN",LOC)
    unit = w("kere","NOUN")
    check("Sayı birimi",level(num,[loc],[unit,said])==2)
    check("Birim yok",not level(num,[loc],[noun,said]))
    check("Yüklem yok",not level(num,[loc],[unit]))
    pl = w("ürünler","NOUN",PL)
    det = w("bu","DET")
    from_w = w("ilden","NOUN",ABL,root="il")
    to_w = w("ile","NOUN",DAT,root="il")
    check("Tekrarlı hâl",level(pl,[det],[from_w,to_w,said])==2)
    check("Farklı kök",not level(pl,[det],[from_w,w("eve","NOUN",DAT),said]))
    ile = w("ile","CONJ")
    between = w("arasında","NOUN",P3,LOC)
    check("İki uçlu aralık",level(ile,[noun],[noun,between])==2)
    check("Tek taraflı ilişki",not level(ile,[noun],[between]))
    return done
