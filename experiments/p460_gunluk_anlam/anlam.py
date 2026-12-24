"""Sözcüğün görevini ve anlam adayını ayrı izler. Kaynak anahtarı almaz."""
from experiments.p458_belirtisiz_tamlama.bag import good, lower, choices, unpack, sentence_id

TIME={"saat","gün","hafta","ay","yıl","sene","dakika"}
TECH={"dosya","veri","kayıt","belge","rapor","arşiv","tablo","dizin"}
OPS={"görüntüle","aç","kaydet","oku","sil","yükle","indir","aktar","karşılaştır","filtrele"}
ACTIVITY={"gör","incele","denetle","gözle","tekrarla","yenile","güncelle","çalış","yayınla","ölç","gönder"}
THIRD={"POSS_3_SING","POSS_3_PLUR"}
FREQ,LOG,MEASURE,WAIT,OUT="siklik","teknik_kayit","olcu","ertele","kapsam_disi"
MODES=("yerel","ortak","siklik_haric","kosut_haric","sayilan_haric","adlar_haric","esgudum_haric")
MASKS={"siklik_haric":{"siklik"},"kosut_haric":{"kosut_ad"},"sayilan_haric":{"sayilan_ad"},
       "adlar_haric":{"kosut_ad","sayilan_ad"},"esgudum_haric":{"esgudum"}}


def paths(u):
    return [(lower(root),kind,tags,end) for _,root,kind,tags,end in choices(u)] if u else []


def ends(u,kind):
    return any(end==kind for _,_,_,end in paths(u))


def raw(u):
    return lower(u["raw"]) if u else ""


def operation(u):
    return any(kind=="VERB" and root in OPS and (end=="VERB" or "INF_MAK" in tags or "CONV_KEN" in tags)
               for root,kind,tags,end in paths(u))


def time_form(u):
    return any(root in TIME and kind=="NOUN" and tags==("FOR",) and end=="ADJ"
               for root,kind,tags,end in paths(u))


def window(units,i,blocked):
    def at(offset):
        j=i+offset
        if j<0 or j>=len(units):
            return None
        if all(good(u,blocked) and u["group"]==units[i]["group"]
               for u in units[min(i,j):max(i,j)+1]):
            return units[j]
        return None
    return at


def quantity(at):
    a,b,c=at(-1),at(-2),at(-3)
    if raw(a)=="çok" and ends(a,"ADV") and raw(b)=="birden" and any(
            root=="bir" and kind=="NUM" and tags[-1:]==("CASE_ABL",) for root,kind,tags,_ in paths(b)):
        return "birden_cok"
    if not ends(a,"NUM"):
        return None
    if raw(a)=="bir" and ends(a,"DET") and raw(b)=="tek" and ends(b,"ADJ"):
        return "tek_bir"
    if raw(c)=="en" and ends(c,"ADV") and raw(b) in ("az","çok") and ends(b,"ADV"):
        return "sinirli"
    return "belirsiz_bir" if ends(a,"DET") else "sayi"


def nominal(at):
    """X-ler-i / X-ler-den veya [bir] Y Z-si-ni / Z-si-nden. Aynı dış hâl gerekli."""
    if raw(at(1)) not in ("ve","veya","yahut") or not ends(at(1),"CONJ"):
        return None
    j=3 if raw(at(2))=="bir" and ends(at(2),"DET") else 2
    if not any(root in TECH and kind==end=="NOUN" and not tags for root,kind,tags,end in paths(at(j))):
        return None
    cases={ts[-1] for root,kind,ts,end in paths(at(j+1)) if root in {"kaynak","depo","arşiv","dosya"}
           and kind==end=="NOUN" and len(ts)==2 and ts[0] in THIRD and ts[1] in ("CASE_ACC","CASE_ABL")}
    matches={(root,ts[1]) for root,kind,ts,end in paths(at(0)) if kind==end=="NOUN" and
             len(ts)==2 and ts[0]=="NUMBER_PL" and ts[1] in cases}
    if len(matches)!=1:
        return None
    lemma,case=next(iter(matches))
    return dict(kind="kosut_ad",lemma=lemma,case=case,span=[at(i)["address"] for i in range(j+2)])


def context(at):
    u,n,v=at(0),at(1),at(2)
    if not u:
        return None
    event=nominal(at)
    if event:
        return event
    if not time_form(u):
        return None
    q=quantity(at)
    if raw(n)=="olarak" and ("ol","VERB",("CONV_ARAK",),"ADV") in paths(n):
        # "X olarak kaydet" gibi tür/rol ifadelerinden sıklık çıkarma.
        if q or not any(a in ACTIVITY and b=="VERB" for a,b,_,_ in paths(v)):
            return None
        return dict(kind=FREQ,lemma=raw(u),span=[x["address"] for x in (u,n,v)])
    if q=="birden_cok" and (raw(u),"NOUN",(),"NOUN") in paths(u) and any(
            root in OPS and kind=="VERB" and "VOICE_PASS" in tags for root,kind,tags,_ in paths(n)):
        return dict(kind="sayilan_ad",lemma=raw(u),span=[at(i)["address"] for i in range(-2,2)])
    return None


