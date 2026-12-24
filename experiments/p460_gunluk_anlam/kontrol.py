"""Yalnız kullanıcı koşusunda. Örnekler gerçek adres veya etiket kullanmaz."""
import json
from .anlam import (prepare,assess,context,window,quantity,LOG,WAIT,OUT,
                    FREQ,MEASURE,MODES)
from .hazirla import require


def tests():
    passed=[]
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def word(w,kind):
        return w,[key(w,kind)]
    def period(root="gün",form="günlük"):
        return form,[key(root,"NOUN","FOR",end="ADJ"),key(form,"NOUN"),key(form,"ADJ")]
    # Cümle kimliği ham sözcüklerden oluşur. Çekimli yüzeyi kökten ayrı tut.
    forms={
        ("dosya","CASE_ACC"):"dosyasını", ("dosya","CASE_LOC"):"dosyasında",
        ("veri","CASE_ACC"):"verisini", ("veri","CASE_LOC"):"verisinde",
        ("kaynak","CASE_ACC"):"kaynağını", ("kaynak","CASE_ABL"):"kaynağından",
        ("sürüm","CASE_ACC"):"sürümünü", ("geçmiş","CASE_ACC"):"geçmişini",
        ("gezi","CASE_ACC"):"gezisini",
    }
    def head(root="dosya",case="CASE_ACC"):
        return forms[root,case],[key(root,"NOUN","POSS_3_SING",case)]
    def record(sid,words):
        return dict(sid=sid,units=[dict(address=f"{sid}/{i}",group=0,word=bool(keys),complete=True,
                                        raw=w,keys=keys)for i,(w,keys) in enumerate(words)])
    def event(seq,i=0,barrier=None,missing=None,blocked=()):
        units=record("X",seq)["units"]
        if barrier is not None:
            units[barrier]["group"]=1
        if missing is not None:
            units[missing]["complete"]=False
        return context(window(units,i,set(blocked)))
    def scan(spec,blocked=()):
        records=[];prior={}
        for sid,words,indices in spec:
            r=record(sid,words)
            records.append(r)
            for j,u in enumerate(r["units"]):
                prior[u["address"]]=dict(active=j in indices,left=f"{sid}/{j-1}",
                                         branches={"K03.3":{"head":u["keys"]}})
        idx=prepare(records,prior,set(blocked))
        return {k:assess(p,idx) for k,p in idx[2].items()}
    def pick(q,mode="ortak"):
        return q["stages"][mode]["sense"]
    x=period()
    y=head()
    v=word("görüntüle","VERB")
    z=word("veri","NOUN")
    alt=word("veya","CONJ")
    one=("bir",[key("bir","DET"),key("bir","NUM")])
    single=word("tek","ADJ")
    many=word("çok","ADV")
    more=("birden",[key("bir","NUM","ZERO_NOUN","CASE_ABL",end="NOUN")])
    conv=("olarak",[key("ol","VERB","CONV_ARAK",end="ADV")])
    passive=("görüntülenirken",[key("görüntüle","VERB","VOICE_PASS","CONV_KEN",end="ADV")])
    plural=("günlükleri",[key("günlük","NOUN","NUMBER_PL","CASE_ACC")])
    f=[x,conv,word("gör","VERB")]
    a=[plural,alt,one,z,head("kaynak")]
    b=[more,many,x,passive]
    check("Sıklık",event(f)["kind"]==FREQ)
    check("Dönem genellemesi",event([period("hafta","haftalık"),*f[1:]])["kind"]==FREQ)
    check("Yalnız yazım",not event([word("günlük","ADJ"),*f[1:]]))
    check("Zaman kökü yok",not event([period("kitap","kitaplık"),*f[1:]]))
    check("Yanlış olarak yolu",not event([x,word("olarak","ADV"),f[2]]))
    check("Rol anlamı",not event([x,conv,word("kaydet","VERB")]))
    check("Eylem eksik",not event(f[:2]))
    check("Sayı ve olarak",not event([one,*f],1))
    check("Sınır",not event(f,barrier=1))
    check("Eksik arama",not event(f,missing=2))
    check("Kontrol engeli",not event(f,blocked=["X/1"]))
    check("Noktalama",not event([x,(",",[]),*f[1:]]))
    check("Koşut ad",event(a)["kind"]=="kosut_ad")
    check("Ayrılma uyumu",event([("günlüklerden",[key("günlük","NOUN","NUMBER_PL","CASE_ABL")]),
                                  alt,z,head("kaynak","CASE_ABL")])["case"]=="CASE_ABL")
    check("Ayrı hâller",not event([*a[:-1],head("kaynak","CASE_ABL")]))
    check("İyeliksiz karşı baş",not event([*a[:-1],word("kaynak","NOUN")]))
    check("Çekimsiz ad",not event([x,*a[1:]]))
    check("Bağlaç yolu",not event([plural,word("veya","ADV"),*a[2:]]))
    check("Koşut grupta engel",not event(a,blocked=["X/3"]))
    check("Sayılan ad",event(b,2)["kind"]=="sayilan_ad")
    check("Etken eylem",not event([*b[:3],v],2))
    check("Ayrılma eksik",not event([word("birden","ADV"),*b[1:]],2))
    check("Tek ve bir",quantity(window(record("Q",[single,one,x])["units"],2,set()))=="tek_bir")
    target=("T",[x,y,v],[1])
    freq=("F",f,[])
    noun=("A",a,[])
    count=("B",b,[])
    def main(*refs):
        return scan([target,*refs])["T/1"]
    check("Tek eylem yetmez",pick(main())==WAIT)
    check("Sıklık aktarılamaz",pick(main(freq))==WAIT)
    check("Koşut ad ve eylem",pick(main(noun))==LOG)
    check("Sayılan ad ve eylem",pick(main(count))==LOG)
    test=main(freq,noun,count)
    check("Sıklık maskesi",pick(test,"siklik_haric")==LOG and test["removed"]["siklik_haric"]==["F"])
    check("İki bağımsız yapı",not test["changed"] and pick(test,"sayilan_haric")==pick(test,"kosut_haric")==LOG)
    check("Tüm dış adlar",pick(test,"adlar_haric")==WAIT)
    check("Aşamalar",set(test["stages"])==set(MODES) and pick(test,"yerel")==WAIT)
    check("Tek tanığa duyarlılık",main(noun)["changed"]==["A"])
    check("Metin kopyası",main(noun,("D",a,[]))["changed"]==["A"])
    check("Koşut cümleleri birlikte çıkar",pick(main(noun,("D",a+[v],[])),"kosut_haric")==WAIT)
    check("Başka köke taşıma",pick(scan([("T",[period("ay","aylık"),y,v],[1]),noun])["T/1"])==WAIT)
    check("Aynı cümle",pick(scan([("T",[x,y,v,*a],[1])])["T/1"])==WAIT)
    check("Aday sırası",main(noun)["stages"]==scan([("T",[(x[0],x[1][::-1]),y,v],[1]),noun])["T/1"]["stages"])
    plain=("P",[x,y],[1])
    located=head(case="CASE_LOC")
    loc=("L",[x,located],[1])
    check("Yalnız ad tanığı yetmez",pick(scan([plain,noun])["P/1"])==WAIT)
    # Eski hatayı da sına. Aynı metne farklı anahtar vermek dış tanık sağlamaz.
    duplicate=("D",[x,(y[0],located[1])],[1])
    distinct=scan([plain,noun,loc])["P/1"]
    identical=scan([plain,noun,duplicate])["P/1"]
    check("Farklı hâl",pick(distinct)==LOG and distinct["evidence"]["farkli_hal"]==["L/1"]
          and pick(identical)==WAIT and not identical["evidence"]["farkli_hal"])
    check("Tekrar yeterli değil",pick(scan([plain,loc])["P/1"])==WAIT)
    check("Tür belirsizliği",pick(scan([("T",[word("eski","ADJ"),head("sürüm")],[1]),noun])["T/1"])==OUT)
    length=("Y",[word("en","ADV"),many,one,period("yıl","yıllık"),head("geçmiş")],[4])
    check("Süre sınırı",pick(scan([length])["Y/4"])==MEASURE)
    check("Belirleyici ve sayı",pick(scan([("Y",[one,x,head("gezi")],[2])])["Y/2"])==WAIT)
    check("Açık süre",pick(scan([("Y",[word("iki","NUM"),x,head("gezi")],[2])])["Y/2"])==MEASURE)
    check("Süre ve teknik baş",pick(scan([("Y",[word("iki","NUM"),x,y,v],[2]),noun])["Y/2"])==WAIT)
    first=("S",[single,one,*loc[1]],[3])
    second=("M",[more,many,*loc[1]],[3])
    check("Tek ölçü adayı",pick(scan([first,noun,plain])["S/3"])==WAIT)
    answers=scan([first,second,noun,plain])
    check("Karşıt sayılar",pick(answers["S/3"])==pick(answers["M/3"])==LOG)
    check("Sayı karşıtı çıkarıldı","M" in answers["S/3"]["changed"])
    shared=("C",[x,y,alt,x,head("veri"),v],[1,4])
    agreed=scan([shared,noun])
    check("Eşgüdüm",agreed["C/1"]["pair"]["parallel"]=="C/4" and pick(agreed["C/4"])==LOG)
    check("Eşgüdüm sınırı",not scan([shared,noun],["C/2"])["C/1"]["pair"]["parallel"])
    check("Eşgüdümde hâl",not scan([("C",[x,y,alt,x,head("veri","CASE_LOC"),v],[1,4]),noun])["C/1"]["pair"]["parallel"])
    check("Eşgüdüm ve sıklık yetmez",pick(scan([shared,freq])["C/1"])==WAIT)
    return passed
