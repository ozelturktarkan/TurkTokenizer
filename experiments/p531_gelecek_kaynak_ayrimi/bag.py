"""P531 · Ham metin, donmuş adaylar ve önceki öneriyle dört grubu karşılaştır."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import chain, parse, THIRD, future_rivals, owner
from experiments.p522_dar_baglam_denetimi.bag import resolve
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import CONTENT, MANNER, eligible

MODES=("ek30","sinir31","dar31","ek31","rakip31")
GROUPS={
    "Yalın gelecek biçiminde niteleme korunuyor":"yalın",
    "Sağ başla niteleme okuması korunuyor":"sağ baş",
    "Zaman ve tarz öbeği":"zaman ve tarz",
    "İyelikli başla sözlük adı korunuyor":"sözlük ve diğer",
    "Önceki rakip için yeni karşı kanıt yok":"sözlük ve diğer",
}
REASONS={"yalın":"Yalın gelecek ve niteleme","sağ baş":"Sağdaki adla niteleme",
         "zaman ve tarz":"Zaman ve tarz öbeği","sözlük ve diğer":"Sözlük adı veya önceki rakip"}
REPORT_NOUN=CONTENT|{"korku","şüphe","kuşku","umut","garanti","bilgi","işaret","sinyal","izlenim"}
QUOTES={"'","’","‘","“","”",'"'}


def echo(seq,i,raw=None):
    """Aynı kayıtta tekrarlanan başlığın iki ucunu ara. Birimleri yeniden bölme."""
    # Birleşik başlık gözlemi için ham yazımlar kullanılır. Komşu adaylar taşınmaz.
    if i+1>=len(seq) or not seq[i+1]["raw"][:1].isupper():
        return {}
    words=[]
    for n in range(max(0,i-24),min(len(seq),i+25)):
        token=seq[n]["raw"]
        # Sayı ve ayrı tırnak, yalnız yinelenen yazımı karşılaştırırken okunur.
        if not token and raw is not None and (raw[n].isdecimal() or raw[n] in QUOTES):
            token=raw[n]
        if token not in QUOTES:
            words.append((n,lower(token)))
    pos=next((j for j,(n,_) in enumerate(words) if n==i),None)
    if pos is None:
        return {}
    for j,(n,w) in enumerate(words):
        if n==i or abs(j-pos)<4 or w!=words[pos][1]:
            continue
        first,last=sorted((j,pos))
        span=0
        while span<=first and span<min(10,last-first-1):
            word=words[first-span][1]
            if not any(c.isalnum() for c in word) or word!=words[last-span][1]:
                break
            span+=1
        if span<3 or last-first-span not in (1,2,3):
            continue
        chunk=[v for _,v in words[first-span+1:first+1]]
        if len(set(chunk))<3 or words[first-span+1][0]>3:
            continue
        if not seq[words[first+1][0]]["raw"][:1].isupper() or any(
                not w.isalnum() for _,w in words[first+1:last-span+1]):
            continue
        return dict(offset=n-i,span=span,words=chunk)
    return {}


def evidence(seq,i,base,raw=None):
    left=list(window(seq,i,-1,4))
    right=list(window(seq,i,1,7))
    (s,a),(t,b),(u,c)=(right+[("",[])]*3)[:3]
    def owned(v):
        tags=v.tags[:-1] if v.tags and v.tags[-1].startswith("CASE_") else v.tags
        return chain(v) and bool(tags) and tags[-1] in THIRD
    def finite(v):
        return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags
    def tested(paths,pred):
        return sorted({v.key for v in paths if pred(v)})
    def keys(paths):
        return [v for _,vs in paths for v in vs]
    def proper(v):
        return v.pos=="PROPN" and chain(v)
    proof={
        "owner":tested(keys(left),owner),
        "object":tested(keys(left[:2]),lambda v:chain(v) and v.suffix("CASE_ACC")),
        "dative":tested(keys(left[:2]),lambda v:chain(v) and v.suffix("CASE_DAT")),
        "noun":tested(a,chain),"owned":tested(a,owned),
        "content":tested(a,lambda v:owned(v) and lower(v.lemma) in REPORT_NOUN),
        "manner":tested(a,lambda v:chain(v) and lower(v.lemma) in MANNER),
        "form":tested(a,lambda v:owned(v) and lower(v.lemma)=="şekil" and v.suffix("CASE_LOC")),
        "state":tested(a,lambda v:chain(v) and lower(v.lemma)=="durum" and v.suffix("CASE_DAT")),
        "change":tested(b,lambda v:v.pos=="VERB" and lower(v.lemma)=="gel" and
                          (finite(v) or any(x.startswith(("VN_","PART_","CONV_")) for x in v.tags))),
        "first_name":tested(a,proper),"second_name":tested(b,proper),
        "finite":tested(keys(right[1:]),finite),
        "second_head":tested(b,chain),
        "modifier":tested(a,lambda v:v.end in {"ADJ","DET"} and v.bare(s)),
        "degree":tested(b,lambda v:v.end in {"ADJ","ADV"} or finite(v)),
        "owned_plural":tested(a,lambda v:owned(v) and v.tags[:1]==("NUMBER_PL",)),
        "time_head":tested(a,lambda v:chain(v) and lower(v.lemma) in {"vakit","zaman","süre"}),
    }
    person=base.tags[base.tags.index("PART_FUT")+1:]
    return dict(right=lower(s),second=lower(t),first_raw=s,right_words=[w for w,_ in right],
                left=[w for w,_ in left],person=person[0] if person else "",
                capital=bool(s[:1].isupper()),two_caps=bool(s[:1].isupper() and t[:1].isupper()),
                echo=echo(seq,i,raw),proof={k:v for k,v in proof.items() if v})


def propose(code,base,now,f,finite,nominal,lexical):
    z=f["proof"]
    person=f["person"]
    # 3 başlık sınırı, 2 dar, 1 ek. Tüm dönüşler özgün aday nesneleridir.
    if code=="yalın" and not person and now==base:
        if f["echo"]:
            return 3,"Aynı kayıtta tekrarlanan başlık ve büyük harfli başlangıç",finite
        if (f["two_caps"] and "first_name" in z and "second_name" in z and
                "owned" not in z and "finite" in z and "owner" not in z):
            return 1,"Özel ad dizisiyle başlayan ikinci yargı olasılığı",finite
        if ("owned_plural" in z and "object" not in z and "owner" not in z and
                not f["capital"] and lexical):
            return 1,"İyelikli çoğul baştan önce eksiz sözlük adı olasılığı",lexical
    if code=="sağ baş" and now==base and person:
        if "form" in z and "owner" in z:
            return 2,"Tamlayan ve iyelikli aktarım biçimi",nominal
        if "content" in z and ("object" in z or "owner" in z) and "finite" in z:
            return 2,"İçerik adı, yan cümle ve sonraki yüklem",nominal
        if "content" in z and ("object" in z or "owner" in z):
            return 1,"İçerik adında iyelik ve solda yan cümle kanıtı",nominal
        if (f["right"]=="kadar" and "ABILITY" in base.tags and
                ("degree" in z or "finite" in z) and "owned" not in z):
            return 1,"Yeterlik ve kişi ekinden sonra derece öbeği",nominal
    if code=="zaman ve tarz" and now==base and not person:
        if "state" in z and "change" in z:
            return 1,"Durum değişimi bildiren birleşik yapıda çekim karşılaştırması",finite
    if code=="sözlük ve diğer" and now.pos=="NOUN" and now.lemma!=base.lemma and not now.tags:
        if "time_head" in z and "finite" in z and "object" in z:
            return 1,"Sözlük adı yerine nesne ve zaman başına bağlı niteleme",[base]
    return 0,"Mevcut kararı değiştirecek birleşik kanıt yok",[]


def contrast(code,base,now,f,finite,nominal,expanded):
    # Gevşek varsayımların maliyeti P530 temelinden bağımsız bir sütunda ölçülür.
    z=f["proof"]
    if code=="yalın" and f["capital"] and not f["person"]:
        return "Büyük harf tek başına yargı sınırı",finite
    if code=="sağ baş" and f["person"] and ("noun" in z or ("modifier" in z and "second_head" in z)):
        return "Kişi eki ve olası ad başında adlaşma",nominal
    if code=="zaman ve tarz" and not f["person"] and ("manner" in z or f["right"]=="kadar"):
        return "Tarz öbeğinden önce çekimli fiil",finite
    if code=="sözlük ve diğer":
        if now.pos=="NOUN" and not now.tags and "owned" in z:
            return "Sözlük adı ve iyelikli baş karşısında çekim",finite
        if now in nominal and f["person"]=="POSS_3_PLUR" and "noun" in z:
            return "Çoğul iyelikte adın da çoğul olduğu varsayımı",expanded
    return "Rakip varsayımı yok",[]


def decide_group(seq,i,code,base,current,allowed,rivals,raw=None):
    if (code not in REASONS or not eligible("K16.2",base) or len(current)!=1 or
            set(rivals)!={"finite","nominal","other"}):
        raise ValueError("P531 grup veya yol")
    pool=set(base).union(*rivals.values())
    if current[0] not in pool or not pool<=set(seq[i]["keys"]):
        raise ValueError("P531 özgün aday havuzu")
    cur,now=parse([base[0],current[0]])
    f=evidence(seq,i,cur,raw)
    fin,nom=future_rivals(cur,parse(rivals["finite"]+rivals["nominal"]))
    fin=[v for v in fin if v.key in rivals["finite"]]
    nom=[v for v in nom if v.key in rivals["nominal"]]
    lexical=[v for v in parse(rivals["other"]) if v.lemma!=cur.lemma and v.pos=="NOUN"
             and v.bare(seq[i]["raw"])]
    expanded=[v for v in parse(rivals["nominal"]) if v.pos=="VERB" and v.lemma==cur.lemma
              and v.end=="NOUN" and v.tags==cur.tags[:-1]+("NUMBER_PL","POSS_3_PLUR")]
    level,why,opts=propose(code,cur,now,f,fin,nom,lexical)
    why_alt,opts_alt=contrast(code,cur,now,f,fin,nom,expanded)
    pick,rule=resolve(current,allowed,why,opts)
    alt,control=resolve(current,allowed,why_alt,opts_alt)
    rule.update(code=code,level=level,control=control,blocked=bool(level and not rule["selected"]))
    return dict(sinir31=pick if level==3 else current,dar31=pick if level>=2 else current,
                ek31=pick,rakip31=alt,rule31=rule,facts31=f)
