"""Karar yalnız önerilen iki anahtarı ve doğrulanmış P21 parçalarını görür."""
import json

MODES=("base","adj","noun")


def pair(keys):
    if len(keys)!=2:
        return None
    x,y=map(json.loads,keys)
    if {x[1],y[1]}!={"ADJ","NOUN"} or x[0]!=y[0] or x[2:]!=y[2:]:
        return None
    root,_,events,end=x
    if end!="VERB" or len(events)!=2 or events[1]!=["AGR_3_SING","-"]:
        return None
    if events[0][0] not in ("COP_PAST","COP_COND") or events[0][1]!="VERB":
        return None
    return dict(root=root,cop=events[0][0],keys={x[1]:keys[0],y[1]:keys[1]})


def physical(raw,info,cache):
    if not cache or not cache["complete"]:
        return None
    ids={}
    records={}
    surfaces={}
    for pos,k in info["keys"].items():
        paths=cache["paths"].get(k,[])
        if not paths:
            return None
        lex,regs,forms=set(),set(),set()
        for path in paths:
            parts=path.get("parts",[])
            reg=path.get("registry_analysis",{})
            if len(parts)!=3 or path.get("key")!=k or [p["kind"] for p in parts]!=["ROOT","AFFIX","AFFIX"]:
                return None
            head=parts[0]
            if (not reg.get("lexeme_id") or head.get("lexeme_id")!=reg["lexeme_id"]
                or head.get("root_pos")!=pos or "".join(p["surface"] for p in parts)!=raw):
                return None
            events=[p.get("morpheme_id") for p in parts[1:]]
            ids_seq=[p.get("record_id") for p in parts[1:]]
            if (events!=[info["cop"],"AGR_3_SING"] or reg.get("morpheme_ids")!=events
                    or not all(ids_seq) or ids_seq!=reg.get("record_ids")):
                return None
            lex.add(reg["lexeme_id"])
            regs.add(tuple(ids_seq))
            forms.add(tuple(p["surface"] for p in parts))
        ids[pos]=sorted(lex)
        records[pos]=sorted(regs)
        surfaces[pos]=forms
    if surfaces["NOUN"]!=surfaces["ADJ"] or set(ids["NOUN"])&set(ids["ADJ"]):
        return None
    return dict(lexemes=ids,records=records,equal_records=records["ADJ"]==records["NOUN"])


def views(raw,keys,cache):
    info=pair(keys)
    proof=physical(raw,info,cache) if info else None
    modes={m:list(keys) for m in MODES}
    if proof:
        for m in MODES[1:]:
            modes[m]=[info["keys"][m.upper()]]
    return dict(pair=info,proof=proof,modes=modes)
