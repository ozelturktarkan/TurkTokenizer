"""Independently reopen the delivered rows and verify disjointness and physical targets."""
from collections import Counter, defaultdict
import heapq
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from a23.runtime import Tokenizer
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit import data,model
from experiments.p177_document_train.prepare import BASE,MAT,TRAIN,HOLD,CATALOG,MANIFEST,protected_text,external_role,inventorize
from experiments.p177_document_train.sources import window_key
from experiments.p177_document_train.valency import supported_context
from stable_p21 import digest


def audit():
    manifest=data.read(MANIFEST)
    catalog=data.read(CATALOG)
    original=Tokenizer()
    guard_s,guard_w=protected_text()
    seen_sent,seen_win,seen_doc=set(),set(),set()
    checked={}
    sample=defaultdict(list)
    summary={}
    roles,_=data.partitions()
    for name,path,role in (("train",TRAIN,1),("document_holdout",HOLD,2)):
        counts=Counter()
        docs,sents=set(),set()
        roots,forms=set(),set()
        totals=0
        for doc,sid,start,skey,words,i,j,affix,evidence in data.records(path):
            raw=words[i]
            key=catalog[raw]["keys"][j]
            wk=window_key(words,i)
            wh,sh=bytes.fromhex(wk),bytes.fromhex(skey)
            if (wh in seen_win or wk in guard_w or skey in guard_s or sh in seen_sent or doc in seen_doc or
                (doc not in roles["train"] if evidence=="P176_review" else external_role(doc)!=role)):
                raise ValueError(f"Belge/pencere/içerik ayrımı uyuşmuyor {doc} {sid}")
            if (affix is None or catalog[raw]["ids"][j]!=affix or not model.scope(catalog[raw]["keys"])
                    or original.codec.entries[affix]["kind"]!="AFFIX"):
                raise ValueError("Fiziksel ek ID/kapsam denetimi başarısız")
            seen_win.add(wh)
            docs.add(doc)
            sents.add(sh)
            root,_,events,_=model.parse(key)
            side=events[-1][0]
            if evidence!="P176_review" and not supported_context(words,i,side,evidence):
                raise ValueError(f"Bağlam ile son etiket uyuşmuyor {doc} {sid}")
            counts[side]+=1
            roots.add(root)
            forms.add(raw)
            totals+=1
            if name=="train":
                source=doc.partition(":")[0] if ":" in doc else "P176"
                group=(source,side)
                rank=-int(wk[:15],16)
                item=(rank,doc,sid,start,words,i,affix,evidence)
                if len(sample[group])<8:
                    heapq.heappush(sample[group],item)
                elif rank > sample[group][0][0]:
                    heapq.heapreplace(sample[group],item)
        if counts!=manifest[name]["labels"]:
            raise ValueError("Ölçülen sınıf sayıları makbuzla uyuşmuyor")
        seen_doc.update(docs)
        seen_sent.update(sents)
        summary[name]=dict(rows=totals,documents=len(docs),sentences=len(sents),roots=len(roots),surface_forms=len(forms),labels=counts)
    display=[]
    for (source,side),items in sorted(sample.items()):
        for _,doc,sid,start,words,i,affix,evidence in sorted(items,reverse=True):
            raw=words[i]
            if raw not in checked:
                checked[raw]=inventorize(original,raw)
            if checked[raw]!=catalog[raw]:
                raise ValueError("Canlı P21 aday/ID yeniden oynatımı uyuşmuyor")
            display.append(dict(source=source,side=side,document=doc,sentence=sid,start=start,
                           window=words,target_index=i,affix_ID=affix,evidence=evidence))
    atomic_json(MAT/"stratified-sample.json",display)
    atomic_json(MAT/"verification.json",dict(material=manifest["material_sha256"],results=summary,
               duplicate_windows=0,shared_documents=0,shared_sentence_hashes=0,
               protected_content_hits=0,live_checked_surface_forms=len(checked),
               sample_sha256=digest(MAT/"stratified-sample.json")))
    print(summary,flush=True)


if __name__=="__main__":
    audit()
