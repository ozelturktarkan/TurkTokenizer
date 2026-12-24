"""Yalnız kullanıcı koşusunda yapay birimlerle K19.1 sözleşmesini sına."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import evaluate,physical,lower
from .hazirla import require


def tests():
    rules=Rules()
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def fake(root,pos,surface,*affixes,zero=False):
        parts=[dict(kind="ROOT",surface=surface,lexeme_id=root,root_pos=pos,lemma=root)]
        events=[]
        for mid,piece,end in affixes:
            events.append([mid,end])
            parts.append(dict(kind="AFFIX",surface=piece,record_id=mid,morpheme_id=mid))
            if zero and mid=="V_INHERENT":
                events.append(["ZERO_NOUN","NOUN"])
        key=json.dumps([root,pos,events,"NOUN" if events else pos],ensure_ascii=False,separators=(",",":"))
        return dict(key=key,analysis_id="tasarım",parts=parts)
    ag=("V_AGENT","ıcı","NOUN")
    poss=("POSS_3_SING","sı","-")
    acc=("CASE_ACC","nı","-")
    direct=fake("yaz","VERB","Yaz",ag,poss)
    ready=fake("yazıcı","NOUN","Yazıcı",poss)
    adj=fake("yaz","VERB","Yaz",("V_INHERENT","ıcı","ADJ"),poss,zero=True)
    derived=fake("ya","NOUN","Ya",("MAKE","z","VERB"),ag,poss)
    complex_path=fake("ya","VERB","Ya",("A_MAKE","z","VERB"),ag,poss)
    plain=fake("yaz","VERB","Yaz",ag)
    obj=fake("yaz","VERB","Yaz",ag,poss,acc)
    wrong=fake("yaz","VERB","Yaz",ag,("POSS_2_SING","n","-"))
    def token(raw,pos="NOUN"):
        return (raw,[fake(lower(raw),pos,raw)] if pos else [])
    left=token("Rapor")
    tech=token("sistem")
    person=token("Bey")
    def scan(paths,before=(left,),after=(tech,),raw="Yazıcısı",*,complete=True,addr="tasarım",
             boundary=False):
        units=[]
        start=0
        for j,(text,data) in enumerate([*before,(raw,paths),*after]):
            target=j==len(before)
            units.append(dict(address=addr if target else f"u/{j}",raw=text,start=start,end=start+len(text),
                              keys=sorted(p["key"] for p in data),group=int(boundary and j>=len(before)),
                              word=bool(data),complete=complete if target else True))
            start+=len(text)+1
        return evaluate(rules,units,len(before),paths)
    sample=scan([direct,ready,adj,derived,complex_path])
    m=sample["modes"]
    check("Koşullu dal yalnız fiil köklü",set(m["bicim"])=={direct["key"],complex_path["key"]})
    check("İki uyumlu fiil yolu",m["bicim"]==m["ad"]==m["baglam"])
    check("Hazır kök rakibi",ready["key"] in sample["kept"] and ready["key"] not in m["ad"])
    check("Addan ve sıfattan yollar korunur",set(p["family"] for p in sample["parts"])==
          {"dogrudan","ara_fiil","addan","hazir","sifattan"})
    check("Uygulama yok",len(sample["kept"])==5 and not sample["applied"])
    check("İki sözcüklü ad",sample["span"]==[0,len("Rapor Yazıcısı")])
    check("Teknik dayanak izi",sample["cues"][0]["key"]==tech[1][0]["key"])
    check("Sıfır geçiş yüzey ekini kaydırmaz",physical(adj,"Yazıcısı")["tail"]==physical(direct,"Yazıcısı")["tail"])
    check("Dış hâl sınırın dışında",scan([obj],raw="Yazıcısını")["span"]==sample["span"])
    check("Belirtme anahtarda korunur",scan([obj],raw="Yazıcısını")["modes"]["baglam"]==[obj["key"]])
    check("Kök yolu yok",scan([ready])["reason"]=="fiil_yolu_yok")
    check("Türetim var, fiil kökü yok",not scan([derived])["modes"]["bicim"])
    check("Sıfattan ad",not scan([adj])["modes"]["bicim"])
    check("İyelik eksik",scan([plain],raw="Yazıcı")["reason"]=="iyelik_yok")
    check("Yanlış iyelik",not scan([wrong],raw="Yazıcın")["modes"]["ad"])
    check("Aynı yolda buluşma",scan([plain,ready])["reason"]=="ayni_yolda_birlesmedi")
    check("Aday kümesi boş",scan([])["reason"]=="yol_yok")
    check("Arama yarım",scan([direct],complete=False)["reason"]=="eksik_arama")
    check("Ön ad yok",scan([direct],before=())["reason"]=="niteleyen_yok")
    check("Küçük başlangıç",not scan([direct],before=(token("rapor"),))["modes"]["ad"])
    check("Küçük baş",scan([direct],raw="yazıcısı")["reason"]=="bas_harf")
    check("Korunmuş aralık",scan([direct],boundary=True)["reason"]=="niteleyen_yok")
    check("Fiil niteleyen yerine geçmez",not scan([direct],before=(token("Yap","VERB"),))["modes"]["ad"])
    check("Üç sözcüklü ad",scan([direct],before=(token("Gün"),left))["span"]==[0,len("Gün Rapor Yazıcısı")])
    check("Noktalama öbeği keser",scan([direct],before=(tech,token(",",None),left))["span"][0]==len("sistem , "))
    check("Biçimden tek başına anlam çıkmaz",scan([direct],after=())["reason"]=="teknik_kanit_yok")
    check("Niteleyen kendi kendini desteklemez",not scan([direct],before=(token("Sistem"),),after=())["modes"]["baglam"])
    check("Kişi işareti",scan([direct],after=(person,))["reason"]=="kisi_rakibi")
    check("Çelişkili bağlam",not scan([direct],after=(person,tech))["modes"]["baglam"])
    check("Noktalama sonrası ipucu",not scan([direct],after=(token(".",None),tech))["modes"]["baglam"])
    check("Bağlaç sonrası ipucu",not scan([direct],after=(token("ve"),tech))["modes"]["baglam"])
    check("Sağdaki fiil",scan([direct],after=(token("başlat","VERB"),))["reason"]=="arac_destegi")
    check("Soldaki dayanak",scan([direct],before=(tech,left),after=())["reason"]=="arac_destegi")
    check("Uzak dayanak",not scan([direct],after=(token("bir"),)*6+(tech,))["modes"]["baglam"])
    check("Türkçe harf",lower("Iİ")=="ıi")
    check("Ayrı 55 adres",len(rules.controls)==55 and
          all(scan([direct],addr=p)["reason"]=="ayri_kontrol" for p in rules.controls))
    return passed
