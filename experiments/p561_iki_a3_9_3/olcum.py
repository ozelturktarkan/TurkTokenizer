"""Dondurulmuş iki A3 ile yalnız iç değerlendirme ve ayrılmış üç örnek."""
from collections import Counter,defaultdict
import csv,gzip,io,math
import numpy as np
from experiments.p543_kontrollu_a3.dosya import read,atomic,table,export,require,digest
from .hazirla import HERE,INDEX,PRIOR,ARMS
from .veri import validated
from .ozellik import Scorer,shape,columns,BLOCKS,lower


def choice(keys,values):
    require(len(keys)==len(values)>0 and all(math.isfinite(x) for x in values),"A3 puan dizisi")
    return min(range(len(keys)),key=lambda j:(-values[j],keys[j]))


def row_for(models,example,seen,registry,guards):
    address,doc,words,i,keys,gold,protected=example
    root,pos=shape(gold)[:2]
    fresh,new_gold,new_pool=seen.flags(words[i],gold)
    ext=columns(words,i,keys)
    active=sorted({name for items in ext for col in items for name,off,count,width in BLOCKS
                   if off<=col<off+count*width})
    row=dict(address=address,document=doc,raw=words[i],protected=int(protected),
             controls=guards.get(address,""),gold=gold,candidates=len(keys),
             new_surface=int(fresh),root_outside_targets=int(new_gold),root_outside_pool=int(new_pool),
             new_root=int(fresh and new_gold and new_pool),dictionary_type=int((lower(root),pos) in registry),
             families=",".join(active))
    target=keys.index(gold)
    for name,model in models.items():
        z=model.score(words,i,keys).total
        pick=choice(keys,z)
        m=max(z)
        row[name]=keys[pick]
        row["hit_"+name]=int(pick==target)
        row["nll_"+name]=math.log(math.fsum(math.exp(v-m) for v in z))+m-z[target]
    a,b=row["hit_A"],row["hit_B"]
    row["result"]="kazanım" if b>a else "kayıp" if a>b else "ortak doğru" if a else (
                  "aynı uyuşmazlık" if row["A"]==row["B"] else "farklı uyuşmazlık")
    return row


def metric(group,rows):
    n=len(rows)
    a=sum(r["hit_A"] for r in rows)
    b=sum(r["hit_B"] for r in rows)
    gain=sum(r["result"]=="kazanım" for r in rows)
    loss=sum(r["result"]=="kayıp" for r in rows)
    require(b-a==gain-loss,group+" net")
    return dict(group=group,n=n,documents=len({r["document"] for r in rows}),
                A=a,B=b,gain=gain,loss=loss,net=b-a,changed=sum(r["A"]!=r["B"] for r in rows),
                nll_A=math.fsum(r["nll_A"] for r in rows)/n if n else None,
                nll_B=math.fsum(r["nll_B"] for r in rows)/n if n else None)


def paired(rows):
    docs=defaultdict(list)
    for row in rows:
        docs[row["document"]].append(row)
    values=[metric(doc,docs[doc]) for doc in sorted(docs)]
    require(len(values)==17,"İç değerlendirme belgeleri")
    config=read(HERE/"plan.json")["bootstrap"]
    sample=np.random.default_rng(config["seed"]).integers(0,len(values),size=(config["replicates"],len(values)))
    n=np.array([v["n"] for v in values])
    delta=np.array([v["net"] for v in values])
    diff=np.array([v["nll_B"]-v["nll_A"] for v in values])*n
    def interval(amount):
        d=amount[sample].sum(axis=1)/n[sample].sum(axis=1)
        return np.percentile(d,config["interval_percentiles"]).tolist()
    return values,dict(accuracy_pp=interval(100*delta),nll=interval(diff),
             positive=int((delta>0).sum()),negative=int((delta<0).sum()),equal=int((delta==0).sum()))


def compressed(path,rows,fields):
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=fields,delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    atomic(path,gzip.compress(buf.getvalue().encode("utf-8-sig"),compresslevel=5,mtime=0))


def subset(path,rows,fields):
    # Sıfır değişim veya sıfır yeni kök durumunda da başlık yazılır.
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=fields,delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    atomic(path,buf.getvalue().encode("utf-8-sig"))


