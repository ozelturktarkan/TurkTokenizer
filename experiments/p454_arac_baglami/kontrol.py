"""Kullanıcının başlattığı koşuda bağımsız yapay örneklerle sözleşme denetimi."""
import json
from .hazirla import require
from .bag import anchors,evaluate,MODES,PRIMARY


def tests():
    passed=[]
    def check(label,condition):
        require(condition and label not in passed,label)
        passed.append(label)

    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[tag,"-"] for tag in tags],end or pos],separators=(",",":"))
    def word(raw,root=None,pos="NOUN",*tags,end=None):
        return raw,[key(root or raw.lower(),pos,*tags,end=end)]
    def punct(raw):
        return raw,[]
    title=word("Arşiv","arşiv")
    machine=key("tara","VERB","V_AGENT","POSS_3_SING",end="NOUN")
    adj=("Yeni",[key("yeni","ADJ"),key("yeni","PROPN")])
    ordinary=word("Belge","belge")
    comma=punct(",")
    tech=word("sistemin","sistem","NOUN","CASE_GEN")
    human=word("öğretmen")
    cause=word("başlatın","başla","VERB","VOICE_CAUS","TAM_IMP","AGR_2_PLUR")
    passive=word("açılır","aç","VERB","VOICE_PASS","TAM_AOR","AGR_3_SING")
    state=word("etkinleştirilmişse","etkin","ADJ","A_BECOME","VOICE_CAUS","VOICE_PASS",
               "TAM_EVID","COP_COND","AGR_3_SING",end="VERB")
    transition=word("etkinleştirildiğinde","etkin","ADJ","A_BECOME","VOICE_CAUS","VOICE_PASS",
                    "PART_DIK","POSS_3_SING","CASE_LOC",end="NOUN")

    def example(before=(title,),after=(),*,acc=False,positive=False,valid=True,blocked=False):
        path=key("tara","VERB","V_AGENT","POSS_3_SING","CASE_ACC",end="NOUN") if acc else machine
        raw="Tarayıcısını" if acc else "Tarayıcısı"
        ready=key("tarayıcı","NOUN","POSS_3_SING",end="NOUN")
        head=(raw,[path,ready] if valid else [ready])
        units=[]
        text=""
        i=len(before)
        for j,(piece,keys) in enumerate([*before,head,*after]):
            if j:
                text+=" "
            units.append(dict(address=f"Y/{j}",raw=piece,keys=keys,complete=bool(keys),word=bool(keys),
                              group=0,start=len(text),end=len(text)+len(piece)))
            text+=piece
        active=[path] if valid else []
        t=dict(position=units[i]["address"],kept=head[1],span=[0,units[i]["start"]+len("Tarayıcısı")],
               starts=[u["start"] for u in units[:i]],reason="kisi_rakibi" if blocked else "deneme",
               parts=[dict(key=path,outer=["CASE_ACC"] if acc else [])] if valid else [],
               modes=dict(ad=active,baglam=active if positive else []),
               cues=[dict(kind="teknik")] if positive else [])
        return text,units,i,t

    def sample(bank=(),**options):
        return evaluate(*example(**options),bank)
    def anchor(sentence,name="arşiv tarayıcısı",inside=(),words=2):
        return dict(pos="tanık/"+sentence,sentence=sentence,name=name,inside=set(inside),
                    words=words,roots={"tara"})
    bank=[anchor("bir"),anchor("iki")]
    def active(row):
        return bool(row["modes"][PRIMARY])

    check("Başlangıçta ertele",not active(sample()))
    check("Ettirgen çoğul emir",sample(acc=True,after=(cause,))["step"]=="eylem")
    check("Belirtmesiz emir",not active(sample(after=(cause,))))
    check("Çatısız emir",not active(sample(acc=True,after=(word("başlayın","başla","VERB","TAM_IMP","AGR_2_PLUR"),))))
    check("Koşullu edilgen",sample(after=(state,))["step"]=="eylem")
    check("Edilgen fiilimsi",sample(after=(transition,))["step"]=="eylem")
    check("Dış hâl uyuşmazlığı",not active(sample(acc=True,after=(state,))))
    check("Yalnız pasif yetmez",not active(sample(after=(passive,))))
    inner=word("Sistemi","sistem","NOUN","POSS_3_SING")
    check("İç iyelik ve pasif",active(sample(before=(ordinary,inner,title),after=(passive,))))
    check("İyelik yoksa uzunluk yetmez",not active(sample(before=(ordinary,title),after=(passive,))))
    check("Komşu kişi",not active(sample(bank,after=(human,))))
    check("Unvan",not active(sample(bank,after=(word("Hanım","hanım","PROPN"),))))
    check("Eski kişi engeli",not active(sample(bank,blocked=True)))
    check("Hazır köke türetim eklenmez",not active(sample(bank,valid=False,after=(state,))))
    check("Yalnız tek tanık",not active(sample(bank[:1])))
    check("Cümle tekrarı",not active(sample([bank[0],bank[0]])))
    check("Başka metinler",sample(bank)["step"]=="tekrar")
    check("Aynı cümle elenir",not active(sample([bank[0],anchor("arşiv tarayıcısı")])))
    check("Ayrı köke aktarım yok",not active(sample([bank[0],dict(bank[1],roots={"oku"})])))
    check("Virgül ve teknik ad",sample(bank,after=(comma,tech))["step"]=="virgul")
    check("Tanıksız virgül",not active(sample(after=(comma,tech))))
    check("Virgülden sonra ayrı ad",not active(sample(bank,after=(comma,ordinary,tech))))
    check("Virgülden sonra kişi",not active(sample(bank,after=(comma,human,tech))))
    check("Virgülden sonra başka özne",not active(sample(bank,after=(comma,word("ben"),tech))))
    check("Virgülden sonra bağlaç",not active(sample(bank,after=(comma,word("ve"),tech))))
    check("İkinci ayraç",not active(sample(bank,after=(comma,comma,tech))))
    check("Pencere sınırı",not active(sample(bank,after=(comma,word("bu"),word("çok"),word("iyi"),tech))))
    check("Yeni yargı",not active(sample(bank,after=(comma,passive,tech))))
    short=sample(bank,before=(adj,title),positive=True)
    check("Bağımsız kısa ad",short["span"]==[len("Yeni "),short["previous"][1]])
    check("Mevcut öneri korunur",all(short["modes"][m]==[machine] for m in MODES))
    check("Niteleme kanıtı yok",sample(bank,before=(ordinary,title))["span"][0]==0)
    check("Tek tanıkla ad kesilmez",sample(bank[:1],before=(adj,title))["span"][0]==0)
    check("Uzun ad da tanıklı",sample(bank+[anchor("üç","yeni arşiv tarayıcısı")],before=(adj,title))["span"][0]==0)
    check("Ad rakibi korunur",sample(bank,before=(("Yeni",adj[1]+[key("yeni","NOUN")]),title))["span"][0]==0)
    check("Tüm adaylar saklanır",len(short["kept"])==2 and not short["applied"])
    family=[anchor(s,"belge arşivi tarayıcısı",("arşiv",),3) for s in ("metin1","metin2")]
    ref=(word("hakkında"),word("bilgi"),word("için"),word("bkz"))
    weak=sample(family,after=ref)
    check("Yardım göndergesi ayrı",weak["step"]=="basvuru" and not active(weak))
    check("Yanlış ilk ad",not sample(family,before=(ordinary,),after=ref)["modes"]["basvuru"])
    check("Kısmi gönderge",not sample(family,after=ref[:-1])["modes"]["basvuru"])
    text,units,i,t=example(positive=True)
    check("Donmuş dayanak",len(list(anchors(units,{t["position"]:t},text)))==1)
    t["modes"]["baglam"]=[]
    check("Yeni öneriden dayanak üretilmez",not list(anchors(units,{t["position"]:t},text)))
    return passed
