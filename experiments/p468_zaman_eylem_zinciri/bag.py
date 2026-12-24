"""Yalnız cümle içindeki biçimler, adaylar ve sözdizimsel tanıklar."""
from experiments.p453_arac_adi.bag import unpack, lower

FLAGS = {
    "K12.1": ["zaman_bagi","eylem_cercevesi_dogrulandi","genis_zaman_govdesi"],
    "K12.2": ["zaman_bagi","durum_yuklemi"],
    "K14.1": ["iki_eylem_ayni_ozne","sirali_veya_birlesik_hareket"],
    "K14.2": ["olculen_veya_nitelenen_ad","ad_obegi_basi"],
}
MOTION = {"gel","git","çık","geç","uç","dön","in","yürü","koş","gir","var","kaç","ilerle"}
OBJECT = {"oku","ye","aç","yaz","çiz","tut","çek","koy","düşün","al","yap","taşı","gör","izle",
          "bul","söyle","dinle","ara","bekle","öğren","anlat","kullan","geç","dön","incele","sor"}
NOMINAL = {"NOUN","PRON","PROPN"}


def paths(v):
    return v["keys"] if v["word"] and v["complete"] and v["group"] is not None else []


def regular(seq,i,j):
    return (0<=j<len(seq) and seq[j]["group"]==seq[i]["group"] and seq[j]["word"])


def finite(v):
    return [k for k in paths(v) if unpack(k)[3]=="VERB" and
            any(t.startswith(("TAM_","COP_")) and t!="TAM_IMP" for t in unpack(k)[2])
            and any(t.startswith("AGR_") for t in unpack(k)[2])]


def predicate(seq,i):
    for direction in (1,-1):
        comma = 0
        for delta in range(1,17):
            j = i+delta*direction
            if not 0<=j<len(seq) or seq[j]["group"]!=seq[i]["group"]:
                break
            unit = seq[j]
            if unit["raw"]=="," and not comma:
                comma += 1
                continue
            if not unit["word"] and not unit["raw"].isdigit():
                break
            if lower(unit["raw"]) in ("ama","fakat","oysa","çünkü"):
                break
            keys = finite(unit)
            if keys:
                return j,keys
    return None,[]


def frame(seq,i,root):
    if not regular(seq,i,i-1):
        return None
    left = seq[i-1]
    raw = lower(left["raw"])
    nouns = [unpack(k) for k in paths(left) if unpack(k)[3] in NOMINAL]
    cases = {t[-1] for _,_,t,_ in nouns if t and t[-1].startswith("CASE_")}
    bare = any(not tags and start in NOMINAL for _,start,tags,_ in nouns)
    if root in MOTION:
        if cases & {"CASE_DAT","CASE_ABL","CASE_INS","CASE_LOC"}:
            return "yer veya yön hâli"
        if raw in ("doğru","karşı","kadar","üzerinden","önünden","arasından","birlikte") and regular(seq,i,i-2):
            if any(unpack(k)[2][-1:] in (("CASE_DAT",),("CASE_GEN",),("CASE_INS",)) for k in paths(seq[i-2])):
                return "yön öbeği"
        if raw in ("içeri","dışarı","yukarı","aşağı","geri","ileri","eve","yola"):
            return "yön belirteci"
    if root=="et" and (nouns or any(unpack(k)[3]=="ADJ" for k in paths(left))):
        return "yardımcı fiil çerçevesi"
    if root in OBJECT and ("CASE_ACC" in cases or bare):
        return "belirtmeli veya eksiz nesne"
    if root in ("bat","doğ","es","yağ") and bare:
        return "olay ve yalın özne"
    if root in MOTION and bare:
        return "yalın ad ve hareket"
    if root in MOTION|OBJECT and any(unpack(k)[3]=="ADV" for k in paths(left)):
        return "eylem belirteci"
    return None


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],applied=False,branch=None,
               anchor=None,anchor_keys=[],supported=[],reason="dayanak yetersiz",frame=None,signals=[])
    if not keys or u["address"] in rules.controls:
        return out

    def link(code,j,anchors,choices,why,left=None):
        gate = rules.review(u["address"],keys,FLAGS[code],source="P468 · bağlam")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[code]:
            raise ValueError(code)
        supported = sorted(set(gate["compatible"])&set(choices))
        return dict(out,branch=code,anchor=seq[j]["address"],anchor_keys=anchors,
                    supported=supported,reason=why,frame=left,signals=FLAGS[code])

    verbal,stative,cop,chain,nominal = [],[],[],[],[]
    for k in keys:
        root,kind,tags,end = unpack(k)
        if end=="ADV" and kind=="VERB" and tags[-2:]==("TAM_AOR","CONV_KEN"):
            verbal.append(k)
        if end=="ADV" and kind in ("NOUN","ADJ","PROPN") and tags[-1:] in (("CONV_KEN",),("COP_WHILE",)):
            stative.append(k)
            if tags[-1]=="COP_WHILE":
                cop.append(k)
        if kind=="VERB" and end=="ADV" and tags[-1:]==("CONV_IP",):
            chain.append(k)
        if kind==end=="NOUN" and not any(t.startswith(("VN_","PART_")) for t in tags):
            nominal.append(k)
    if verbal or stative:
        j, anchors = predicate(seq,i)
        if j is None:
            return dict(out,reason="aynı kayıtta zaman dayanağı yok")
        frames = {k:frame(seq,i,unpack(k)[0]) for k in verbal}
        valid = [k for k,val in frames.items() if val]
        if valid:
            return link("K12.1",j,anchors,valid,frames[valid[0]],seq[i-1]["address"])
        if stative and not verbal:
            return link("K12.2",j,anchors,cop,"durum ve zaman yüklemi")
        return dict(out,reason="fiil çerçevesi belirsiz")
    if chain and regular(seq,i,i+1):
        heads = [k for k in finite(seq[i+1]) if unpack(k)[0] in MOTION and unpack(k)[1]=="VERB"]
        if heads:
            return link("K14.1",i+1,heads,chain,"bitişik hareket ve ortak özne varsayımı")
    # Ortak ad adayları içinde -Ip rakibi veya çoğul iyelik arıyoruz.
    if nominal and (chain or any("NUMBER_PL" in unpack(k)[2] and
            any(t.startswith("POSS_") for t in unpack(k)[2]) for k in nominal)):
        j = i-1
        if regular(seq,i,j) and lower(seq[j]["raw"])=="bir":
            j -= 1
        if regular(seq,i,j):
            mods = [k for k in paths(seq[j]) if unpack(k)[3]=="ADJ"]
            if mods:
                return link("K14.2",j,mods,nominal,"niteleyici veya ölçü ve ad")
    return out
