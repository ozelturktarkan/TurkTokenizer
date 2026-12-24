"""Kararlı adayları koru. Yalnız belgeli ek çiftlerinde ek bir görünüm oluştur."""
import json
from collections import defaultdict
from experiments.p506_kok_turetme_siniri.bag import CORE,EXTENDED,VOWELS,fold,key

FAMILY={"N_NESS_PLACE":"iiE","A_NESS":"siE"}
HARD=[dict(field="next_starts_with",op="in",value=["CONSONANT","END"])]
SOFT=[dict(field="next_starts_with",op="eq",value="VOWEL")]
HARMONY={"ı":"aı","i":"ei","u":"ou","ü":"öü"}


def catalog(records):
    """Eşleme anahtarı ek olayı, sınıf ve ünlüdür. Kimlikler tablodan gelir."""
    groups=defaultdict(list)
    ids=set()
    for row in records:
        mids=row["morpheme_ids"]
        if not set(mids).intersection(FAMILY):
            continue
        if len(mids)!=1 or row["id"] in ids:
            raise ValueError("Ek kimliği veya olay sayısı")
        ids.add(row["id"])
        mid=mids[0]
        suffix=row["surface"]
        if (len(suffix)!=3 or suffix[0]!="l" or suffix[1] not in HARMONY or suffix[2] not in "kğ"
                or row["class_tag"]!=FAMILY[mid] or row["record_kind"]!="suffix" or row["is_zero"]
                or row["output_pos"]!=["NOUN"] or row["template"]!="lI"+suffix[-1]
                or row["realization_pattern"]!=row["template"]
                or row["right_constraints"]!=(SOFT if suffix.endswith("ğ") else HARD)):
            raise ValueError("Kayıt türü veya devam koşulu "+row["id"])
        groups[mid,suffix[1]].append(row)
    pairs={}
    for (mid,vowel),items in sorted(groups.items()):
        by={v["surface"][-1]:v for v in items}
        if len(items)!=2 or set(by)!={"k","ğ"}:
            raise ValueError("Eksik veya yinelenen ek çifti")
        firm,soft=by["k"],by["ğ"]
        if (not firm["input_pos"] or set(firm["input_pos"])!=set(soft["input_pos"])
                or any({v["last_vowel"] for v in r["phonological_contexts"]}!=set(HARMONY[vowel])
                       for r in items)
                or {key(v) for v in firm["phonological_contexts"]}!=
                   {key(v) for v in soft["phonological_contexts"]}):
            raise ValueError("Tür veya ünlü uyumu")
        pair=dict(mid=mid,family=FAMILY[mid],hard_id=firm["id"],soft_id=soft["id"],
                  hard=firm["surface"],soft=soft["surface"],inputs=firm["input_pos"],output="NOUN",
                  vowels=HARMONY[vowel],hard_next="CONSONANT | END",soft_next="VOWEL")
        pairs[soft["id"]]=pair
    return pairs


def inspect_path(raw,path,pairs,lexicon):
    """Özgün anahtar, kayıt ve yüzey sabit kalır. Sınıra kadarki olaylar tüketilir."""
    root,kind,events,end=json.loads(path["key"])
    if not any(mid in FAMILY for mid,_ in events):
        return []
    pieces=path["parts"]
    if (kind=="PROPN" or path.get("inherited_events") or not pieces or pieces[0]["kind"]!="ROOT"
            or any(v["kind"]!="AFFIX" for v in pieces[1:]) or "".join(p["surface"] for p in pieces)!=raw):
        return []
    analysis=path["registry_analysis"]
    if ([p["record_id"] for p in pieces[1:]]!=list(analysis["record_ids"]) or
            [p["morpheme_id"] for p in pieces[1:]]!=list(analysis["morpheme_ids"])):
        return []
    found=[]
    stem=pieces[0]["surface"]
    typ=kind
    slot=1
    extended=False
    for j,(mid,out) in enumerate(events):
        if mid in CORE:
            if out!=CORE[mid]:
                break
        elif out in EXTENDED.get(mid,set()):
            extended=True
        else:
            break
        if mid=="ZERO_NOUN":
            if not j or typ!="ADJ":
                break
            typ=out
            continue
        if slot>=len(pieces):
            break
        piece=pieces[slot]
        if piece["morpheme_id"]!=mid or not piece["surface"]:
            break
        slot+=1
        base=stem
        stem+=piece["surface"]
        before=typ
        typ=out
        if mid not in FAMILY:
            continue
        rid=piece["record_id"]
        pair=pairs.get(rid)
        rest=raw[len(stem):]
        nxt=fold(rest)[:1]
        record=dict(original=path["key"],analysis=str(analysis["analysis_id"]),mid=mid,
                    record=rid,partner=pair["hard_id"] if pair else "",base=base,suffix=piece["surface"],
                    input=before,output=out,rest=rest,next_char=nxt,cut=j+1,rules=piece.get("realization_rules",[]),
                    lemma="",ids=[],flags=[],tier="",view="",reason="")
        found.append(record)
        if not pair:
            record["reason"]="sert biçim veya çift dışı kayıt"
            continue
        if (mid!=pair["mid"] or out!=pair["output"] or before not in pair["inputs"]
                or fold(piece["surface"])!=pair["soft"]):
            record["reason"]="kimlik, tür veya yüzey uyumsuz"
            continue
        if not nxt or nxt not in VOWELS or not events[j+1:] or slot>=len(pieces):
            record["reason"]="ünlüyle başlayan devam yok"
            continue
        if next((c for c in reversed(fold(base)) if c in VOWELS),None) not in pair["vowels"]:
            record["reason"]="gövde ünlüsü uyumsuz"
            continue
        lemma=fold(base)+pair["hard"]
        record["lemma"]=lemma
        evidence=lexicon.get((lemma,out))
        if not evidence or not evidence["ids"] or lemma==root:
            record["reason"]="aynı türde bağımsız madde yok"
            continue
        record.update(ids=evidence["ids"],flags=evidence["flags"])
        if "1" in evidence["flags"]:
            record["reason"]="özel ad koruması"
            continue
        record.update(tier="geniş" if extended else "dar",reason="kayıt çifti",
                      view=key([lemma,out,events[j+1:],end]))
    return found
