from collections import defaultdict

from experiments.p176_poss_acc_refit.data import records
from experiments.p177_document_train.sources import ACC,POSS,lower


def repeat_support(files,role):
    # Only TRAIN documents may establish a productive form/lemma. A dictionary
    # membership or one isolated automatic annotation is weak lexical evidence.
    docs=defaultdict(set)
    for path in files:
        for doc,_,_,_,words,i,lemma,side,_,_ in records(path):
            if role(doc)==1:
                key=(lower(words[i]),lemma,side)
                if len(docs[key])<3:
                    docs[key].add(doc)
    strong={k for k,v in docs.items() if len(v)>=3}
    paired={(w,lemma) for w,lemma,side in strong if side==ACC and (w,lemma,POSS) in strong}
    return paired,strong


POSTPOSITIONS={"için","tarafından","olarak","arasında","hakkında","münasebetiyle","nedeniyle","sebebiyle","sayesinde","üzerine"}
COMPOUNDS={("türkiye","cumhuriyeti"),("yemek","kaşığı"),("tatlı","kaşığı"),("çay","kaşığı"),
           ("su","bardağı"),("çay","bardağı"),("yönetim","kurulu"),("deniz","mahsulü")}
TRANSITIVE={"unuttuk","okudum","okuduk","aldım","aldık","gördüm","gördük","tanıdım","öğrendim",
            "çözdüm","çözdük","kullandım","kullandık","yaptım","yaptık","seçtim","seçtik"}


def conflict(words,i,side):
    left=lower(words[i-1]) if i else ""
    right=lower(words[i+1]) if i+1<len(words) else ""
    if not left and not right:
        return True
    if side==ACC:
        return (left,lower(words[i])) in COMPOUNDS or right in POSTPOSITIONS
    return right in TRANSITIVE
