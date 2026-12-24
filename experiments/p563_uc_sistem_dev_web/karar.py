"""Kaynak hizası ve değerlendirme. Kayıtlar üç sistemin çıktısı kapandıktan sonra okunur."""
import json
from experiments.p225_blind_paths.score import outcome,prediction
from experiments.p543_kontrollu_a3.dosya import require
from .hazirla import ARMS,pack
from .veri import address

def canonical(key):
    return pack(json.loads(key) if isinstance(key,str) else key) if key is not None else None

def archived_web(spans):
    result=[]
    for s in spans:
        item={k:s[k] for k in ("start","end","route")}
        if s["route"]=="MORPH":
            item.update(ids=s["ids"],key=json.loads(s["chosen"]))
        result.append(item)
    return result

def dev_snapshot(s):
    return dict(start=s["start"],key=s["chosen"],route=s["route"],ids=s["ids"])

def dev_state(accepted,resolved,chosen,gold):
    if not accepted:
        return "bpe"
    if not resolved:
        return "unknown"
    return "correct" if chosen==gold else "wrong"

def evidence(s,key):
    if not s or key is None or s["complete"] is None:
        return "unresolved_or_unaligned"
    if key in s["keys"]:
        return "present"
    return "absent" if s["complete"] else "incomplete"

def decision(s,parts,route,status,root,gold,physical):
    # Yalnız tam hizalı sözcüğün seçilen fiziksel yolu ret denetimine girer.
    proposed=bool(s and s["chosen"] and s["chosen_ids"])
    match=bool(proposed and gold and s["chosen"]==gold and (physical is None or s["chosen_ids"]==physical))
    rejected=bool(status=="bpe" and match)
    ids=[v for piece in parts for v in piece["ids"]]
    return dict(state=status,root=root,route=route,choice=s["chosen"] if s else None,
                reason=s["reason"] if s else "MULTI_SPAN",prob=s["prob"] if s else None,
                risk=s["risk"] if s else None,proposal_match=match,correct_rejected=rejected,
                threshold_rejected=bool(rejected and s["reason"] in ("P562_NO_THRESHOLD","P562_BELOW_THRESHOLD")),
                part_morph=bool(not s and any(x["route"]=="MORPH" for x in parts)),
                ids=ids,chosen_ids=s["chosen_ids"] if s else None)

def dev_one(row,spans,arm):
    past=row["P185"]
    if row["runtime_status"]=="SPLIT_SOURCE_TOKEN":
        pieces=[spans[i] for i in row["overlapping_units"]]
        if arm=="P185":
            require(past["state"]=="split" and past["parts"]==[dev_snapshot(s) for s in pieces]
                    and past["partial"]==any(s["route"]=="MORPH" for s in pieces),row["id"]+" DEV bölünme")
        return decision(None,pieces,"SPLIT","split",None,None,None)
    s=spans[row["unit"]]
    require((s["start"],s["end"])==(row["start"],row["end"]),row["id"]+" DEV sınır")
    gold=row["gold_key"] if row["source_label_resolved"] else None
    status=dev_state(s["route"]=="MORPH",row["source_label_resolved"],s["chosen"],gold)
    require(evidence(s,gold)==row["a1"],row["id"]+" DEV aday desteği")
    if arm=="P185":
        require(all(past[k]==v for k,v in dev_snapshot(s).items()) and past["state"]==status
                and past["reason"]==s["reason"],f"{row['id']}/{row['token']} P250 yeniden üretim")
    return decision(s,[s],s["route"],status,None,gold,None)

def web_one(row,spans,compact,arm):
    p=prediction(compact,row)
    root=outcome(p,row,"root")
    full=outcome(p,row,"full")
    if arm=="P185":
        require(p==row["P185"] and root==row["root_pair"][1] and full==row["full_pair"][1],
                row["sentence"]+" P225 yeniden üretim")
    pieces=[s for s in spans if s["start"]<row["end"] and s["end"]>row["start"]]
    s=pieces[0] if len(pieces)==1 and (pieces[0]["start"],pieces[0]["end"])==(row["start"],row["end"]) else None
    gold=canonical(row["key"]) if row["full_ids"] is not None else None
    v=decision(s,pieces,p["route"],"unknown" if full=="unresolved" else full,
               "unknown" if root=="unresolved" else root,gold,row["full_ids"])
    return v,evidence(s,gold)

def sentence(panel,doc,outputs,refs,archived=None):
    sid=doc["sentence"]
    text=doc["text"]
    dev=panel=="DEV"
    if not dev:
        compact={a:archived_web(outputs[a]["spans"]) for a in ARMS}
        require(archived==compact["P185"],sid+" P185 web sınır ve kabul kimliği")
    for w in refs:
        lo,hi=w["start"],w["end"]
        code=address(panel,sid,lo,hi)
        require(w["raw"]==text[lo:hi] and 0<=lo<hi<=len(text) and w["document"]==doc["document"],code)
        if dev:
            gold=w["gold_key"] if w["source_label_resolved"] else None
            states={a:dev_one(w,outputs[a]["spans"],a) for a in ARMS}
            a1=w["a1"]
            known=w["source_label_resolved"]
        else:
            gold=canonical(w["key"]) if w["full_ids"] is not None else None
            known=w["full_ids"] is not None
            states={}
            for a in ARMS:
                states[a],a1=web_one(w,outputs[a]["spans"],compact[a],a)
        for a,v in states.items():
            require(v["state"]!="correct" or v["proposal_match"],code+" kabul tutarlılığı")
        yield dict(address=code,panel=panel,sentence=sid,document=doc["document"],start=lo,end=hi,
                   token=w.get("token"),raw=w["raw"],reference=gold,full_ids=w.get("full_ids"),known=known,
                   root_known=not dev and w["root_id"] is not None,root_id=w.get("root_id"),root_key=w.get("root_key"),
                   a1=a1,states=states)

def panel_case(row,ref):
    code=row["address"]
    old=row["states"]["P185"]
    require(all(row[k]==ref[k] for k in ("panel","sentence","raw","document","reference"))
            and ref["web_ids"]==row["full_ids"] and old["choice"]==ref["p185"] and old["ids"]==ref["ids"]
            and old["route"]=="MORPH" and (old["state"]=="correct")==(ref["subset"]=="original"),
            code+" P185 paneli")
    expected=ref["expected_ids"]
    target=ref["subset"]!="open"
    result=dict(address=code,panel=row["panel"],document=row["document"],raw=row["raw"],
                context=ref["context"],subset=ref["subset"],historical_hit=target,
                reference=row["reference"],historical_choice=ref["proposed"],historical_ids=expected)
    for arm,v in row["states"].items():
        correct=v["state"]=="correct"
        group=("retained" if correct else "lost_bpe" if v["state"]=="bpe" else "lost_wrong") if target else (
               "recovered" if correct else "open_bpe" if v["state"]=="bpe" else "open_wrong")
        result.update({arm+"_"+k:v[k] for k in ("state","choice","reason","proposal_match","route","ids","prob")})
        result[arm+"_result"]=group
        result[arm+"_same_ids"]=bool(target and correct and v["ids"]==expected)
        result[arm+"_right_bpe"]=v["correct_rejected"]
    return result
