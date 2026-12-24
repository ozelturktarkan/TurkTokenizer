"""Kullanıcının BASLAT.cmd koşusundaki yapay karşılaştırmalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p462_ettirgen_ilgec.bag import causative as before
from .bag import FLAGS, inspect, finite_keys
from .paylasilan import causative, sentence
from .hazirla import require


def tests():
    passed = []
    rules = Rules()

    def check(name, ok):
        require(ok and name not in passed, name)
        passed.append(name)

    def key(root, kind, *tags, end=None):
        return json.dumps([root,kind,[[v,"-"] for v in tags],end or kind],ensure_ascii=False)
    def word(raw, kind, *tags, end=None):
        return raw,[key(raw,kind,*tags,end=end)]
    def units(seq, bad=None, jump=None):
        return [dict(raw=s,keys=keys,address=f"U/{j}",group=int(j==jump),word=bool(keys),
                     complete=bool(keys) and j!=bad) for j,(s,keys) in enumerate(seq)]
    def local(seq, i=2, deny=(), **kwargs):
        return inspect(units(seq,**kwargs),i,set(rules.controls)|{f"U/{j}" for j in deny},rules)
    def active(seq, i=2, **kwargs):
        q = local(seq,i,**kwargs)
        return bool(q and q["branch"])
    def cause(v):
        return causative(units([v])[0])
    def common(seq):
        return sentence(units(seq),set(rules.controls),rules)["U/1"]["shared"]

    aor, agr, cond, evid = "TAM_AOR","AGR_3_SING","COP_COND","TAM_EVID"
    ca, ab, neg = "VOICE_CAUS","ABILITY","POLARITY_NEG"
    adv, other = word("tekrar","ADV"),word("hemen","ADV")
    abl = word("yeni","ADJ","ZERO_NOUN","CASE_ABL",end="NOUN")
    amb = ("yeniden",abl[1]+[key("yeniden","ADV")])
    conj, ve = word("veya","CONJ"),word("ve","CONJ")
    first, second = word("kal","VERB",aor,agr),word("git","VERB",aor,agr)
    noun = word("iş","NOUN")
    comma = (",",[])
    sub = word("al","VERB","CONV_MADAN",end="ADV")
    right = [first,conj,adv,second]
    q = local(right)
    check("Sağdaki yerel baş", q and q["head"]=="U/3" and q["side"]=="sağ" and q["peer"]=="U/0")
    check("İki işaret", q["signals"]==list(FLAGS) and q["branch"]=="K18.1" and not q["applied"])
    check("İlk çekimli baş", q["first"]["position"]==q["head"] and not q["first"]["crossed"])
    check("Sol baş", local([adv,first,ve,second],0)["side"]=="sol")
    check("Başka zarf", active([first,ve,other,second]))
    check("Zarf ve ayrılma", local([first,ve,amb,second])["adverb_keys"]==amb[1][1:])
    check("Yalnız ayrılma", not active([first,ve,abl,second]))
    check("Zarf koruması", not active(right,deny=[2]))
    check("Karşı baş koruması", not active(right,deny=[0]))
    check("Bağlaç koruması", not active(right,deny=[1]))
    check("Yerel baş koruması", not active(right,deny=[3]))
    check("Eksik yol", not active(right,bad=3))
    check("Grup geçişi", not active(right,jump=1))
    check("Bağlaç adayı yok", not active([first,word("veya","NOUN"),adv,second]))
    check("Karşıda ad", not active([noun,ve,adv,second]))
    check("İki yerel fiil", local(right+[first])["reason"]=="yerel_bas_sayisi")
    check("İkinci bağlaç", not active(right+[conj,first]))
    check("Bir zarf aralığı", active([first,ve,adv,other,second]))
    check("Nesne aralığı", not active([first,ve,adv,noun,second]))
    check("Zarf-fiil sınırı", not active([first,ve,adv,sub,second]))
    check("Virgül sınırı", not active([first,ve,adv,comma,second]))
    check("Virgülden sonra uzak baş", active(right+[comma,first]))
    check("Sınırın ötesindeki ilk fiil", local([adv,ve,first],0)["first"]["crossed"]
          and not active([adv,ve,first],0))
    check("Geçmiş ve geniş zaman", not active([first,ve,adv,word("git","VERB","TAM_PAST",agr)]))
    check("Kişi uyuşmazlığı", not active([first,ve,adv,word("git","VERB",aor,"AGR_1_PLUR")]))
    check("Koşullu ek fiil", active([first,ve,adv,word("git","VERB",aor,cond,agr)]))
    check("Koşul kipi ayrı", not active([first,ve,adv,word("git","VERB","TAM_COND",agr)]))
    check("Ad ek fiili", not active([first,ve,adv,word("grup","NOUN","NUMBER_PL",cond,agr,end="VERB")]))
    check("Sıfat-fiil ve ek fiil", not active([first,ve,adv,word("git","VERB","PART_AOR",cond,agr)]))
    check("İki aday tek baş", len(local([first,ve,adv,("ikili",first[1]+second[1])])["finite_keys"])==2)
    ev = word("gel","VERB",evid,agr)
    alt = word("gel","VERB","PART_MIS",end="ADJ")
    unrelated = word("gül","VERB","PART_MIS",end="ADJ")
    mixed = ("gelmiş",ev[1]+alt[1]+unrelated[1])
    peer = word("dön","VERB",evid,cond,agr)
    seq = [sub,adv,mixed,conj,peer,comma]
    left = local(seq,1)
    check("Sıfat-fiil kanıtı", left["participle_keys"]==alt[1] and left["finite_keys"]==ev[1])
    check("Sol yan cümle sınırı", left["boundaries"][0]["kind"]=="zarf_fiil" and left["head"]=="U/2")
    check("Salt sıfat-fiil", not active([adv,alt,ve,peer],0))
    check("Koşul yokken ek yol yok", not local([adv,mixed,ve,ev],0)["participle_keys"])
    check("Sağda sıfat-fiil eklenmez", not local([peer,ve,adv,mixed])["participle_keys"])
    check("Tek başı zorlamama", not active([adv,ev,ev,ve,peer],0))
    check("Eksik çekim", not finite_keys(units([word("gel","VERB",aor)])[0]))

    negative = word("değiş","VERB",ca,ab,neg,aor,agr)
    positive = word("değiş","VERB",ca,ab,aor,agr)
    passive = word("değiş","VERB",ca,"VOICE_PASS",neg,aor,agr)
    participle = word("değiş","VERB",ca,ab,neg,"PART_AOR",end="ADJ")
    check("Önceki olumsuzluk açığı", not before(units([negative])[0]) and cause(negative)==negative[1])
    check("Olumlu yol korunur", cause(positive)==before(units([positive])[0])==positive[1])
    check("Yeterliksiz olumsuz", bool(cause(word("yürü","VERB",ca,neg,aor,agr))))
    check("Önceki sahte etiket", not cause(word("gel","VERB",ca,ab,"NEG",aor,agr)))
    check("Yanlış sıra", not cause(word("gel","VERB",ca,neg,ab,aor,agr)))
    check("Çift olumsuzluk", not cause(word("gel","VERB",ca,neg,neg,aor,agr)))
    check("Çatısız olumsuz", not cause(word("git","VERB",ab,neg,aor,agr)))
    check("Edilgen olumsuz", not cause(passive))
    check("Olumsuz sıfat-fiil", not cause(participle))
    check("Yolları karıştırma", not cause(("çift",participle[1]+second[1])))
    check("Karışık çekim", cause(("çift",negative[1]+participle[1]))==negative[1])
    obj = word("başlık","NOUN","CASE_ACC")
    obj2 = word("metin","NOUN","CASE_ACC")
    paired = common([obj,ve,obj2,negative])
    check("Olumsuz ortak nesneler", paired and paired["branch"]=="K18.2" and paired["head_keys"]==negative[1])
    check("Olumlu ortak nesneler", common([obj,ve,obj2,positive])["head_keys"]==positive[1])
    check("İki fiili ortak ad sayma", not common([negative,ve,negative]))
    check("Olumsuz yerel bağ", active([negative,ve,adv,negative]))
    check("Olumsuz eylemler ayrı", not common([negative,ve,adv,negative]))
    check("İki adda tek ilgeç varsayma", not common([obj,ve,obj2,word("için","ADP")]))
    return passed