def pair(at,branches):
    """at(0) sol öğe. Baş anahtarları P459'un iki koşullu yolundan gelir."""
    a,h=at(0),at(1)
    if not a or not h:
        return None
    roots={lower(unpack(k)[0]) for k in branches["K03.3"]["head"]}
    tags=[unpack(k)[2] for k in branches["K03.3"]["head"]]
    cases={next((t for t in seq if t.startswith("CASE_")),"yalin") for seq in tags}
    if len(roots)!=1 or len(cases)!=1:
        return None
    head=next(iter(roots))
    return dict(position=h["address"],left=a["address"],lemma=raw(a),head=head,
                case=next(iter(cases)),temporal=time_form(a),quantity=quantity(at),
                action=at(2)["address"] if operation(at(2)) else None,
                parallel=None,chains=[list(seq) for seq in tags])


def coordinate(units,i,pairs,blocked):
    at=window(units,i,blocked)
    if not at(-3) or not at(2) or raw(at(-1)) not in {"ve","veya","yahut"} or not ends(at(-1),"CONJ"):
        return
    a,b=pairs.get(at(-2)["address"]),pairs.get(at(1)["address"])
    if not (a and b and b["action"] and a["temporal"] and b["temporal"] and a["lemma"]==b["lemma"]
            and a["head"]!=b["head"] and {a["head"],b["head"]}<=TECH
            and a["case"]==b["case"]=="CASE_ACC" and any(x in a["chains"] for x in b["chains"])):
        return
    for x,y in ((a,b),(b,a)):
        x["parallel"]=y["position"]
        x["action"]=b["action"]


def prepare(records,prior,blocked):
    texts,events,pairs={},{},{}
    for rec in records:
        units=rec["units"]
        text=sentence_id(units)
        for j,u in enumerate(units):
            k=u["address"]
            texts[k]=text
            if not good(u,blocked):
                continue
            t=prior[k]
            if t["active"] and j and units[j-1]["address"]==t["left"]:
                at=window(units,j-1,blocked)
                p=pair(at,t["branches"])
                if p:
                    pairs[k]=p
                    coordinate(units,j-1,pairs,blocked)
            else:
                e=context(window(units,j,blocked))
                if e:
                    events[k]=e
    # Ad ve sıklık tanıkları, değerlendirilen çiftlerden ayrı tutulur.
    targets=set(pairs)|{p["left"] for p in pairs.values()}
    events={k:e for k,e in events.items() if targets.isdisjoint(e["span"])}
    return texts,events,pairs


def support(p,index):
    texts,events,pairs=index
    k=p["position"]
    def outside(seq):
        found={}
        for a in seq:
            if texts[a]!=texts[k]:
                found.setdefault(texts[a],a)
        return sorted(found.values())
    anchors={role:outside(a for a,e in events.items() if e["kind"]==role
                          and e["lemma"]==p["lemma"])
             for role in ("kosut_ad","sayilan_ad","siklik")}
    others=[q for q in pairs.values() if q["temporal"] and q["head"] in TECH
            and q["lemma"]==p["lemma"] and q["quantity"] in (None,"tek_bir","birden_cok")]
    same=[q for q in others if q["head"]==p["head"]]
    opposite={"tek_bir":"birden_cok","birden_cok":"tek_bir"}.get(p["quantity"])
    return dict(**anchors,
                farkli_hal=outside(q["position"] for q in same if q["case"]!=p["case"]),
                karsit_sayi=outside(q["position"] for q in same if opposite and q["quantity"]==opposite
                                    and q["case"]==p["case"]),
                esgudum=outside(q["position"] for q in others if q["parallel"]))


def choose(p,e):
    if not p["temporal"]:
        return OUT,"zaman_turetimi_yok"
    q=p["quantity"]
    if q in ("sinirli","sayi","belirsiz_bir"):
        if p["head"] in TECH:
            return WAIT,"sure_ve_kayit"
        if q=="belirsiz_bir":
            return WAIT,"belirleyici_ve_sayi"
        return MEASURE,"sure_siniri"
    if p["head"] not in TECH:
        return WAIT,"alan_kaniti_yok"
    if q and not e["karsit_sayi"]:
        return WAIT,"sayinin_kapsami"
    if not (e["kosut_ad"] or e["sayilan_ad"]):
        return WAIT,"bagimsiz_ad_yok"
    if p["parallel"]:
        return LOG,"ortak_eylem"
    if p["action"]:
        return LOG,"teknik_eylem"
    if e["karsit_sayi"] and e["farkli_hal"]:
        return LOG,"karsit_sayi_ve_hal"
    if e["farkli_hal"]:
        return LOG,"farkli_hal"
    return WAIT,"yetersiz_baglam"


def assess(p,index):
    texts,_,_=index
    refs=support(p,index)
    def verdict(remove):
        rest={key:[k for k in group if texts[k] not in remove] for key,group in refs.items()}
        value,why=choose(p,rest)
        return dict(sense=value,reason=why)
    masks={name:{texts[a] for role in roles for a in refs[role]} for name,roles in MASKS.items()}
    # Bir cümlenin farklı kanıt alanları aynı anda çıkarılır.
    witnesses={}
    for group in refs.values():
        for a in group:
            witnesses.setdefault(texts[a],a.split("/")[0])
    masks.update(yerel=set(witnesses),ortak=set())
    stages={mode:verdict(masks[mode]) for mode in MODES}
    removals={sid:verdict({text}) for text,sid in witnesses.items()}
    changed=sorted(s for s,v in removals.items() if v["sense"]!=stages["ortak"]["sense"])
    return dict(pair=p,evidence=refs,stages=stages,without_sentence=removals,changed=changed,
                removed={name:sorted(witnesses[x] for x in values) for name,values in masks.items()})
