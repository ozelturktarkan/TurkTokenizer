"""P143: okuma, yalnız donmuş adaylar ve cümledeki kaynak konumlarından kurulur."""

FRAMES = {
    ("ver", ("TAM_PAST","AGR_1_SING")): ("transfer","speaker"),
    ("ver", ("TAM_PAST","AGR_2_SING")): ("transfer","addressee"),
    ("bozul", ("TAM_PAST","AGR_3_SING")): ("break",None),
    ("boz", ("VOICE_PASS","TAM_PAST","AGR_3_SING")): ("break",None),
    ("kaybol", ("TAM_PAST","AGR_3_SING")): ("go_missing",None),
}
PERSON={"ben":"speaker","sen":"addressee","o":"third"}
POSSESSIVE={"POSS_2_SING":"addressee","POSS_3_SING":"third"}
SUBJECT="subject"
OBJECT="object"

def noun_reading(path):
    if path["pos"]!="NOUN":
        return None
    endings=tuple(path["events"])
    if path["root_pos"]=="ADJ" and endings[:1]==("ZERO_NOUN",):
        endings=endings[1:]
    elif path["root_pos"]!="NOUN":
        return None
    if not endings or any(e not in (*POSSESSIVE,"CASE_ACC") for e in endings):
        return None
    return endings

def person_readings(token,case):
    people=set()
    for p in token["paths"]:
        if p["events"]!=case:
            continue
        if p["pos"]=="PRON" and p["root"] in PERSON:
            people.add(PERSON[p["root"]])
        if p["pos"]=="PROPN" and "'" in token["raw"]:
            people.add(token["raw"].split("'")[0])
    return people

def entities(tokens,nominal_indices,predicate,frame,giver):
    for target in nominal_indices:
        others=set(nominal_indices)-{target}
        for path in tokens[target]["paths"]:
            ending=noun_reading(path)
            if not ending: continue
            acc=ending[-1]=="CASE_ACC"
            if frame!="unknown" and acc!=(frame=="transfer"): continue
            poss=next((POSSESSIVE[e] for e in ending if e in POSSESSIVE),"unstated")
            genifiers=[None]
            if target-1 in others and poss in person_readings(tokens[target-1],["CASE_GEN"]):
                genifiers.append(target-1)
            for gen in genifiers:
                free=sorted(others-{gen})
                if frame=="transfer":
                    assignments=[]
                    if len(free) in (1,2):
                        for rec in free:
                            left=list(set(free)-{rec})
                            if left and giver not in person_readings(tokens[left[0]],[]): continue
                            for receiver in person_readings(tokens[rec],["CASE_DAT"]):
                                assignments.append((receiver,rec,left[0] if left else None))
                else:
                    assignments=[] if free else [(None,None,None)]
                for receiver,rec,sender in assignments:
                    yield dict(item=path["root"],target=tokens[target]["raw"],target_index=target,
                        event=frame,role="unknown" if frame=="unknown" else OBJECT if acc else SUBJECT,
                        giver=giver,recipient=receiver,ending=ending,owner=poss,
                        target_key=path["key"],genitive_index=gen,recipient_index=rec,
                        predicate_index=predicate,explicit_giver_index=sender)

def resolve(tokens):
    if not tokens or not all(t["complete"] for t in tokens):
        return dict(status="unsupported",readings=[],paths=[])
    frames=set()
    for i,t in enumerate(tokens):
        for p in t["paths"]:
            if p["pos"]=="VERB":
                f=FRAMES.get((p["root"],tuple(p["events"])))
                if f: frames.add((i,*f))
    if len(tokens)==1 and not frames:
        frames.add((None,"unknown",None))
    paths=[]
    for index,frame,giver in sorted(frames):
        nominal=[j for j in range(len(tokens)) if j!=index]
        paths.extend(entities(tokens,nominal,index,frame,giver))
    fields=("item","target","target_index","event","role","giver","recipient","ending","owner")
    projected={}
    for path in paths:
        key=tuple(path[f] for f in fields)
        projected[key]={f:path[f] for f in fields}
    readings=list(projected.values())
    return dict(status="resolved" if len(readings)==1 else "ambiguous" if readings else "unsupported",
                readings=readings,paths=paths)

def render_state(result):
    readings=result["readings"]
    if not readings:
        return "Olay ve roller bu çözümleyicinin kapsamı dışında."
    labels={"unknown":"belirlenemiyor","transfer":"verme","break":"bozulma","go_missing":"kaybolma",
            "speaker":"cümleyi söyleyen kişi","addressee":"cümlede hitap edilen kişi",
            "third":"üçüncü kişi; kimliği verilmemiş","unstated":"sahip bilgisi verilmemiş",
            OBJECT:"nesne",SUBJECT:"özne","CASE_ACC":"belirtme","POSS_2_SING":"ikinci tekil kişi iyeliği",
            "POSS_3_SING":"üçüncü tekil kişi iyeliği"}
    def alternatives(key):
        return " veya ".join(labels.get(x,x) for x in dict.fromkeys(r[key] for r in readings) if x is not None)
    suffixes=list(dict.fromkeys(" + ".join(labels[e] for e in r["ending"]) for r in readings))
    lines=["Olay: "+alternatives("event"),"Varlık: "+alternatives("item"),"Olaydaki görevi: "+alternatives("role"),
           "Ekin mümkün işlevi: "+" veya ".join(suffixes)]
    if alternatives("giver"):lines.append("Veren: "+alternatives("giver"))
    if alternatives("recipient"):lines.append("Alan: "+alternatives("recipient"))
    lines.append("Sahiplik: "+alternatives("owner"))
    return "\n".join(lines)
