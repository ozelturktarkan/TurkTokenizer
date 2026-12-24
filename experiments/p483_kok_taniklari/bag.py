"""Kök türü ile son sözcük türünü ayır. Kaynak çözümlemesi ve etiketler kullanılmaz."""
from experiments.p480_coklu_yol_kaniti.bag import parse, tags, nearby
from experiments.p482_kok_ve_gorev.bag import nominal_root, preferred_kind
from experiments.p468_zaman_eylem_zinciri.bag import lower


def direct(key,root=None):
    lemma,pos,_,end = parse(key)
    return (pos==end=="NOUN" and (root is None or root==lemma)
            and all(t=="NUMBER_PL" or t.startswith(("POSS_","CASE_")) for t in tags(key)))


def member(keys,root,field):
    for k in keys:
        if not direct(k,root):
            continue
        if field=="gen" and tags(k)[-1:]==("CASE_GEN",):
            return k
        if field=="heads" and any(t.startswith("POSS_") for t in tags(k)):
            return k
    return None


def adjective(words,i,keys):
    root = words[i]
    if not any(parse(k)==(root,"ADJ",(),"ADJ") for k in keys[i]):
        return None,"yalın sıfat adayı yok"
    j = i+1
    before = words[i-1] if i else ""
    if before in {"bir","bu","şu","o","her"} and words[j:j+1]==("bir",):
        return None,"iki ayrı belirleyici"
    if j<len(words) and words[j]=="bir":
        if not any(parse(k)[3]=="DET" for k in keys[j]):
            return None,"belirleyici okuması yok"
        j += 1
    elif before not in {"en","çok","pek","daha"}:
        return None,"derece veya belirleyici yok"
    if j>=len(words) or not keys[j]:
        return None,"ad başı yok"
    heads = [k for k in keys[j] if direct(k)]
    if not heads:
        return None,"doğrudan ad başı yok"
    if any(any(t.startswith("CONV_") for t in tags(k)) for k in keys[j]):
        return None,"zarf-fiil rakibi"
    return (j,heads[0]),"sıfat ve ad başı"


def check_use(words,edges,keys,root,kind):
    # Bir cümledeki birden fazla yer ancak bir belge tanığı olabilir.
    reason = "tamlayan ya da baş yalnız türetimle veya başka türle destekleniyor"
    if kind=="NOUN":
        for e in edges:
            if e.get("ek")!="hypothesis":
                continue
            for field,index in (("gen","i"),("heads","j")):
                if e[field]!=[root]:
                    continue
                j = e[index]
                k = member(keys[j],root,field)
                if k:
                    return j,j,k,"doğrudan ad çekimi"
    else:
        reason = "sıfat bağlamı yok"
        for i,w in enumerate(words):
            if w!=root or not ((i>0 and words[i-1] in {"daha","en","çok","pek"}) or words[i+1:i+2]==("bir",)):
                continue
            candidate,reason = adjective(words,i,keys)
            if candidate:
                return i,candidate[0],candidate[1],reason
    return None,None,None,reason


def subject_frame(seq,i):
    if i!=1 or not nearby(seq,i,0) or lower(seq[0]["raw"])!="ben":
        return False
    return (any(parse(k)[1:]==("PRON",(),"PRON") for k in seq[0]["keys"]) and
            (i+1==len(seq) or seq[i+1]["raw"] in (".","!","?","…")))


def decide(seq,i,previous,proof):
    old = previous["full"]
    branch = previous["branch"]
    note = previous["note"]
    case = previous["case"]
    if case=="emir" and not previous["proposal"]:
        case,note = "",""
    shape = full = old
    reasons = []
    hint = []
    if proof:
        root = nominal_root(branch,previous["old"])
        if not root or proof["root"]!=root or len(old)!=2 or not nearby(seq,i,i):
            raise ValueError("Kök tanığı kapsamı")
        first = preferred_kind(proof["filtered"])
        all_docs = preferred_kind(proof["expanded"])
        note = "önceki tanıklar ve geniş tarama aynı türü desteklemiyor"
        if first and first==all_docs:
            if branch=="K12.2" and all(parse(k)[0]==root and tags(k)==("COP_WHILE",) for k in old):
                kept = [k for k in old if parse(k)[1]==first]
                if len(kept)==1:
                    full = kept
                    if first=="NOUN":
                        shape = kept
                    note = "doğrudan ad çekimi" if first=="NOUN" else "ad başıyla sıfat nitelemesi"
                    reasons = [note]
            elif branch=="K09.2":
                note = "kök türü desteklendi, yönelme ayrı bir belirsizlik"
                if (first=="NOUN" and subject_frame(seq,i) and not proof["other_nouns"] and
                        any(tags(k)==("CASE_DAT","COP_PRESENT","AGR_1_SING") for k in old)):
                    hint = [k for k in old if parse(k)[:2]==(root,"NOUN") and tags(k)==("COP_PRESENT","AGR_1_SING")]
                    if hint:
                        note = "yalın ad önerisi, yönelmeli yol korunuyor"
    if not set(full)<=set(old)<=set(seq[i]["keys"]):
        raise ValueError("P21 dışı destek")
    return dict(old=old,shape=shape,full=full,case=case,note=note,proof=proof,
                reasons=reasons,proposal=previous["proposal"],hint=hint,applied=False)
