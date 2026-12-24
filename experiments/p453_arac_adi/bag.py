"""Tek tek hedefler verilmeden ad sınırını ve K19.1 yollarını çıkar."""
import json
from functools import lru_cache
from .hazirla import require

FLAGS={"K19.1":["eyleyici_veya_arac_adi","fiilden_turetim_kaniti"]}
MODES=("bicim","ad","baglam")
# Geliştirme için önceden yazılmış bağlam ipuçları. Hedef ve adın içi taranmaz.
TECH_NOUN=frozenset(("bilgisayar","ekran","uygulama","yazılım","program","sistem","araç",
                     "günlük","dosya","bağlantı","ayar","pencere","grafik","görünüm","veri",
                     "sunucu","sayaç","menü","oturum","donanım","klavye","komut","mod","ağ"))
TECH_VERB=frozenset(("başlat","etkinleştir","yapılandır","yükle","güncelle","çalıştır","tıklat","bağlan"))
PERSON=frozenset(("bey","hanım","kişi","insan","öğretmen","müdür","öğrenci","çocuk","doktor"))
BOUNDARY=frozenset(("ve","veya","ama","fakat","yahut","ancak"))


def lower(word):
    return word.translate(str.maketrans("Iİ","ıi")).lower()


@lru_cache(maxsize=30000)
def unpack(key):
    root,pos,events,end=json.loads(key)
    return root,pos,tuple(v[0] for v in events),end


def nominal(unit):
    if not unit["complete"] or not unit["raw"][:1].isupper():
        return False
    for key in unit["keys"]:
        _,_,tags,end=unpack(key)
        if end in {"NOUN","PROPN"} and not any(t.startswith("CASE_") or
                (t.startswith("POSS_") and t!="POSS_3_SING") for t in tags):
            return True
    return False


def modifier_starts(units,i):
    starts=[]
    for j in range(i-1,-1,-1):
        u=units[j]
        if (u["group"]!=units[i]["group"] or lower(u["raw"]) in BOUNDARY
                or not nominal(u) or u["end"]+1!=units[j+1]["start"]):
            break
        starts.append(u["start"])
    return sorted(starts)


def cues(units,i,first):
    signs=[]
    for step in (-1,1):
        j=first-1 if step==-1 else i+1
        for distance in range(1,7):
            if not 0<=j<len(units):
                break
            u=units[j]
            if u["group"]!=units[i]["group"] or not u["word"] or lower(u["raw"]) in BOUNDARY:
                break
            if u["complete"]:
                for key in u["keys"]:
                    root,pos,_,_=unpack(key)
                    root=lower(root)
                    label=None
                    if pos in ("NOUN","PROPN") and root in PERSON and distance<=2:
                        label="kisi"
                    elif (pos in ("NOUN","PROPN") and root in TECH_NOUN) or (pos=="VERB" and root in TECH_VERB):
                        label="teknik"
                    if label:
                        signs.append(dict(kind=label,index=j,raw=u["raw"],root=root,key=key,distance=distance))
            j+=step
    return signs


def physical(path,raw):
    """Yüzeydeki üçüncü tekil iyelik sonunu kesmeden ve dış çekimden ayır."""
    key=path["key"]
    root,pos,tags,end=unpack(key)
    pieces=path["parts"]
    morph=[v for v in pieces if v["kind"]=="AFFIX"]
    # ZERO_NOUN mantıksal bir geçiştir. Fiziksel ek sırası ayrı izlenir.
    physical_tags=[v["morpheme_id"] for v in morph]
    require("".join(v["surface"] for v in pieces)==raw and pieces[0]["kind"]=="ROOT",raw)
    if tags.count("POSS_3_SING")!=1 or physical_tags.count("POSS_3_SING")!=1:
        return None
    split=physical_tags.index("POSS_3_SING")
    if "V_AGENT" in tags and "V_AGENT" not in physical_tags[:split]:
        return None
    at=tags.index("POSS_3_SING")
    before,outer=tags[:at],tags[at+1:]
    if outer and (not outer[0].startswith("CASE_") or outer[1:] not in ((),("REL_KI_ADJ",))):
        return None
    if before==("V_AGENT",) and pos=="VERB":
        family="dogrudan"
    elif before and before[-1]=="V_AGENT":
        family="ara_fiil" if pos=="VERB" else "addan" if pos=="NOUN" else "ozel_addan" if pos=="PROPN" else "diger"
    elif not before and pos in {"NOUN","PROPN"}:
        family="hazir"
    elif before[-2:]==("V_INHERENT","ZERO_NOUN"):
        family="sifattan"
    else:
        family="diger"
    offset=0
    for part in pieces:
        offset+=len(part["surface"])
        if part.get("morpheme_id")=="POSS_3_SING":
            break
    return dict(key=key,family=family,analysis=path["analysis_id"],lexeme=pieces[0]["lexeme_id"],
                pieces=[v["surface"] for v in pieces],head=raw[:offset],limit=offset,
                tail=[[v["record_id"],v["morpheme_id"],v["surface"]] for v in morph[split:]],
                outer=list(outer),physical_tags=physical_tags,final=end)


def evaluate(rules,units,i,paths):
    u=units[i]
    keys=u["keys"]
    raw=u["raw"]
    pos=u["address"]
    tr=dict(position=pos,raw=raw,start=u["start"],kept=keys,applied=False,
            modes={m:[] for m in MODES},parts=[],starts=[],cues=[],span=None,reason="yol_yok")
    if pos in rules.controls or not u["complete"]:
        tr["reason"]="ayri_kontrol" if pos in rules.controls else "eksik_arama"
        return tr
    if not keys:
        return tr
    if not any("V_AGENT" in unpack(k)[2] or "POSS_3_SING" in unpack(k)[2] for k in keys):
        tr["reason"]="bicim_yok"
        return tr
    # Koşullu dal sorgusu. İki işaretin gerçekten gözlenmesi ayrıca sınanır.
    q=rules.review(pos,keys,FLAGS["K19.1"],source="P453 koşullu biçim")
    require(not q["applied"] and [b["code"] for b in q["branches"]]==["K19.1"],pos)
    form=sorted(q["branches"][0]["compatible"])
    tr["modes"]["bicim"]=form
    if not raw[:1].isupper():
        tr["reason"]="bas_harf"
        return tr
    evidence=[r for p in paths if "POSS_3_SING" in unpack(p["key"])[2]
              and (r:=physical(p,raw)) is not None]
    tr["parts"]=evidence
    starts=modifier_starts(units,i)
    tr["starts"]=starts
    if not evidence or not starts:
        tr["reason"]="iyelik_yok" if not evidence else "niteleyen_yok"
        return tr
    limits={p["limit"] for p in evidence}
    if len(limits)!=1:
        tr["reason"]="sinir_belirsiz"
        return tr
    tr["span"]=[starts[0],u["start"]+next(iter(limits))]
    if not form:
        tr["reason"]="fiil_yolu_yok"
        return tr
    candidates=sorted({p["key"] for p in evidence if p["key"] in form and
                       p["family"] in ("dogrudan","ara_fiil")})
    if not candidates:
        tr["reason"]="ayni_yolda_birlesmedi"
        return tr
    tr["modes"]["ad"]=candidates
    tr["cues"]=cues(units,i,i-len(starts))
    types={v["kind"] for v in tr["cues"]}
    if "kisi" in types:
        tr["reason"]="kisi_rakibi"
    elif "teknik" not in types:
        tr["reason"]="teknik_kanit_yok"
    else:
        tr["modes"]["baglam"]=candidates
        tr["reason"]="arac_destegi"
    return tr
