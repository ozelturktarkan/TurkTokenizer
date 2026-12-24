"""Yalnız kullanıcının başlattığı paketin hızlı yapay sınamaları."""
import inspect
import json
from a23.runtime import checked_ranker
from experiments.p417_baglam_isaretleri_archive.gozlem import _paths,_common
from .girdi import Probe,NAMES,BIT,SURFACE,CONSENSUS,PAIR,mask,shape
from .olcum import role_of,split_check,compare
from .hazirla import require


def tests():
    ok=[]
    def check(name,condition):
        require(condition and name not in ok,name)
        ok.append(name)
    def key(lemma,pos,*events,end=None):
        return json.dumps([lemma,pos,[[e,"-"] for e in events],end or pos],ensure_ascii=False)
    def rejected(func):
        try:
            func()
        except ValueError:
            return True
        return False
    probe=Probe()
    adapter=checked_ranker(probe)
    noun=key("ev","NOUN","NUMBER_PL")
    bare=key("ev","NOUN")
    verb=key("ev","VERB","TAM_AOR")
    def view(word,*keys):
        adapter.score(("önce",word,"sonra"),1,[{"key":k} for k in sorted(keys or [bare])])
        return probe.result
    check("A3 girdi alanları",list(inspect.signature(probe.score).parameters)==["words","index","keys"])
    check("Alanlar ayrı",len(set(NAMES))==12 and len(SURFACE)==len(PAIR)==3 and len(CONSENSUS)==6)
    check("Türkçe I",view("BAKMAKSIZIN")[0]==BIT["maksizin_bicimi"])
    check("Türkçe İ",view("GELMEKSİZİN")[0]==BIT["maksizin_bicimi"])
    check("Önceki sözcük görünümü taşınmaz",view("ev")[0]==0)
    check("Zarf-fiil görünümü",view("düşünmeden")[0]==BIT["madan_bicimi"])
    check("CA görünümü",view("yavaşça")[0]==BIT["ca_bicimi"])
    check("Ek sınırı iddia edilmez",view("gece")[0]==BIT["ca_bicimi"])
    check("Ham noktalama",view("gece.")[0]==0)
    check("Çoğul ad",view("evler",noun)[1]==mask(("ad_cekimi","dis_hal_yok","ad_cogul_kanitli")))
    check("Yalın ad",view("ev",bare)[1]==BIT["dis_hal_yok"])
    check("Ad ile fiil yarışıyor",view("ev",noun,verb)[1]==0)
    check("İki görüş ayrılıyor",view("ev",noun,verb)[3]==1)
    check("Yalnız kök değişiyor",view("ev",bare,key("Ev","NOUN"))[3]==0)
    neg=key("gel","VERB","POLARITY_NEG","TAM_PAST")
    check("Fiilde olumsuzluk",view("gelmedi",neg)[1]==BIT["olumsuzluk_hedef_fiilde"])
    fut=key("gel","VERB","PART_FUT",end="ADJ")
    check("Sıfat-fiil",view("gelecek",fut)[1]==BIT["gelecek_sifat_fiili"])
    check("Gelecek zaman rakibi",view("gelecek",fut,key("gel","VERB","TAM_FUT"))[1]==0)
    ken=key("gel","VERB","TAM_AOR","CONV_KEN",end="ADV")
    check("Geniş zaman",view("gelirken",ken)[1]==BIT["genis_zaman_govdesi"])
    check("Boş aday",rejected(lambda:shape(())))
    check("Tekrar",rejected(lambda:shape((noun,noun))))
    check("Sıra",rejected(lambda:shape(tuple(sorted([noun,verb],reverse=True)))))
    check("Geçersiz anahtar",rejected(lambda:shape(("[]",))))
    check("İndeks",rejected(lambda:probe.score(("ev",),1,(noun,))))
    check("Değişebilir dizi",rejected(lambda:probe.score(["ev"],0,(noun,))))
    a=view("evler",noun)
    check("Tam arama",a[1]==mask(_common(_paths(dict(candidate_keys=[noun],search_complete=True)))))
    check("Eksik arama kanıt sağlamaz",a[1]!=mask(_common(_paths(dict(candidate_keys=[noun],search_complete=False)))))
    check("Komşu kanıtı üretilmez",not a[1]&mask(PAIR))
    b=compare(list(a),[a[1]]*3+[0])
    check("Aynı bitler",len(b)==12 and all(left==right for _,left,right in b))
    check("Fark kaydedilir",any(left!=right for _,left,right in compare(list(a),[0]*4)))
    check("Kontrol ayrı",compare("kontrol","kontrol")==())
    check("Karışık kapsam",rejected(lambda:compare("sınır","kontrol")))
    rec=dict(id="a",role="ranker_fit",group=0,document="d",signature="s",old="o",folded="f")
    other=dict(rec,id="b",role="fit",group=1,document="e")
    shared=split_check([rec,other])
    check("Altı çift",len(shared)==6)
    check("Belge ayrı",not shared["fit+ranker_fit"]["document"])
    check("Aynı içerik",shared["fit+ranker_fit"]["signature"]==["s"])
    check("Katlanmış biçim",shared["fit+ranker_fit"]["folded"]==["f"])
    check("Dışarıdaki grup",role_of(dict(rec,group=-1))=="excluded")
    check("Dışarıdakiler örtüşme yaratmaz",not split_check([rec,dict(other,group=-1)])["fit+ranker_fit"]["old"])
    check("Tekrarlı kimlik",rejected(lambda:split_check([rec,rec])))
    from .egitim import matrix_order
    def record(i,sid="s"):
        return dict(id=sid,token=i)
    source=iter([record(0),record(2),record(1),record(0,"t")])
    aligned=matrix_order("s",[0,1,2],source)
    check("Matris sırası korunur",[i for i,v in aligned]==[0,2,1])
    sizes={i:k for (i,v),k in zip(aligned,[2,5,3],strict=True)}
    check("Örnek boyu kaynak konumuna döner",[sizes[i] for i in range(3)]==[2,3,5])
    check("Örneksiz cümle",matrix_order("boş",[],source)==[])
    check("Cümle sınırı",matrix_order("t",[0],source)==[(0,record(0,"t"))])
    check("Yinelenen P21 konumu",rejected(lambda:matrix_order("s",[0,1],iter([record(0),record(0)]))))
    check("Eksik P21 kaydı",rejected(lambda:matrix_order("s",[0],iter([]))))
    check("Başka cümle",rejected(lambda:matrix_order("s",[0],iter([record(0,"t")]))))
    check("Başka konum",rejected(lambda:matrix_order("s",[0],iter([record(1)]))))
    return ok