def evaluate(out,tag,directory,lab,seen,probes,tick,lock):
    from typed_candidates_p21 import Analyzer,normal
    models={arm:Scorer(out/arm,tag) for arm in ARMS}
    require(models["A"].model_id!=models["B"].model_id,"Ayrı modeller")
    analyzer=Analyzer()
    require(analyzer.manifest()==lock["native_manifest"],"P21 sözlük kimliği")
    typed={(lower(e.lemma),normal(e.pos)) for e in analyzer.replay_lexemes.values()}
    del analyzer
    guards={v["address"]:v["sets"] for v in table(INDEX/"korumalar.tsv")}
    rows=[]
    for _,a,doc,stage,hold,words,i,keys,gold in validated(False,directory,lab):
        if stage!="assessment":
            continue
        rows.append(row_for(models,(a,doc,words,i,keys,gold,hold),seen,typed,guards))
        if len(rows)%2000==0:
            tick(f"İç değerlendirme · {len(rows)}/7053")
    main=[r for r in rows if not r["protected"]]
    require(len(rows)==len({r["address"] for r in rows})==7053 and len(main)==3347 and
            all(not v["controls"] for v in main),"P558 iç kapsam")
    primary,interval=paired(main)
    export(out/"belgeler.tsv",primary)
    sets=[metric("ana",main),metric("tümü",rows),metric("koruma",[r for r in rows if r["protected"]])]
    for prefix,part in (("ana",main),("tümü",rows)):
        sets.extend([metric(prefix+" · yeni yüzey",[v for v in part if v["new_surface"]]),
                     metric(prefix+" · yeni kök ve yüzey",[v for v in part if v["new_root"]]),
                     metric(prefix+" · yeni kök ve yüzey, tür sözlükte",
                            [v for v in part if v["new_root"] and v["dictionary_type"]]),
                     metric(prefix+" · hedefte yok, adayda var",
                            [v for v in part if v["root_outside_targets"] and not v["root_outside_pool"]]),
                     metric(prefix+" · ek sütun etkin",[v for v in part if v["families"]]),
                     metric(prefix+" · ek sütun yok",[v for v in part if not v["families"]])])
        for name,*_ in BLOCKS:
            sets.append(metric(prefix+" · "+name,[v for v in part if name in v["families"].split(",")]))
    export(out/"karsilastirma.tsv",sets)
    fields=list(rows[0])
    compressed(out/"degerlendirme.tsv.gz",rows,fields)
    subset(out/"degisimler.tsv",(r for r in rows if r["A"]!=r["B"]),fields)
    subset(out/"yeni_kokler.tsv",(r for r in rows if r["new_root"]),fields)
    # P559 üç adaylı alt karşılaştırmaydı. Önce tam seçim, sonra üçlü alt küme.
    checks=[]
    old={r["address"]:r for r in table(PRIOR/"cogul_3.tsv")}
    saved=read(PRIOR/"oneriler.json")
    for addr,(doc,words,i,keys,gold) in probes.items():
        w=row_for(models,(addr,doc,words,i,keys,gold,True),seen,typed,guards)
        require(addr in old and old[addr]["joint_pick"]==gold and old[addr]["raw"]==w["raw"],addr+" P559")
        three=tuple(sorted(saved[addr]["scores"]))
        require(len(three)==3 and gold in three and set(three)<=set(keys),addr+" üçlü aday")
        for name,model in models.items():
            w["restricted_"+name]=three[choice(three,model.score(words,i,three).total)]
            w["restricted_hit_"+name]=int(w["restricted_"+name]==gold)
        checks.append(w)
    require(len(checks)==3,"Üç çoğul örnek")
    export(out/"cogul_3.tsv",checks)
    return dict(groups=sets,paired=interval,plural=metric("üç çoğul",checks),
                restricted={k:sum(r["restricted_hit_"+k] for r in checks) for k in ARMS},
                typed_entries=len(typed))


def audit(out,tag):
    receipt=read(out/"receipt.json")
    summary=read(out/"sonuclar.json")
    from .hazirla import OUTPUTS,FLAGS,A1
    require(receipt["phase"]==summary["phase"]=="P561" and receipt["preparation"]==tag==summary["preparation"]
            and receipt["a1_contract_id"]==A1 and receipt["outputs"]=={f:digest(out/f) for f in OUTPUTS}
            and all(summary[k]==receipt[k]==v for k,v in FLAGS.items()),"P561 makbuzu")
    for arm in ARMS:
        model=Scorer(out/arm,tag)
        require(model.model_id==summary["arms"][arm]["model_id"]==receipt["models"][arm],arm+" kimlik")
    with gzip.open(out/"degerlendirme.tsv.gz","rt",encoding="utf-8-sig",newline="") as fp:
        rows=list(csv.DictReader(fp,delimiter="\t"))
    for w in rows:
        for k in ARMS:
            w["hit_"+k]=int(w["hit_"+k])
            w["nll_"+k]=float(w["nll_"+k])
            require(w["hit_"+k]==int(w[k]==w["gold"]),w["address"]+" eşleşme")
    groups=summary["evaluation"]["groups"]
    main=[w for w in rows if w["protected"]=="0"]
    require(len(rows)==7053 and len(main)==3347 and
            metric("ana",main)==groups[0] and metric("tümü",rows)==groups[1] and
            len(table(out/"degisimler.tsv"))==groups[1]["changed"] and
            len(table(out/"cogul_3.tsv"))==3,"Kayıtlı iç kararlar")
