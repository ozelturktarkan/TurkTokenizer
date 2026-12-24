"""Sınırlı pilot dilbilgisi. Yalnız metin çözümlemesi alır; soru veya cevap etiketi almaz."""
from functools import lru_cache
import re

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*", re.UNICODE)
SPEAKER, ADDRESSEE = "@speaker", "@addressee"

class Unsupported(ValueError):
    pass

def need(condition, reason):
    if not condition:
        raise Unsupported(reason)

def lower(word):
    return word.replace("İ","i").replace("I","ı").lower()

def who(word):
    if word.get("pos")=="PRON" and word["root"] in ("ben","sen"):
        return SPEAKER if word["root"]=="ben" else ADDRESSEE
    stem=re.split("['’]",word["raw"])[0]
    need(stem[0].isupper() and lower(stem)==word.get("root"), "tekil kişi okunamadı")
    return stem

def participant_label(value):
    return {SPEAKER:"soruyu soran kişi", ADDRESSEE:"yanıt veren kişi"}.get(value,value)

def token_parts(sentences, evidence):
    tokens=iter(evidence["words"])
    parts=[]
    for sentence in sentences:
        words=[]
        for match in WORD.finditer(sentence):
            item=next(tokens,None)
            need(item is not None and item["raw"]==match.group(), "sözcük ve kaynak sınırları farklı")
            words.append(item)
        need(bool(words),"boş cümle")
        parts.append(words)
    need(next(tokens,None) is None,"fazla sözcük")
    return parts

def object_lookup(analyzer):
    @lru_cache(maxsize=64)
    def acc(surface):
        analysis=analyzer.candidates(surface)
        need(analysis["search_complete"],"aday taraması eksik")
        roots={p["root"] for p in analysis["paths"] if p["root_pos"]=="NOUN" and
               p["final_pos"]=="NOUN" and [e[0] for e in p["events"]]==["CASE_ACC"]}
        need(len(roots)==1,"tekil belirtme adayı yok")
        return roots.pop()
    return acc

def transfer(words, acc):
    predicate=words[-1]
    suffixes=predicate.get("suffixes",[])
    negative=suffixes[:1]==["POLARITY_NEG"]
    finite=suffixes[int(negative):]
    need(predicate.get("root")=="ver" and len(finite)==2 and finite[0]=="TAM_PAST",
         "devir eylemi kapsam dışı")
    core=[w for w in words[:-1] if lower(w["raw"]) not in ("sonra","geri")]
    need(len(core)==3,"açık veren, nesne ve alıcı gerekli")
    sender,obj,recipient=core
    need(sender.get("suffixes")==[] and recipient.get("suffixes")==["CASE_DAT"],"veren veya alıcı belirsiz")
    giver,receiver=who(sender),who(recipient)
    agreement={SPEAKER:"AGR_1_SING",ADDRESSEE:"AGR_2_SING"}.get(giver,"AGR_3_SING")
    need(finite[1]==agreement, "özne ve kişi eki uyuşmuyor")
    root=acc(obj["raw"])
    return dict(action="transfer",item=root,giver=giver,recipient=receiver,negated=negative,
                object_surface=obj["raw"],object_reading="P21_CASE_ACC_candidate",
                selected_route=obj["route"],selected_suffixes=obj.get("suffixes"))

def ownership(sentence,words,binding):
    frame=binding["decoded"]
    need(binding["native_status"]=="G0_CONSENSUS" and frame["status"] in ("OVERT_OWNER","NO_OVERT_OWNER"),
         "sahip alanı doğrulanmadı")
    def extract(key):
        atom=frame[key]
        span=atom["source"]
        need(sentence[span["start"]:span["end"]]==atom["raw"],"alan aralığı uyuşmuyor")
        matches=[w for m,w in zip(WORD.finditer(sentence),words,strict=True)
                 if (m.start(),m.end())==(span["start"],span["end"])]
        need(len(matches)==1 and matches[0].get("root"),"alanın kökü belirsiz")
        return matches[0]["root"]
    no_owner=frame["status"]=="NO_OVERT_OWNER"
    need((frame["owner"] is None)==no_owner,"sahip durumu tutarsız")
    return dict(action="owner_field",item=extract("object"),owner=None if no_owner else extract("owner"),
                explicit_owner_state=frame["status"])

def track(sentences,evidence,bindings,acc):
    holders,owners={},{}
    voting_item=None
    trace=[]
    try:
        for sentence,words in zip(sentences,token_parts(sentences,evidence),strict=True):
            low=[lower(w["raw"]) for w in words]
            if words[-1].get("root")=="ver":
                event=transfer(words,acc)
                item=event["item"]
                before=holders.get(item)
                if not event["negated"]:
                    need(before is None or before==event["giver"],"önceki alıcıyla yeni veren uyuşmuyor")
                    holders[item]=event["recipient"]
                event.update(before=before,after=holders.get(item))
            elif len(low)==8 and low[:4]==["bu","oyunda","son","sözü"] and low[5:]==["elinde","tutan","söyler"]:
                voting_item=acc(words[4]["raw"])
                event=dict(action="decision_follows_holder",item=voting_item)
            elif len(low)==4 and low[1:]==["başka","el","değiştirmedi"]:
                need(low[0] in holders and "POLARITY_NEG" in words[-1].get("suffixes",[]),
                     "değişmeyen nesne doğrulanmadı")
                event=dict(action="unchanged",item=low[0],after=holders[low[0]])
            else:
                event=ownership(sentence,words,bindings.get(sentence,{"native_status":"UNKNOWN","decoded":{}}))
                old=owners.get(event["item"])
                if old is None or event["owner"] is not None:
                    owners[event["item"]]=event["owner"]
            trace.append(dict(sentence=sentence,**event))
    except Unsupported as exc:
        return dict(status="UNKNOWN",reason=str(exc),trace=trace,holders={},owners={},decision=None)
    decision=holders.get(voting_item)
    return dict(status="SUPPORTED",trace=trace,holders=holders,owners=owners,decision=decision)

def state_text(state):
    if state["status"]!="SUPPORTED":
        return "Bu metin için izlenebilen tekil bir son durum yok."
    lines=[]
    for item,person in state["holders"].items():
        lines.append(f"{item.capitalize()} şu anda şu kişide: {participant_label(person)}.")
        if person in (SPEAKER,ADDRESSEE):
            lines.append("Yanıt verenin ağzından soruyu soran kişi ‘sen’, yanıt veren kişi ‘ben’dir.")
    for item,owner in state["owners"].items():
        if owner is None:
            lines.append(f"{item.capitalize()} için bir sahip belirtilmedi.")
        else:
            lines.append(f"{item.capitalize()} için belirtilen sahip: {owner}.")
    if state["decision"] is not None:
        lines.append("Oyun kuralına göre son sözü söyleyen: "+participant_label(state["decision"])+".")
    return "\n".join(lines) or "Bu olaydan bir son alıcı belirlenemiyor."
