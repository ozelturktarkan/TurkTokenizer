"""P520 kararlarını TRAIN üzerinde yeniden üret, üç koşulu kaynaklar açılmadan kaydet."""
from hashlib import sha256
import gzip
import json
from time import perf_counter
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p502_ortak_isaret_maliyeti.izler import units
from experiments.p502_ortak_isaret_maliyeti.bag import Forms, anchors, compare
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired, scope
from experiments.p520_yinelemeli_denetim.izler import stages, convert
from experiments.p520_yinelemeli_denetim.bag import route, CLASH
from .hazirla import HERE, RUN, BASE, CACHE, OBS, RULES, TRAIN, A1, require, read
from .bag import FOUR, inspect
from .dosya import save


def replay(seq,i,words,mark,forms,rules,pairs,held,lex):
    u=seq[i]
    full,possible=forms.collect(seq,i,mark[0])
    ctx=anchors(seq,i,possible,rules) if full or possible else {}
    personal=words[i] in pairs and u["address"] not in held
    if not ctx and not personal:
        return None,ctx
    row=dict(i=i,raw=words[i],eligible=True,votes={},ortak=[],yol=[],persons=[],
             allowed=[],panel=False,local="",joint="")
    if ctx:
        row.update(convert(u["keys"],ctx,compare(full,ctx)))
    if personal:
        row.update(stages(words,i,pairs[words[i]],lex))
    return row,ctx


def scan(out,lock,tick):
    start=perf_counter()
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    base=read(BASE/"girdiler.json")
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    cache={w:dict(candidate_keys=tuple(ks),search_complete=True) for w,ks in lex.items()}
    pairs={w:ps for w,ks in lex.items() if (ps:=[list(p) for p in paired(ks) if scope(p[0])])}
    require(pairs==base["pairs"] and len(lex)==base["complete"],"P514 çiftleri")
    forms=Forms(read(RULES)["branches"])
    rules=Rules()
    require(len(forms.specs)==18 and set(FOUR)<=forms.specs.keys(),"Dal sözleşmesi")
    order=sha256()
    counts=dict(tokens=0,eligible=0,primary=0,comparison=0,conflicts=0,overlap=0,records=0)
    split={k:0 for k in FOUR}
    tick("P520 E kararları ve yeni koşullar aynı adaylarda yeniden hesaplanıyor")
    with (OBS/"izler.jsonl").open(encoding="utf-8-sig") as marks, gzip.open(
            out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n",compresslevel=3) as fp:
        batches=zip(stream(TRAIN),map(json.loads,marks),stream(RUN/"izler.jsonl.gz"),strict=True)
        for n,(doc,v,prior) in enumerate(batches,1):
            sid=doc["id"]
            words=[t["raw"] for t in doc["tokens"]]
            fingerprint(order,sid,words)
            require(sid==v["sid"]==prior["sid"] and doc["document"]==v["document"],sid)
            seq=units(sid,words,v,cache)
            addr={u["address"]:i for i,u in enumerate(seq)}
            before={r["i"]:r for r in prior["records"] if r["eligible"]}
            used,records=[],[]
            counts["tokens"]+=len(seq)
            for i,u in enumerate(seq):
                if not u["word"]:
                    continue
                used.append(i)
                a=u["address"]
                counts["eligible"]+=1
                row,ctx=replay(seq,i,words,v["positions"][i],forms,rules,pairs,held,lex)
                original=before.pop(i,None)
                baseline=list(route(row,"E"))
                if original is not None:
                    recorded=original.pop("results")["E"]
                else:
                    recorded=[]
                require(original==row and baseline==recorded,a+" P520 yeniden üretim")
                code=next(iter(ctx)) if len(ctx)==1 else ""
                primary=code in FOUR
                counts["primary" if primary else "comparison"]+=1
                if row is None:
                    # Her üç koşulda da boş. Uygunluk dizininde konumu sakla.
                    require(not baseline and not primary,a)
                    continue
                counts["records"]+=1
                clash=tuple(baseline)==CLASH
                counts["conflicts"]+=int(clash)
                counts["overlap"]+=int(primary and clash)
                r=dict(i=i,raw=words[i],E=baseline,dar=baseline,genis=baseline,branch="",
                       allowed=row["allowed"],panel=row["panel"],local=row["local"],votes=list(ctx))
                if primary:
                    j=addr[ctx[code]["anchor"]]
                    r.update(inspect(seq,i,j,code,baseline,row["votes"][code],row["allowed"]))
                    split[code]+=1
                    r["context"]=" ".join("["+words[k]+"]" if k==i else words[k]
                                         for k in range(max(0,i-4),min(len(words),i+6)))
                for name in ("dar","genis"):
                    paths=r[name]
                    require(paths==baseline or (primary and not clash and len(paths)<=1 and
                        set(paths)<=set(u["keys"]) and (not row["allowed"] or set(paths)<=set(row["allowed"]))),a+" karar")
                records.append(r)
            require(not before,sid+" eksik konum")
            fp.write(json.dumps(dict(sid=sid,used=used,records=records),ensure_ascii=False,separators=(",",":"))+"\n")
            if n%5000==0 or n==goal["expected"]["sentences"]:
                tick(f"TRAIN · {n} cümle · {counts['eligible']} uygun konum · {counts['primary']} ana konum")
    counts["sentences"]=n
    require(order.hexdigest()==base["order"] and counts["records"]==31936 and
            all(counts[k]==v for k,v in goal["expected"].items() if k in counts) and
            split=={r["branch"]:r["linked_only"] for r in goal["branches"]},"Kapsam ve sıra")
    save(out/"girdiler.json",dict(phase="P521",source_run=RUN.name,**counts,split=split,
                                  seconds=perf_counter()-start,baseline_differences=0,applied=False))
