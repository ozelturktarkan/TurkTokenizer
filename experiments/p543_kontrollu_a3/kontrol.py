"""Eğitim onayından sonra, gerçek öğrenmeden önce çalışan küçük kontroller."""
import json
import math
from .hazirla import HERE,design,require
from .dosya import table,read
from .ozellik import names,columns,extra_rows,family,structure,DIMENSIONS
from .veri import augment,check_block
from .olcum import change,choice,nll,group_stats
from .run import authorized


def tests():
    import numpy as np
    from scipy import sparse
    ok=[]
    def check(label,value):
        require(label not in ok and value,label)
        ok.append(label)
    def key(lemma,pos,tags,final):
        return json.dumps([lemma,pos,[[tag,"-"] for tag in tags],final],ensure_ascii=False)
    a=key("aç","VERB",["CONV_MADAN"],"ADV")
    b=key("aç","VERB",["INF2","CASE_ABL"],"NOUN")
    twin=key("başka","VERB",["CONV_MADAN"],"ADV")
    words=("kapıyı","açmadan","bekledi")
    keys=(a,b)
    rows=names(words,1,keys)
    check("İki işaret",family("VERMEDEN")=="madan_bicimi" and family("AÇMADAN")=="madan_bicimi")
    check("CA ailesi",all(family(w)=="ca_bicimi" for w in ["yavaşça","önce","açıkça","Türkçe","İYİCE"]))
    check("Ayrı yol",not family("kapatmaksızın") and not family("düşünmeksizin"))
    check("Puanlanmayan görünüm",names(("kitap",),0,keys)==[(),()])
    check("Tek anahtar",names(words,1,(a,))==[()])
    check("Yalnız kök farkı",structure(twin)==structure(a) and names(words,1,(a,twin))==[(),()])
    check("İki ayrı yapı",len(rows[0])==len(rows[1])==3 and set(rows[0]).isdisjoint(rows[1]))
    check("Ters sıra",names(words,1,keys[::-1])==rows[::-1])
    check("Baş ve son",all(json.loads(k)[-1] is None for k in names(("açmadan",),0,keys)[0][1:]))
    changed=names(("yolu","açmadan","bekledi"),1,keys)
    check("Sol komşu",rows[0][0]==changed[0][0] and rows[0][1]!=changed[0][1] and rows[0][2]==changed[0][2])
    vocab=sorted(set(rows[0]+rows[1]))
    lookup=columns(vocab)
    check("A kolu ek sütun almaz",extra_rows(words,1,keys,{})==[[],[]])
    check("Yeni alan",min(lookup.values())==DIMENSIONS and len(lookup)==6)
    check("Görülmeyen sağ komşu",all(len(v)==2 for v in extra_rows(("kapıyı","açmadan","kaçtı"),1,keys,lookup)))
    mat=sparse.csr_matrix(([1.,1.],([0,1],[4,8])),shape=(2,DIMENSIONS),dtype=np.float32)
    starts=np.array([0],dtype=np.int32)
    good=np.array([False,True])
    plus,other,yes=augment((mat,starts,good),dict(enumerate(rows)),vocab)
    check("Hedef dizisi korunur",other is starts and yes is good)
    check("Aday sırası",plus.shape==(2,DIMENSIONS+6) and plus[:,:DIMENSIONS].nnz==2)
    check("Eğitim ile çağrı aynı",all(sorted(plus.getrow(j).indices.tolist())==[4+j*4]+cols
        for j,cols in enumerate(extra_rows(words,1,keys,lookup))))
    check_block((starts,good,None),0,0,keys,b,None)
    caught=False
    try:
        check_block((starts,good,None),0,0,keys,a,None)
    except ValueError:
        caught=True
    check("Bozuk hedef yakalanır",caught)
    check("Puan eşitliği",keys[choice(keys,[1,1])]==min(keys))
    check("Yüksek puan",choice(keys,(1,2))==1)
    check("Kayıp kararlılığı",abs(nll((900.,900.),0)-math.log(2.))<1e-10)
    check("Geçişler",[change(1,1),change(1,0),change(0,1),change(0,0)]==["both_hit","lost","gain","both_miss"])
    check("Boş alt küme",group_stats("boş",[])["nll_A"] is None)
    approved=dict(phase="P543",scope="A3_INNER_AB_ONLY",approved=True,preparation="x")
    check("Yanlış paket onayı",not authorized(approved,"y"))
    check("Onay olmadan kapalı",not authorized({},"x") and not authorized(dict(approved,approved=False),"x"))
    check("Kapsam sınırı",not authorized(dict(approved,scope="A1"),"x") and authorized(approved,"x"))
    cfg,controls,rest=design()
    check("Plan kilidi",cfg==read(HERE/"plan.json"))
    check("Kontrol ayrımı",controls==table(HERE/"kontrol_100.tsv") and rest==table(HERE/"diger_808.tsv"))
    check("Öğrenme dışında",not any(b["role"]=="ranker_fit" for b in controls+rest))
    return ok
