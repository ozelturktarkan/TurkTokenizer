"""P200 düz BPE deneyi. P198 ağını ve eşlenmiş belge örneklemesini değiştirme."""
import gzip
import json
import math
import platform
from statistics import mean

from ortak import LM, NEWS, P198, P200, marker, read, require, rows, save
from girdi import rust


def encode(out, data, name, tick):
    p = out/(name+"-ids.json")
    if not marker(out,name,[p]):
        enc = []
        with rust(out) as ask:
            for i,row in enumerate(data,1):
                text = row["prefix"]
                ids = ask("encode",text=text)["ids"]
                require(0<len(ids)<=len(text.encode())<=80 and
                        all(type(j) is int and 8<=j<345127 for j in ids) and
                        ask("decode",ids=ids)["text"]==text, "RC2 geri çözüm · "+row["id"])
                enc.append([row["id"],ids])
                if i%256==0:
                    tick(f"RC2 · {name} · {i}/{len(data)} başlangıç")
        save(p,enc)
        marker(out,name,[p],True)
    for row,(key,ids) in zip(data,read(p),strict=True):
        require(row["id"]==key, "Başlangıç sırası")
        row["RC2"]=ids


def statistics(rows):
    lengths={a:sum(len(r[a]) for r in rows) for a in ("RC2","P185","BPE")}
    return dict(samples=len(rows),prefix_bytes=sum(len(r["prefix"].encode()) for r in rows),
                changed=sum(r["RC2"]!=r["P185"] for r in rows),tokens=lengths,
                fewer_percent=100*(1-lengths["RC2"]/lengths["BPE"]))


def paired(results, left, right, byte_count, budget):
    from experiments.p198_input_lm.report import compare
    # P198'in iki sabit sütun adı yalnız eşlenmiş hesap sırasında kullanılır.
    pairs={(s,k):results[s,a] for s in LM for k,a in (("P185",left),("BPE",right))}
    comp=compare(pairs, LM, dict(budget,dev_bytes=byte_count))
    delta=comp["delta"]
    ci=comp["document_ci95"]
    ds=[p["delta"] for p in comp["pairs"]]
    wins=sum(d<0 for d in ds)
    winner=left if wins==3 and ci[1]<0 else right if all(d>0 for d in ds) and ci[0]>0 else None
    base=mean(results[s,right]["final"]["bpb"] for s in LM)
    return dict(delta=delta, by_seed=ds, ci95=ci, wins=wins, winner=winner, gain_percent=-100*delta/base)


def compare_panel(results, byte_count, budget):
    arms=("RC2","P185","BPE")
    scores=[dict(seed=s,**{a:results[s,a]["final"]["bpb"] for a in arms}) for s in LM]
    first={a:mean(results[s,a]["final"]["first_byte_bits"] for s in LM) for a in arms}
    require(all(math.isfinite(x) for x in first.values()),"İlk bayt kaybı")
    return dict(rows=scores,means={a:mean(r[a] for r in scores) for a in arms},first_bits=first,
                rc2_bpe=paired(results,"RC2","BPE",byte_count,budget),
                rc2_p185=paired(results,"RC2","P185",byte_count,budget),
                p185_bpe=paired(results,"P185","BPE",byte_count,budget))


def execute(out,tick):
    import torch
    from experiments.p198_input_lm import lm
    require(torch.cuda.is_available(),"P200 yerel CUDA erişimi")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    env=dict(python=platform.python_version(),device=torch.cuda.get_device_name(0),
             torch=str(torch.__version__),cuda=torch.version.cuda,precision="float32")
    require(env==read(P200/"environment.json"),"P200 koşu ortamı değişti · "+str(env))
    old=read(P200/"result.json")
    budget=old["budget"]
    with gzip.open(P198/"pairs.jsonl.gz","rt",encoding="utf8") as f:
        data=list(map(json.loads,f))
    encode(out,data,"p198",tick)
    splits={k:[r for r in data if r["split"]==k] for k in ("train","dev")}
    require([len(x) for x in splits.values()]==[3072,512],"P198 sayıları")
    results={}
    for s in LM:
        for arm in ("P185","BPE"):
            record=read(P200/f"{s}-{arm}.json")
            require((record["seed"],record["arm"])==(s,arm),"P200 kontrol kimliği")
            results[s,arm]=record
        f=out/f"{s}-RC2.json"
        pt=out/f"{s}-RC2.pt"
        if not marker(out,str(s),[f,pt]):
            save(f,lm.train_arm(out,s,"RC2",splits,tick))
            marker(out,str(s),[f,pt],True)
        results[s,"RC2"]=read(f)
    dev=compare_panel(results,6842,budget)
    tick("P200 · son ağırlıklarla 512 haber ve 7.868 hedef baytı")
    news=rows(NEWS/"fresh.jsonl")
    require(len(news)==len({r["doc"] for r in news})==512 and
            sum(len(r["target"].encode()) for r in news)==7868, "Haber sayısı")
    for row,prev in zip(news,read(P200/"encoded-news.json"),strict=True):
        require(all(row[k]==prev[k] for k in ("id","doc","target")),"Haber sırası")
        row.update(prev)
    encode(out,news,"p200",tick)
    packed=tuple(t.cuda() for t in lm.tensors(news,"RC2"))
    external={}
    for s in LM:
        net=lm.LanguageModel()
        net.load_state_dict(torch.load(out/f"{s}-RC2.pt",map_location="cpu",weights_only=True))
        for arm in ("RC2","BPE","P185"):
            scores=lm.evaluate(net.cuda(),packed,news) if arm=="RC2" else old["fresh_by_document"][f"{s}-{arm}"]
            external[s,arm]=dict(results[s,arm],final=scores)
        del net
    fresh=compare_panel(external,7868,budget)
    for panel,key in ((dev,"new_old"),(fresh,"new_new")):
        require(math.isclose(panel["p185_bpe"]["delta"],old["cells"][key]["delta"],abs_tol=1e-12),
                "P200 başvuru farkı yeniden üretilemedi")
    return dict(news=fresh,dev=dev,env=env,budget=budget,
                inputs={k:statistics(v) for k,v in dict(splits,news=news).items()},
                news_scores={str(s):external[s,"RC2"]["final"] for s in LM})
