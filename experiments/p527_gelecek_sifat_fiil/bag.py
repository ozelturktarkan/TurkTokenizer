"""P527 · Karar için metin ve mevcut yollar kullanılır. Etiketler ölçümde açılır."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import (
    parse, chain, owner, compatible, future_rivals, THIRD,
)
from experiments.p522_dar_baglam_denetimi.bag import resolve, DEGREE
from experiments.p526_obek_ve_rakip_yol.bag import window

MODES=("dar26","dar27","ek27")
QUESTIONS={"mi","mı","mu","mü"}
WH={"ne","nasıl","kim","niçin","neden","nerede","nereye","kaç","hangi"}
REPORT={"diye","dedi","demiş","diyor","diyerek","diyordu"}
PRONOUNS={"ben","biz","sen","siz","bana","sana","bize","size","beni","seni","bizi","sizi"}
DISCOURSE={"şimdi","artık","sonra","galiba","herhalde","elbette","peki","acaba","tabii","efendim"}
DEICTIC={"o","bu","şu"}
TIME={"gün","hafta","ay","yıl","sene","dönem","sezon","yüzyıl","yaz","kış"}
MANNER={"şekil","biçim","derece","tarz","kadar","durum"}
CONTENT={"haber","düşünce","görüş","beklenti","karar","inanç","kanı","fikir","ihtimal",
         "olasılık","konu","endişe","kaygı","iddia","soru","söylenti","anlam","duyuru"}
RELATION={"hakkında","konusunda","üzerine","için","yüzünden","nedeniyle","dışında","hâlde","halde"}


def eligible(code,base):
    if code!="K16.2" or len(base)!=1 or base==["!"]:
        return False
    v=parse(base)[0]
    return v.pos=="VERB" and v.end=="ADJ" and "PART_FUT" in v.tags


def alternatives(cur,paths):
    """Aynı kök ve fiil gövdesi, başka sözlük kökü ve çokluk rakiplerini ayır."""
    if not compatible(cur,"K16.2"):
        return [],[],[]
    finite,nominal=future_rivals(cur,paths)
    if cur.suffix("POSS_3_PLUR"):
        prefix=cur.tags[:-1]+("NUMBER_PL",)
        nominal.extend(v for v in paths if v.pos=="VERB" and v.lemma==cur.lemma and
                       v.end=="NOUN" and v.tags[:-1]==prefix and v.tags[-1] in THIRD|{"CASE_ACC"})
    lexical=[v for v in paths if v.lemma!=cur.lemma and v.pos in {"NOUN","ADJ"}
             and (chain(v) or (v.end=="ADJ" and (not v.tags or v.suffix("PART_FUT"))))]
    return finite,nominal,lexical


def features(seq,i,cur):
    left=list(window(seq,i,-1,4))
    right=list(window(seq,i,1,4))
    (lw,ll),(pw,pp)=(left+[("",[])]*2)[:2]
    (s,a),(t,b),(u,c),(_,d)=(right+[("",[])]*4)[:4]
    w,w2=lower(s),lower(t)
    after=cur.tags[cur.tags.index("PART_FUT")+1:]
    def bare(vs,raw,pos):
        return any(v.pos==pos and v.bare(raw) for v in vs)
    def owned(v):
        tags=v.tags[:-1] if v.tags and v.tags[-1].startswith("CASE_") else v.tags
        return chain(v) and bool(tags) and tags[-1] in THIRD
    def finite(v):
        return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags
    def any_finite(v):
        return v.finite() and "TAM_IMP" not in v.tags
    def title(raw,vs):
        return raw[:1].isupper() and any(v.pos=="PROPN" and chain(v) for v in vs)
    nouns=[v for v in a if chain(v)]
    later=any(finite(v) for v in b+c+d)
    own=any(owned(v) for v in nouns)
    adjective=bare(a,s,"ADJ")
    det=bare(a,s,"DET")
    noun2=any(chain(v) for v in b)
    noun3=any(chain(v) for v in c)
    extended=(det or adjective or w in DEGREE) and (noun2 or
            ((bare(b,t,"ADJ") or bare(b,t,"DET") or w2 in DEGREE) and noun3))
    questions=any(v.pos=="PART" and lower(v.lemma) in QUESTIONS for v in a)
    marker=lower(lw) in WH or (lower(pw) in WH and lower(lw) in {"de","da"})
    nominal_left=any(chain(v) and v.suffix("CASE_ACC") for v in ll)
    prep=any(v.end=="ADJ" and any(z.startswith("PART_") for z in v.tags) for v in ll)
    comp=any(owned(v) and lower(v.lemma) in CONTENT for v in nouns)
    return dict(left=lower(lw),right=w,second=w2,person=after[0] if after else "",
        question=questions or w in QUESTIONS,report=w in REPORT,wh=marker,
        discourse=w in DISCOURSE,pronoun=w in PRONOUNS,deictic=w in DEICTIC,
        genitive=any(owner(v) for _,vs in left for v in vs),
        left_owner=any(owner(v) for v in ll),left_object=nominal_left,
        left_modifier=prep or bare(ll,lw,"ADJ") or bare(ll,lw,"DET"),
        head=bool(nouns),owned=own,plural=any("NUMBER_PL" in v.tags for v in nouns),
        case_head=any(v.tags and v.tags[-1].startswith("CASE_") for v in nouns),
        head2=any(owned(v) for v in b),extended=extended,content=comp,
        time=any(lower(v.lemma) in TIME for v in nouns),
        manner=w in {"kadar","olan","olarak"} or any(lower(v.lemma) in MANNER for v in nouns),
        relation=w in RELATION,particle=w in {"de","da","bile","dahi"} or
            (not right and i+1<len(seq) and seq[i+1]["word"] and seq[i+1].get("joined",True)
             and seq[i+1]["group"]==seq[i]["group"] and lower(seq[i+1]["raw"])=="ise"),
        verb=any(finite(v) for v in a),finite_any=any(any_finite(v) for v in a),
        head_roots=sorted({v.lemma for v in nouns}),later=later,
        event=any(v.pos=="VERB" and any(z.startswith(("VN_","INF_")) for z in v.tags) for v in a),
        name=title(s,a),names=title(s,a) and title(t,b),
        adjunct=bare(a,s,"ADV") or bare(a,s,"ADP"),
        bridge=w in DEGREE or det or adjective,has_right=bool(right))


def propose(cur,raw,finite,nominal,lexical,f,support):
    # Kişi ve çatı uyumlu TAM_FUT yolları daha önce ayrıldı.
    tail=f["person"]
    simple=[v for v in nominal if v.tags==cur.tags]
    common=[v for v in lexical if v.pos=="NOUN" and v.bare(raw)]
    gen=[v for v in lexical if v.pos==v.end=="NOUN" and v.tags==("CASE_GEN",)]
    if finite and (f["question"] or f["report"]):
        return 2,"Soru parçacığı veya söz aktarımı",finite
    if gen and tail=="POSS_2_SING" and (f["owned"] or (f["bridge"] and f["head2"])):
        return 2,"İlgi ekli sözlük adı ve iyelikli baş",gen
    if f["content"] and simple and (f["genitive"] or f["relation"]):
        return 2,"İyelikli içerik adı ve yan cümle",simple
    if f["time"] or f["manner"]:
        return 0,"Zaman veya tarz bildiren baş",[]
    if common and not tail and not f["left_object"]:
        supported=[v for v in common if support.get(lower(v.lemma),0)>=2]
        if supported and (f["left_modifier"] or f["owned"]) and not f["extended"]:
            return 2,"Çekim çeşitliliği ve ad öbeği",supported
        if not f["extended"] and (f["owned"] or f["left_modifier"] or f["relation"] or
                                  (f["head"] and not f["plural"] and not f["later"])):
            return 1,"Eksiz sözlük adı olasılığı",common
    if f["plural"]:
        return 0,"Çoğul baş korunuyor",[]
    if simple and f["relation"]:
        return 2,"İyelikli yan cümle ve ilgeç",simple
    if finite and f["wh"] and (f["discourse"] or f["deictic"] or f["name"]):
        return 2,"Soru sözü ve bağımsız yargı",finite
    if simple and f["particle"] and (f["genitive"] or f["later"] or not f["has_right"]):
        return 2,"Adlaşmış yan cümle ve parçacık",simple
    if f["extended"]:
        return 0,"Niteleyici veya belirleyiciyle genişleyen baş",[]
    if simple and (f["content"] or (f["genitive"] and (f["event"] or f["verb"]))):
        return 1,"İçerik adı veya ikinci yüklem",simple
    if finite and tail in ("","POSS_1_SING") and (f["discourse"] or f["pronoun"]) and not f["later"]:
        return 2,"Bağımsız söylem sözü ya da kişi zamiri",finite
    if simple and tail not in {"POSS_1_SING","POSS_1_PLUR"} and not f["left_object"]:
        if f["particle"] or (f["adjunct"] and not f["head"] and not f["bridge"]):
            return 1,"Parçacık veya zarf önünde adlaşma",simple
        if f["genitive"] and f["case_head"] and not f["owned"] and not f["later"]:
            return 1,"İlgi eki ve dış hâl taşıyan baş",simple
        if tail in ("POSS_2_SING","POSS_3_PLUR") and (f["head"] or f["verb"]):
            return 1,"Kişi işaretli adlaşma rakibi",simple
    if finite and not f["genitive"] and not f["later"]:
        if tail=="POSS_1_SING" and not f["content"] and not f["bridge"]:
            return 1,"Birinci tekil kişi ve bağımsız gelecek olasılığı",finite
        if not tail and (f["names"] or (f["name"] and f["wh"]) or
                         (f["verb"] and not f["head"]) or (f["deictic"] and not f["owned"])):
            return 1,"Sağda yeni öbek veya ayrı çekim",finite
    if gen and tail=="POSS_2_SING" and (f["particle"] or f["head"] or f["bridge"]):
        return 1,"İlgi ekli sözlük adı rakibi",gen
    return 0,"Ek kanıt yetersiz, sıfat-fiil sürüyor",[]


def decide(seq,i,base,allowed,support):
    if not eligible("K16.2",base) or base[0] not in seq[i]["keys"]:
        raise ValueError("P527 özgün gelecek sıfat-fiili")
    paths=parse(seq[i]["keys"])
    cur=next(v for v in paths if v.key==base[0])
    finite,nominal,lexical=alternatives(cur,paths)
    f=features(seq,i,cur)
    level,reason,options=propose(cur,seq[i]["raw"],finite,nominal,lexical,f,support)
    choice,rule=resolve(base,allowed,reason,options)
    rule["level"]=level
    rivals={name:sorted({v.key for v in vs}) for name,vs in
            (("finite",finite),("nominal",nominal),("other",lexical))}
    return dict(dar27=choice if level==2 else base,ek27=choice,rule27=rule,facts27=f,rivals27=rivals)
