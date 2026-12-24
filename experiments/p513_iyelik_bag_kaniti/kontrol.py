"""Yalnız kullanıcı koşusunda çalışan yapay kontroller."""
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.kisi import paired
from experiments.p511_bulunma_iyelik.olcum import status
from .bag import SECOND,THIRD,GEN,ACC,DAT,ABL,paired_case,signal,combine
from .olcum import suffix_info
from .hazirla import require


def tests():
    names=[]
    def check(name,ok):
        require(ok and name not in names,name)
        names.append(name)
    def make(*seq,pos="NOUN",end=None,root="örnek"):
        return key([root,pos,[(m,"-") for m in seq],end or pos])
    def verb(*seq,end="VERB"):
        return make(*seq,pos="VERB",end=end)
    def forms(case):
        return [make(p,case) for p in (SECOND,THIRD)]
    def pair(case):
        return paired(forms(case))
    gen=make(GEN)
    ambiguous=[gen,make(SECOND)]
    demo=ambiguous+[make(GEN,pos="PRON",root="bu")]
    adv=make(pos="ADV")
    prep=make(pos="ADP")
    conj=make(pos="CONJ")
    v=verb("TAM_PAST","AGR_1_PLUR")
    imp=verb("TAM_IMP","AGR_3_SING")
    adj=verb("PART_AN",end="ADJ")
    vn=verb("VN_MA",THIRD,end="NOUN")
    conv=verb("CONV_ARAK",end="ADV")
    dat=make(DAT)
    plural=make("NUMBER_PL",ACC)
    ins=make(THIRD,"CASE_INS")
    def ask(case=ACC,left=None,one=None,two=None,w="ara",z="son",prefix="",name="sol",
            extra=(),pairs=None):
        words=([prefix] if prefix else [])+[name,"hedef",w,z]
        i=len(words)-3
        lex={name:ambiguous if left is None else left,"hedef":forms(case)+list(extra),
             w:one or [],z:two or []}
        return signal(words,i,pair(case) if pairs is None else pairs,lex)
    def hit(*args,**kw):
        return ask(*args,**kw)["signal"]==THIRD
    check("Aynı kişi çifti",paired_case(pair(ACC))==ACC)
    check("Çift yok",not paired_case([]))
    check("Farklı hâl",not paired_case([(make(SECOND,DAT),make(THIRD,ACC))]))
    check("Farklı baş",not paired_case([(make(SECOND,DAT),make(THIRD,DAT,root="diğer"))]))
    check("Çoklu zincir",not paired_case(pair(ACC)+pair(DAT)))
    check("Yanlış sıra",not paired_case([(make(ACC,SECOND),make(ACC,THIRD))]))
    check("Farklı son tür",not paired_case([(make(SECOND,ACC),make(THIRD,ACC,end="ADJ"))]))
    check("Kişi çifti gerekli",not hit(ACC,demo,[v],pairs=[]))
    check("Özgün ad yolu gerekli",not hit(ACC,demo,[v],pairs=pair(DAT)))
    check("İşaret zamiri ve yüklem",hit(ACC,demo,[v]))
    check("Üçüncü kişi buyruğu",hit(ACC,demo,[imp]))
    check("İkinci kişi buyruğu",not hit(ACC,demo,[verb("TAM_IMP","AGR_2_SING")]))
    check("Ara bağlaç",hit(ACC,demo,[conj],[v],w="de"))
    check("Bağlaç okuması yok",not hit(ACC,demo,[make()],[v],w="de"))
    check("İşaret zamiri yok",not hit(ACC,ambiguous,[imp]))
    check("Zamir nesne dışı",not hit(DAT,demo,[v]))
    check("Kişi zamiri korunur",not hit(ACC,demo,[v],name="senin"))
    check("Uzak zamir",not hit(ACC,demo,[v],prefix="bizim"))
    check("İlgeç rakibi",not hit(ACC,demo+[prep],[v]))
    check("Yalın ad rakibi",not hit(ACC,demo+[make()],[v]))
    check("Yalın iyelik",not hit(ACC,[make(SECOND)],[v]))
    check("İlgi eksik",not hit(ACC,[],[v]))
    check("Zarf hedefi",not hit(ACC,demo,[v],extra=[adv]))
    check("Hedef cümle başında",not signal(["tek"],0,pair(ACC),{})["signal"])
    check("İlgi ve sonraki iyelik",hit(GEN,ambiguous,[conj],[ins],w="da"))
    check("İyelik kişisi değişti",not hit(GEN,ambiguous,[conj],[make(SECOND,"CASE_INS")],w="da"))
    check("Eş hâlli sıra",hit(ACC,ambiguous,[],[make(THIRD,ACC)],w=","))
    check("Farklı hâlli sıra",not hit(ACC,ambiguous,[],[make(THIRD,DAT)],w=","))
    check("Sırada eylem rakibi",not hit(ACC,ambiguous,[],[make(THIRD,ACC),v],w=","))
    check("Virgülden sonra iyelikli fiilimsi",not hit(ACC,ambiguous,[],[vn],w=","))
    check("Eşli bağlaç",hit(ACC,ambiguous,[],[conj],w=",",z="ne",prefix="ne"))
    check("Tek bağlaç",not hit(ACC,ambiguous,[],[conj],w=",",z="ne"))
    check("Noktalı sınır",not hit(ACC,ambiguous,[],[make(THIRD,ACC)],w="."))
    check("Parantez",not hit(ACC,demo,[v],w="("))
    check("Yönelme ve ilgeç",hit(DAT,ambiguous,[prep],[v]))
    check("İlgeç yüklemsiz",not hit(DAT,ambiguous,[prep]))
    check("Belirtme ve zarf-fiil",hit(ACC,ambiguous,[dat],[conv]))
    check("Yönelme yok",not hit(ACC,ambiguous,[make()],[conv]))
    check("Ayrılma ve sıfat-fiil",hit(ABL,ambiguous,[adj],[plural]))
    check("Çoğul ipucu eksik",not hit(ABL,ambiguous,[adj],[make()]))
    check("Sağdaki fiilimsi",not hit(ACC,demo,[vn,v]))
    check("İkinci fiilimsi",not hit(DAT,ambiguous,[prep],[v,vn]))
    check("Komşu eksik",not hit(ACC,demo,[],[v]))
    check("Bağlaç sonrası eksik",not hit(ACC,demo,[conj],[],w="de"))
    cue=ask(ACC,demo,[v])
    old=dict(person="",proximity=THIRD,adverb=False,attachment="ertelendi",offset=0,right="")
    check("Ek ipucu",combine(old,cue)["person"]==THIRD)
    check("Eski ikinci kişi korunur",combine(dict(old,person=SECOND),cue)["person"]==SECOND)
    check("İpucu çatışması",combine(dict(old,person=SECOND),cue)["conflict"])
    check("Eski üçüncü kişi",combine(dict(old,person=THIRD),cue)["source"]=="P512")
    check("Yakınlık yok",not combine(dict(old,proximity=""),cue)["person"])
    check("Eski zarf",not combine(dict(old,adverb=True),cue)["person"])
    check("Sağ bağ rakibi",not combine(dict(old,right="belirsiz"),cue)["person"])
    check("Uzak başı koru",not combine(dict(old,offset=2),cue)["person"])
    check("Önceki fiilimsi",not combine(dict(old,attachment="ilerideki fiilimsi"),cue)["person"])
    check("Ek ipucu yok",not combine(old,ask())["person"])
    src=make("A_NESS",THIRD,ACC,pos="ADJ",end="NOUN",root="bir")
    other=make("N_NESS_PLACE",THIRD,ACC,root="iki")
    view=make(THIRD,ACC,root="üç")
    f=dict(keys=[src,other],edges=[(other,view)])
    record=suffix_info(src,THIRD,f)
    check("Aynı son iki olay",record["same_suffix"])
    check("Ayrı türetme",not record["direct_path"])
    check("Aday mevcut",record["source_present"])
    check("Bağ üretme",status(THIRD,[])=="dayanak yok")
    check("Kişi farkı",not suffix_info(src,SECOND,f)["same_suffix"])
    check("Hâl farkı",not suffix_info(make(THIRD,DAT),THIRD,f)["same_suffix"])
    check("Son tür farkı",not suffix_info(make(THIRD,ACC,end="ADJ"),THIRD,f)["same_suffix"])
    check("Doğrudan yol",suffix_info(other,THIRD,f)["direct_path"])
    check("Aday listesi sabit",f["keys"]==[src,other] and not old["person"])
    return names
