"""Freeze complete, auditable P176 training inventories; never fit model parameters here."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from a23.runtime import Tokenizer
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit import data, model
from experiments.p176_poss_acc_refit.run import verify as verify_parent
from experiments.p177_document_train.sources import BASE, MAT, compact, fingerprint, sentence_key, visible, window_key
from stable_p21 import ROOT, digest

PRIOR = model.BASE/"runs/20261129T183822045313Z"
TRAIN = MAT/"train.jsonl.gz"
HOLD = MAT/"document-holdout.jsonl.gz"
CATALOG = MAT/"candidate-ids.json"
MANIFEST = MAT/"manifest.json"


def protected_text():
    roles,blocked = data.partitions()
    texts = set()
    for split in ("calib","dev"):
        for r in data.records(data.DATA/(split+"-aligned-units.jsonl.gz")):
            texts.add(r["text"])
    for r in data.read(data.REVIEW)["rows"]:
        texts.add(r["text"])
    suspect=ROOT/"experiments/p171_nonfinite_object/runs/20261128T111527088207Z/suspect-references.json"
    texts.update(" ".join(r["words"]) for r in data.read(suspect))
    for file in (ROOT/"experiments/p173_vehicle_object/reviews").glob("*.json"):
        def collect(obj):
            if isinstance(obj,list):
                for item in obj:
                    collect(item)
            elif isinstance(obj,dict):
                for k,value in obj.items():
                    if k in {"sentence","text"} and isinstance(value,str):
                        texts.add(value)
                    elif isinstance(value,(list,dict)):
                        collect(value)
        collect(data.read(file))
    from experiments.p166_pair_local.run import groups
    for name,rows in groups().items():
        if name in {"adj59","noun45","radikal2","remaining2"}:
            texts.update(r["text"] for r in rows)
    # Include inner-role and quarantined source content even when its spelling
    # or spacing differs from the public edition.
    from experiments.p172_talep.inputs import SOURCE
    for r in data.records(SOURCE):
        text = " ".join(t["raw"] for t in r["tokens"])
        if r["document"] not in roles["train"] or data.context(text)[1] in blocked:
            texts.add(text)
    windows = set()
    for text in texts:
        plan,_ = data.context(text)
        for group in plan.groups:
            for i,w in enumerate(group):
                if model.surface(w):
                    words,index = visible(group,i)
                    windows.add(window_key(words,index))
    return {sentence_key(t) for t in texts},windows


@lru_cache(maxsize=65536)
def external_role(doc):
    return 2 if int(fingerprint(doc)[:12],16) % 32 == 0 else 1


def inventorize(old,raw):
    if not model.surface(raw):
        return None
    native = old.analyzer.candidates(raw)
    keys = sorted({p["key"] for p in native["paths"]})
    if not native["search_complete"] or not model.scope(keys):
        return None
    ids = [model.reference_id(native,k,old.codec,raw) for k in keys]
    return {"keys":keys,"ids":ids}


def gold_slot(candidates,lemma,side):
    # UD gives a singular noun lemma. It cannot identify a hidden derivation.
    keys = candidates["keys"]
    slots = [i for i,k in enumerate(keys) if model.parse(k)==(lemma,"NOUN",((side,"-"),),"NOUN")]
    if len(slots)==1 and candidates["ids"][slots[0]] is not None:
        return slots[0]
    return None


def prior_rows(old,catalog):
    receipt = data.read(PRIOR/"receipt.json")
    if digest(PRIOR/"training.json") != receipt["outputs_sha256"]["training.json"]:
        raise ValueError("P176 TRAIN makbuzu uyuşmuyor")
    for r in data.read(PRIOR/"training.json")["rows"]:
        raw = r["word"]
        if raw not in catalog:
            catalog[raw] = inventorize(old,raw)
        item = catalog[raw]
        if item is None or item["keys"]!=r["keys"]:
            raise ValueError("P176 aday envanteri farklı")
        j = item["keys"].index(r["gold_key"])
        if item["ids"][j]!=r["reference_suffix_id"]:
            raise ValueError("P176 fiziksel ID farklı")
        words,index = visible(r["words"],r["index"])
        u = data.context(r["text"])[0].units[r["unit"]]
        yield [r["document"],r["id"],u.start,sentence_key(r["text"]),words,index,j,item["ids"][j],"P176_review"]


def cache_catalog():
    verify_parent()
    old=Tokenizer()
    forms=Counter()
    for path in sorted((MAT/"evidence").glob("*.jsonl.gz")):
        for row in data.records(path):
            forms[row[4][row[5]]]+=1
    print("Canlı A1 envanterleri",len(forms),flush=True)
    cache={}
    for n,(raw,frequency) in enumerate(forms.most_common(),1):
        cache[raw]=inventorize(old,raw)
        if n%500==0:
            if hasattr(old.analyzer,"_cache"):
                old.analyzer._cache.clear()
            print("A1",n,flush=True)
    atomic_json(MAT/"inventory-cache.json",dict(a1=old.a1_contract_id,code=digest(Path(__file__)),items=cache))


def prepare():
    verify_parent()
    old = Tokenizer()
    print("Belge ve içerik dışlamaları",flush=True)
    blocked_s,blocked_w = protected_text()
    catalog, rejects, roles_at_sentence, at_window = {}, Counter(), {}, {}
    cachefile=MAT/"inventory-cache.json"
    if cachefile.exists():
        cache=data.read(cachefile)
        first_inventory="0e7a63612e1bba59813650926823460db4050ca970f9056ac542cb3dd67e0371"
        if cache["a1"]==old.a1_contract_id and (cache["code"]==digest(Path(__file__)) or digest(cachefile)==first_inventory):
            catalog=cache["items"]
    inputs = sorted((MAT/"evidence").glob("*.jsonl.gz"))
    if (len([p for p in inputs if p.name.startswith("ParlaMint-TR")])!=1335 or
        len([p for p in inputs if p.name.startswith("tr-wikipedia-")])!=6 or
        not {"recipes.jsonl.gz","recipe-objects.jsonl.gz","recipe-natural-actions.jsonl.gz","wiki-active-objects.jsonl.gz"}<={p.name for p in inputs}):
        raise ValueError("Sabitlenen Türkçe belge kaynaklarından biri eksik")
    from experiments.p177_document_train.qualification import repeat_support, conflict, lower
    from experiments.p177_document_train.valency import supported_context
    paired,strong=repeat_support(inputs,external_role)
    print("İki işlevi de en az üç TRAIN belgesinde gözlenen yüzey/kök",len(paired),flush=True)
    stage = MAT/"aligned.pending.gz"
    with gzip.open(stage,"wt",encoding="utf8",compresslevel=1) as dest:
        def stage_row(row,role):
            skey,words,i,slot = row[3:7]
            wk = window_key(words,i)
            if skey in blocked_s or wk in blocked_w:
                rejects["protected_content"] += 1
                return
            # Store the complete canonical label, so equal endings with different
            # derivations are also excluded as ambiguous supervision.
            key = catalog[words[i]]["keys"][slot]
            role_key = bytes.fromhex(skey)
            roles_at_sentence[role_key] = roles_at_sentence.get(role_key,0)|role
            obs = bytes.fromhex(wk)
            old_role,old_key = at_window.get(obs,(0,key))
            at_window[obs] = (old_role|role,old_key if old_key==key else None)
            dest.write(compact([role,wk,row])+"\n")
        for row in prior_rows(old,catalog):
            stage_row(row,1)
        for number,file in enumerate(inputs,1):
            for doc,sid,start,skey,words,i,lemma,side,proof,number_feature in data.records(file):
                if number_feature != "Sing":
                    raise ValueError("Desteklenmeyen kaynak sayısı")
                raw = words[i]
                if (lower(raw),lemma) not in paired and (proof.startswith("UD_") or (lower(raw),lemma,side) not in strong):
                    rejects["insufficient_cross_document_label_support"]+=1
                    continue
                if conflict(words,i,side):
                    rejects["conflicting_local_syntax_or_no_context"]+=1
                    continue
                if not supported_context(words,i,side,proof):
                    rejects["no_overt_active_object_or_conflicting_possessive_context"]+=1
                    continue
                if raw not in catalog:
                    catalog[raw] = inventorize(old,raw)
                    # Only the compact inventory is needed after this point.
                    if len(catalog)%1000==0 and hasattr(old.analyzer,"_cache"):
                        old.analyzer._cache.clear()
                item = catalog[raw]
                if item is None:
                    rejects["outside_complete_A1_pair"] += 1
                    continue
                j = gold_slot(item,lemma,side)
                if j is None:
                    rejects["no_unique_NOUN_lemma_path_and_ID"] += 1
                    continue
                stage_row([doc,sid,start,skey,words,i,j,item["ids"][j],proof],external_role(doc))
            if number%80==0:
                print("Kanıt belgesi",number,len(inputs),"benzersiz pencere",len(at_window),flush=True)
    seen = set()
    docs = [set(),set()]
    stats = [defaultdict(Counter),defaultdict(Counter)]
    with gzip.open(TRAIN.with_suffix(".part"),"wt",encoding="utf8",compresslevel=3) as tr, gzip.open(HOLD.with_suffix(".part"),"wt",encoding="utf8",compresslevel=3) as ho:
        for role,wk,row in data.records(stage):
            wh = bytes.fromhex(wk)
            mask,key = at_window[wh]
            if key is None or mask==3 or roles_at_sentence[bytes.fromhex(row[3])]==3:
                rejects["conflicting_label" if key is None else "external_split_content_overlap"] += 1
                continue
            if wh in seen:
                rejects["duplicate_visible_input"] += 1
                continue
            seen.add(wh)
            (tr if role==1 else ho).write(compact(row)+"\n")
            stats[role-1]["labels"][model.parse(key)[2][-1][0]] += 1
            stats[role-1]["evidence"][row[-1]] += 1
            stats[role-1]["sources"][row[0].partition(":")[0] if ":" in row[0] else "P176"] += 1
            docs[role-1].add(row[0])
    if docs[0]&docs[1]:
        raise ValueError("Eğitim ve tanı belgeleri örtüşüyor")
    for path in (TRAIN,HOLD):
        path.with_suffix(".part").replace(path)
    del at_window,roles_at_sentence,seen
    from experiments.p177_document_train.select_train import select
    stats[0],docs[0],eligible=select(TRAIN,catalog,stats[0])
    atomic_json(CATALOG,{k:v for k,v in catalog.items() if v})
    train_count = sum(stats[0]["labels"].values())
    if not stats[0]["evidence"]["counted_yemek_kaşığı"] or set(stats[0]["labels"])!=model.ENDINGS:
        raise ValueError("Zorunlu yemek kaşığı veya iki işlev eksik")
    sources = {p.name:digest(p) for p in (MAT/"recipes-train.jsonl",MAT/"ParlaMint-TR.ana.tgz")}
    if any(p.name=="wiki-active-objects.jsonl.gz" for p in inputs):
        for p in sorted(MAT.glob("wiki-*.parquet")):
            sources[p.name]=digest(p)
    for p in sorted(MAT.glob("tr-*wiki*.xz")):
        sources[p.name] = digest(p)
    result = dict(A1=old.a1_contract_id,P176_model_code=digest(model.BASE/"model.py"),
        target_min_exclusive=500000,train_count=train_count,holdout_count=sum(stats[1]["labels"].values()),
        train=stats[0],eligible_before_sampling=eligible,document_holdout=stats[1],document_counts=list(map(len,docs)),exclusions=rejects,
        guard_sentence_count=len(blocked_s),guard_window_count=len(blocked_w),
        source_sha256=sources,material_sha256={p.name:digest(p) for p in (TRAIN,HOLD,CATALOG)},
        training_started=False,ready=train_count>500000,
        source_evidence_sha256={p.name:digest(p) for p in inputs})
    atomic_json(MANIFEST,result)
    stage.unlink()
    print("TRAIN",train_count,"ayrı belge tanı",result["holdout_count"],"hazır",result["ready"],flush=True)


if __name__=="__main__":
    if sys.argv[1:]==["--catalog"]:
        cache_catalog()
    else:
        prepare()
