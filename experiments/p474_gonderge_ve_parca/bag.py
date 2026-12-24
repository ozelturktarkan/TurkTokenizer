"""Ham sözcükler, P21 adayları ve aynı belgenin kesintisiz önceki cümleleri."""
from experiments.p472_yuklem_niteleme.bag import at, lower, nouns, paths, unpack

FLAGS = {
    "K02.1":["belirli_gonderge","ad_veya_unvan_bagi"],
    "K02.2":["tur_gondergesi","ad_cekimi"],
    "K06.1":["butun_tekil_gondergeli","parca_butune_bagli","hedef_tamlanan"],
    "K06.2":["parca_ayri_nesne","hedef_belirtili_nesne"],
}
TITLES = {"başkan","başkanı","müdür","müdürü","yardımcısı","bakan","milletvekili","albay",
          "tekstilci","profesör","avukat","doktor","öğretmen","başbakan","sayın","vali","general","yazar"}
HEADS = {"vakfı","derneği","üniversitesi","müzesi","gazetesi","hastanesi","şirketi","bankası","okulu"}
PARTS = {"bölüm","kısım","parça","pay","kesim","dilim"}
TRANSITIVE = {"seç","genişle","genişlet","gör","daral","daralt","kullan","küçül","küçült","sil","izle",
              "gizle","ver","göster","taşı","gönder","değiştir","kaldır","al","ayır","kapat","oku","aç"}
SKIP = {"daha","fazla","az","iyice","kimse","hiç","yeniden","iç","hemen","tekrar","şimdi","lütfen"}


def word(u):
    return lower(u["raw"]).replace("’","'")


def cap(u):
    return u["word"] and u["raw"][:1].isupper() and word(u).split("'")[0].isalpha()


def roots(u,pos):
    return [k for k in paths(u) if unpack(k)[1]==pos and unpack(k)[3]==pos]


def tagged(u,t):
    return any(t in unpack(k)[2] for k in paths(u))


def window(book,sid):
    doc,n = sid.rsplit(".",1)
    for delta in range(1,5):
        old = book.get(doc+"."+str(int(n)-delta))
        if old is None:
            break
        yield old


def titled(seq,i):
    for j,h in ((i-1,i-2),(i+1,i-1)):
        if not at(seq,i,h) or not at(seq,i,j):
            continue
        if word(seq[h]) not in TITLES or not cap(seq[j]) or not cap(seq[i]):
            continue
        if not seq[h]["raw"][:1].isupper() and word(seq[h])!="milletvekili":
            continue
        end = max(j,i)+1
        if at(seq,i,end) and word(seq[end]) in HEADS:
            continue
        if roots(seq[j],"PROPN") or roots(seq[i],"PROPN"):
            return seq[j],seq[h]


def named(seq,i,history):
    u = seq[i]
    if not cap(u) or word(u) in TITLES|HEADS:
        return
    if at(seq,i,i+1) and word(seq[i+1]) in HEADS:
        return
    pair = titled(seq,i)
    if pair:
        return "unvan",*pair
    if (at(seq,i,i-1) and cap(seq[i-1]) and roots(seq[i-1],"PROPN") and
        "'" in word(u) and at(seq,i,i+1) and word(seq[i+1]) in {"ait","göre","karşı","rağmen"}):
        return "ad çifti",seq[i-1],None
    if (not roots(u,"PROPN") or not at(seq,i,i+1) or seq[i+1]["raw"]!=","
            or not any(unpack(k)[0] in {"de","söyle","anlat","belirt","bildir","konuş","açıkla","hatırlat"}
                       for x in seq[i+1:] for k in paths(x) if unpack(k)[1]=="VERB")):
        return
    found = {}
    for prev in history:
        for j,x in enumerate(prev):
            if word(x)!=word(u) or not cap(x):
                continue
            pair = titled(prev,j)
            if pair and pair[0] is prev[j-1]:
                found.setdefault(word(pair[0]),(x,pair[0]))
    if len(found)==1:
        return "tekrar",*next(iter(found.values()))


def common(seq,i):
    u = seq[i]
    if not cap(u) or word(u) in TITLES|HEADS or not at(seq,i,i+1):
        return
    if i and seq[i-1]["raw"] not in {'"',"“","-","—",":","."}:
        return
    x = seq[i+1]
    if not paths(x) or cap(x):
        return
    plain = [k for k in roots(u,"NOUN") if not unpack(k)[2]]
    if not plain:
        return
    # İkinci adın iyelik eki veya çoğul adı niteleyen malzeme.
    nominal = any("POSS_3_SING" in unpack(k)[2] or "POSS_3_PLUR" in unpack(k)[2]
                  for k in nouns(x))
    material = any(unpack(k)[0] in {"çelik","demir","cam","taş","tahta","bakır","plastik","ahşap"} for k in plain)
    weather = {"yağmur":{"yağ","din"},"kar":{"yağ","eri"},"güneş":{"doğ","bat"},"rüzgar":{"es"}}
    predicates = {unpack(k)[0] for k in paths(x) if unpack(k)[1]=="VERB"}
    process = any(predicates & weather.get(unpack(k)[0],set()) for k in plain)
    request = word(x)=="için" or (bool(predicates & {"iste","et","yap","al","ver"}) and
              word(u) in {"yardım","iş","destek","izin","haber","bilgi","karar","cevap"})
    if nominal or (material and tagged(x,"NUMBER_PL")) or process or request:
        return plain,x


def part_keys(u,tag):
    return [k for k in roots(u,"NOUN") if unpack(k)[0] in PARTS and unpack(k)[2]==(tag,)]


