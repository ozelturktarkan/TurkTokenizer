"""İki ünlü sonlu isim için sınırları açık bir yüzey karşılaştırması."""
import json
from experiments.p504_tdk_on_sozluk_istem.bag import fold

# Yalnız e veya i ile biten, gövdesi değişmeyen isimler için sınırlı taslak.
TAILS={
    "":[[]],"ler":[["NUMBER_PL"]],"de":[["CASE_LOC"]],"ye":[["CASE_DAT"]],
    "si":[["POSS_3_SING"]],"yi":[["CASE_ACC"]],
    "leri":[["NUMBER_PL","POSS_3_SING"],["NUMBER_PL","CASE_ACC"],["POSS_3_PLUR"]],
    "ydi":[["COP_PAST","AGR_3_SING"]],
}


def nominal(raw,entries):
    w=fold(raw)
    found=[]
    for entry in entries:
        for head in entry["headwords"]:
            root=fold(head["headword"])
            if "isim" not in head["tags"] or not root.endswith(("e","i")) or not w.startswith(root):
                continue
            for tags in TAILS.get(w[len(root):],[]):
                events=[[t,"VERB" if t=="COP_PAST" else "-"] for t in tags]
                found.append([root,"NOUN",events,"VERB" if "COP_PAST" in tags else "NOUN"])
    return found


def title(word):
    return word[0].translate(str.maketrans("iı","İI")).upper()+word[1:]


def variants(raw,entries):
    w=fold(raw)
    forms={"ham":raw,"küçük":w,"baş harf":title(w),
           "büyük":w.translate(str.maketrans("iı","İI")).upper()}
    for v in entries:
        root=fold(v["query"])
        if w.startswith(root) and w[len(root):] in TAILS and w!=root:
            forms["kesme"]=title(root)+"'"+w[len(root):]
    return forms


def compact(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":"))


def context(words,i):
    w=words[i]
    case="büyük" if w.isupper() else "küçük" if w.islower() else "baş harf" if w.istitle() else "karma"
    return dict(context=" ".join(words[max(0,i-5):i]+["["+w+"]"]+words[i+1:i+7]),
                initial=i==0,case=case,apostrophe=any(s in w for s in ("'","’")))


def comparison(keys,target):
    root,_,events,end=json.loads(target)
    matches=[json.loads(k) for k in keys if fold(json.loads(k)[0])==fold(root)]
    return dict(same_root=bool(matches),same_suffix=any(row[2:]==[events,end] for row in matches),
                has_proper=any(row[1]=="PROPN" for row in matches),exact=target in keys)
