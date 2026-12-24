"""Kişi kanıtı ile aynı aday yolundaki görev göstergelerini karşılaştır."""
from experiments.p453_arac_adi.bag import lower, unpack

FLAGS = {
    "K05.5": ["ikinci_tekil_sahip","hedef_tamlanan"],
    "K09.1": ["konusan_eyleyici","istek_kipi_bagi"],
    "K09.2": ["ad_yuklemi","ozne_birinci_tekil"],
    "K09.5": ["hedef_tamlanan","konusan_sahip"],
}
PERSON = {"sen":("K05.5","POSS_2_SING"),"ben":("K09.5","POSS_1_SING")}


def features(key):
    root,pos,tags,end = unpack(key)
    if end=="VERB" and tags[-2:]==("TAM_OPT","AGR_1_SING"):
        return "K09.1"
    if (end=="VERB" and pos in ("NOUN","ADJ","PROPN") and len(tags)>=2 and
            tags[-1]=="AGR_1_SING" and tags[-2] in ("COP_PRESENT","COP_PAST","COP_EVID")):
        return "K09.2"
    if end in ("NOUN","ADJ","PROPN","PRON"):
        for code,tag in PERSON.values():
            if tag in tags:
                return code
    return None


def candidates(unit):
    return unit["keys"] if unit["complete"] and unit["group"] is not None else []


def neighbors(seq,i,step):
    for j in range(i+step,i+step*7,step):
        if not 0<=j<len(seq) or seq[j]["group"]!=seq[i]["group"] or not seq[j]["word"]:
            break
        yield j


def subject(seq,i):
    for j in neighbors(seq,i,-1):
        unit = seq[j]
        if lower(unit["raw"]) in ("ve","ama","fakat","diye","ki"):
            break
        keys = candidates(unit)
        if any(unpack(k)==("ben","PRON",(),"PRON") for k in keys):
            return j
        if keys and all(unpack(k)[3]=="VERB" for k in keys):
            break
    return None


def mood(seq,i,opts):
    left = list(neighbors(seq,i,-1))
    right = list(neighbors(seq,i,1))
    previous = lower(seq[left[0]]["raw"]) if left else ""
    following = lower(seq[right[0]]["raw"]) if right else ""
    if any("POLARITY_NEG" in unpack(k)[2] for k in opts):
        return "olumsuz istek", i
    if previous in ("ne","nasıl","zorunda","hiç","hemen"):
        return "soru veya eylem çerçevesi", left[0]
    if following in ("mı","mi","mu","mü","diye","ki","bari"):
        return "soru veya yan cümle", right[0]
    if any(unpack(k)[1:]==("NOUN",(),"NOUN") for k in candidates(seq[i])):
        return None
    if any(any(unpack(k)[2][-1:]==("CASE_ACC",) for k in candidates(seq[j])) for j in left[:2]):
        return "yakın nesne", next(j for j in left[:2] if any(
            unpack(k)[2][-1:]==("CASE_ACC",) for k in candidates(seq[j])))
    if left and following not in ("da","de") and any(unpack(k)[3] in ("NOUN","ADJ") for k in candidates(seq[left[0]])):
        if any(unpack(k)[0]=="ol" for k in opts):
            return "ad veya sıfat ve ol-",left[0]
    # Aynı sıralı yapıdaki diğer istek kipi yalnız bir virgül ötede olabilir.
    for delta in (-2,2):
        j = i+delta
        if (0<=j<len(seq) and seq[i+delta//2]["raw"]=="," and
                seq[j]["group"]==seq[i]["group"]==seq[i+delta//2]["group"] and
                any(features(k)=="K09.1" for k in candidates(seq[j]))):
            return "sıralı istek",j
    return None


def inspect(seq,i,pairs,rules):
    u = seq[i]
    forms = {b:[] for b in FLAGS}
    for k in candidates(u):
        tag = features(k)
        if tag:
            forms[tag].append(k)
    trace = dict(position=u["address"],raw=u["raw"],kept=u["keys"],forms=forms,
                 branch=None,anchor=None,supported=[],reason="kanıt yok",applied=False)
    if not any(forms.values()):
        return trace
    links = {}
    for left,right,owner,head in pairs:
        if right!=i or not 0<=left<i or owner not in candidates(seq[left]):
            continue
        lemma,kind,tags,end = unpack(owner)
        if lemma not in PERSON or kind!=end or end!="PRON" or tags!=("CASE_GEN",):
            continue
        code, _ = PERSON[lemma]
        if head in forms[code] and all(w["word"] and w["group"]==u["group"] for w in seq[left:i]):
            links.setdefault((code,left),[]).append(head)
    def choose(b,at,keys,why):
        gate = rules.review(u["address"],u["keys"],FLAGS[b],source="P467 · kişi")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[b]:
            raise ValueError(b)
        valid = sorted(set(keys)&set(gate["compatible"]))
        if not valid:
            raise ValueError("İşaret ve aday uyuşmuyor")
        return dict(trace, branch=b, anchor=at, supported=valid, reason=why)
    if len(links)==1:
        (b,j),keys = next(iter(links.items()))
        return choose(b,j,keys,"ilgi hâlli kişi zamiri ve uyumlu baş")
    if links:
        return dict(trace,reason="rakip sahipler")
    opt, cop = forms["K09.1"], forms["K09.2"]
    evidence = mood(seq,i,opt) if opt else None
    if evidence:
        return choose("K09.1",evidence[1],opt,evidence[0])
    ben = subject(seq,i) if cop else None
    if ben is not None and not opt:
        return choose("K09.2",ben,cop,"aynı tümcede ben ve ek fiil")
    if forms["K09.5"] and 0<i<len(seq)-2 and all(
            w["word"] and w["group"]==u["group"] for w in seq[i-1:i+3]):
        before = any(unpack(k)[2][-1:]==("VN_MA",) for k in candidates(seq[i-1]))
        particle = lower(seq[i+1]["raw"]) in ("da","de")
        finite = any(unpack(k)[3]=="VERB" and unpack(k)[2][-1:]==("AGR_3_SING",)
                     and "POLARITY_NEG" in unpack(k)[2] for k in candidates(seq[i+2]))
        if before and particle and finite:
            return choose("K09.5",i+2,forms["K09.5"],"örtük sahip varsayımı")
    return trace