def action(u):
    for k in paths(u):
        root,pos,t,end = unpack(k)
        if root not in TRANSITIVE or pos!="VERB" or "VOICE_PASS" in t:
            continue
        if root in {"daral","küçül","genişle"} and "VOICE_CAUS" not in t:
            continue
        if any(x.startswith(("PART_","CONV_","VN_","INF_","TAM_")) for x in t):
            return True
    return False


def object_head(seq,i):
    bridge = None
    for j in range(i+1,min(i+6,len(seq))):
        if not at(seq,i,j):
            break
        u = seq[j]
        if word(u) in {"ve","veya","yahut"} and at(seq,i,j+1) and tagged(seq[j+1],"CASE_ACC"):
            bridge = seq[j+1]
            continue
        if u is bridge or word(u) in SKIP or (tagged(u,"CASE_LOC") and not action(u)):
            continue
        if not action(u):
            break
        if at(seq,i,j+2) and at(seq,i,j+1) and word(seq[j+1]) in {"ve","veya"} and action(seq[j+2]):
            return u,seq[j+2]
        if (at(seq,i,j+1) and action(seq[j+1]) and
                any("CONV_ARAK" in unpack(k)[2] for k in paths(u))):
            return seq[j+1],u
        return u,bridge


def whole(seq,i,history):
    if i<1 or not at(seq,i,i-1):
        return
    prev = seq[i-1]
    if word(prev)=="bir" and at(seq,i,i-2) and tagged(seq[i-2],"CASE_GEN"):
        return "açık",seq[i-2],None
    if word(prev) not in {"bir","önemli","büyük","küçük","kesirli","kalan","diğer"}:
        return
    # Aynı cümlede ilk başın açık tamlayanı daha uzaktaki bir adın önüne geçer.
    if at(seq,i,i+1) and word(seq[i+1]) in {"ise","de","da"}:
        for j in range(i-2,1,-1):
            if (at(seq,i,j) and at(seq,i,j-2) and part_keys(seq[j],"POSS_3_SING")
                    and at(seq,i,j-1) and word(seq[j-1])=="bir" and tagged(seq[j-2],"CASE_GEN")):
                return "örtük",seq[j-2],seq[j]
    if word(prev)=="kesirli" and at(seq,i,0) and nouns(seq[0]) and any(
            word(z) in {"değilse","ise","olursa"} for z in seq[1:i-1]):
        return "örtük",seq[0],prev
    if not history:
        return
    earlier = history[0]
    lead = word(seq[0])
    if lead in {"ancak","oysa","fakat"} and at(seq,i,0):
        for j in range(2,len(earlier)):
            if (at(earlier,j,j-2) and at(earlier,j,j-1) and part_keys(earlier[j],"POSS_3_SING") and word(earlier[j-1])=="bir"
                    and tagged(earlier[j-2],"CASE_GEN")):
                return "örtük",earlier[j-2],earlier[j]
    if lead in {"kimi","bazıları","bunlar","onlar"} and at(seq,i,0):
        cues = [x for x in earlier if any(unpack(k)[0] in {"başvuru","mektup","posta","ileti","aday","kişi","öğrenci"}
                                        for k in nouns(x))]
        if len(cues)==1:
            return "örtük",cues[0],seq[0]
    if i==1 and at(seq,i,0) and lead in {"önemli","büyük","küçük","bir","kalan"}:
        groups = [(x,earlier[j-1]) for j,x in enumerate(earlier) if j and at(earlier,j,j-1) and
                  any(unpack(k)[0] in {"grup","ekip","topluluk","takım"} and "POSS_3_SING" in unpack(k)[2]
                      for k in nouns(x)) and nouns(earlier[j-1])]
        if len(groups)==1:
            return "örtük",*groups[0]
        candidates = [x for x in earlier if any(unpack(k)[2]==("NUMBER_PL",) for k in nouns(x))]
        if len(candidates)==1:
            return "örtük",candidates[0],prev


def inspect(seq,i,history,rules):
    u = seq[i]
    result = dict(position=u["address"],raw=u["raw"],kept=u["keys"],applied=False,
                  branch=None,kind=None,anchor=None,bridge=None,signals=[],supported=[],
                  missing_links=[],reason="bağlam yetersiz")
    if not u["word"] or not u["complete"] or u["group"] is None or u["address"] in rules.controls:
        return result

    def connect(b,kind,choices,x,y=None):
        signals = FLAGS[b]
        supported = []
        if paths(u):
            gate = rules.review(u["address"],paths(u),signals,source="P474 · gönderge")
            if gate["applied"] or [v["code"] for v in gate["branches"]]!=[b]:
                raise ValueError(b)
            supported = sorted(set(gate["compatible"]) & set(choices))
        missing = [v["address"] for v in (x,y) if v and not paths(v)]
        return dict(result,branch=b,kind=kind,anchor=x["address"],bridge=y["address"] if y else None,
                    signals=signals,supported=supported,missing_links=missing,
                    reason=kind if supported else "bağlam var, hedef yolu eksik")

    possess,acc = part_keys(u,"POSS_3_SING"),part_keys(u,"CASE_ACC")
    if possess or acc:
        owner = whole(seq,i,history)
        head = object_head(seq,i)
        if owner and head:
            return dict(result,reason="bütün ve nesne kanıtları çatışıyor")
        if owner:
            kind,x,y = owner
            return connect("K06.1",kind,possess,x,y)
        if head:
            return connect("K06.2","nesne",acc,*head)
        return result
    person = named(seq,i,history)
    if person:
        kind,x,y = person
        return connect("K02.1",kind,roots(u,"PROPN"),x,y)
    general = common(seq,i)
    if general:
        choices,x = general
        return connect("K02.2","tür",choices,x)
    return result
