"""Ortak, adres ve matris sırası denetimli P558/P560 alt kümeleri."""
import csv
import gzip
import hashlib
from collections import defaultdict,Counter
from dataclasses import dataclass
import numpy as np
from scipy import sparse
from experiments.p543_kontrollu_a3.veri import examples,labels,check_block,NATIVE,AUX
from experiments.p543_kontrollu_a3.dosya import table,read,require
from .hazirla import INDEX,PLAN,PRIOR,HERE
from .ozellik import BLOCKS,DIMENSIONS,columns,shape,lower,features


@dataclass
class Block:
    x: object
    starts: object
    good: object
    extra: object
    docs: list

    def for_arm(self,arm):
        matrix=self.x if arm=="A" else sparse.hstack((self.x,self.extra),format="csr",dtype=np.float32)
        require(matrix.shape==(len(self.good),DIMENSIONS+(52 if arm=="B" else 0)) and
                matrix.nnz==self.x.nnz+(self.extra.nnz if arm=="B" else 0),"A/B matris şekli")
        return (matrix,self.starts,self.good)


class Coverage:
    def __init__(self):
        self.documents=[set() for _ in BLOCKS]
        self.roots=[set() for _ in BLOCKS]
        self.positions=Counter()
        self.rows=Counter()
        self.used=Counter()

    def add(self,doc,keys,extra):
        marked=set()
        for key,items in zip(keys,extra,strict=True):
            require(len(set(items))==len(items)<=4,"Aday başına ek sütun")
            for col in items:
                require(0<=col<52,"Sütun dışı")
                f=0 if col<15 else 1 if col<27 else 2 if col<37 else 3
                self.used[col]+=1
                self.rows[f]+=1
                self.roots[f].add(shape(key)[0])
                self.documents[f].add(doc)
                marked.add(f)
        self.positions.update(marked)

    def report(self):
        return dict(families={item[0]:dict(examples=self.positions[i],rows=self.rows[i],
                    roots=len(self.roots[i]),documents=len(self.documents[i])) for i,item in enumerate(BLOCKS)},
                    active_columns=len(self.used),empty_columns=sorted(set(range(52))-self.used.keys()),
                    nnz=sum(self.used.values()))


class Builder:
    def __init__(self):
        self.row=[]
        self.col=[]
        self.starts=[]
        self.docs=[]
        self.stop=0
        self.sample={}
        self.cover=Coverage()
        self.fingerprint=hashlib.sha256()

    def add(self,address,doc,words,i,keys):
        ext=columns(words,i,keys)
        self.cover.add(doc,keys,ext)
        # İki doğal kümenin başlangıcında ve aralıklı olarak çalışma zamanı şemasını doğrula.
        if len(self.starts)%10000==0:
            for j,k in enumerate(keys):
                self.sample[self.stop+j]=features(words,i,{"key":k},"split")
        self.starts.append(self.stop)
        self.docs.append(doc)
        self.fingerprint.update(f"{address}\t{self.stop}\t{len(keys)}\n".encode())
        for j,items in enumerate(ext):
            self.row.extend([self.stop+j]*len(items))
            self.col.extend(items)
        self.stop+=len(keys)

    def finish(self,x,good,n,r):
        require(self.stop==r==len(good) and len(self.starts)==n and x.shape==(r,DIMENSIONS),"Dizin boyutu")
        if self.docs[0]!="P17":
            for row,want in self.sample.items():
                lo,hi=x.indptr[row:row+2]
                require(x.indices[lo:hi].tolist()==want and (x.data[lo:hi]==1).all(),
                        f"Çalışma zamanı özellik sırası · {row}")
        starts=np.asarray(self.starts,dtype=np.int64)
        require((np.diff(np.r_[starts,r])>=2).all() and (np.add.reduceat(good.astype(np.int32),starts)==1).all(),
                "Aday blokları ve olumlu hedef")
        ext=sparse.csr_matrix((np.ones(len(self.row),dtype=np.float32),
              (np.asarray(self.row,dtype=np.int32),np.asarray(self.col,dtype=np.int32))),shape=(r,52))
        require(ext.nnz==len(self.row),"Mükerrer sütun")
        return Block(x,starts,good,ext,self.docs)


class Seen:
    def __init__(self):
        self.forms=set()
        self.gold=set()
        self.pool=set()

    def add(self,words,keys,gold):
        self.forms.update(lower(w) for w in words)
        self.gold.add(lower(shape(gold)[0]))
        self.pool.update(lower(shape(k)[0]) for k in keys)

    def flags(self,word,key):
        root=lower(shape(key)[0])
        return lower(word) not in self.forms,root not in self.gold,root not in self.pool


def read_index():
    docs={r["document"]:r for r in table(PLAN/"belge_rolleri.tsv")}
    guards={v["address"] for v in table(INDEX/"korumalar.tsv")}
    targets={r["address"] for r in table(PRIOR/"cogul_3.tsv")}
    require(len(docs)==271 and len(guards)==1485 and len(targets)==3 and targets<=guards,"P558/P560 kapsamı")
    rows=[]
    with gzip.open(INDEX/"a3_dizin.tsv.gz","rt",encoding="utf8",newline="") as f:
        for number,v in enumerate(csv.DictReader(f,delimiter="\t")):
            address=v["address"]
            role=v["role"]
            hold=v["protected"]=="1"
            require(int(v["example"])==number and (address not in guards or hold)
                    and (v["draft_fit"]=="1")==bool(role=="ranker_fit" and not hold),address)
            rows.append((address,role,int(v["row_start"]),int(v["row_stop"]),hold))
    require(len(rows)==210096,"P21 matris dizini")
    return docs,rows,targets


def validated(current,directory,lab):
    docs,rows,_=directory
    for n,start,addr,role,words,i,keys,v in examples(current):
        a,r,lo,hi,hold=rows[n]
        doc=v["document"]
        require(a==addr and r==role==docs[doc]["previous"] and lo==start and hi==lo+len(keys),addr+" sıra")
        check_block(lab,n,start,keys,v["gold_key"],int(not current))
        yield n,addr,doc,docs[doc]["role"],hold,tuple(words),i,keys,v["gold_key"]


def prepare(tick):
    cfg=read(HERE/"plan.json")["a3"]
    directory=read_index()
    docs,_,targets=directory
    masks={s:np.zeros(210096,dtype=bool) for s in ("a3_fit","a3_stop")}
    builds={s:Builder() for s in (*masks,"helper")}
    seen=Seen()
    lab=labels(NATIVE/"training-labels.npz")
    probes={}
    for count,(n,addr,doc,stage,hold,words,i,keys,gold) in enumerate(validated(True,directory,lab),1):
        if count%40000==0:
            tick(f"Ortak dizin · {count}/189155 · öğrenme ve doğrulama")
        if hold:
            if addr in targets:
                probes[addr]=(doc,words,i,keys,gold)
            continue
        require(stage in masks and not masks[stage][n],addr)
        masks[stage][n]=True
        builds[stage].add(addr,doc,words,i,keys)
        if stage=="a3_fit":
            seen.add(words,keys,gold)
    require(probes.keys()==targets and not (masks["a3_fit"]&masks["a3_stop"]).any(),"Üç koruma ve roller")
    for stage in masks:
        counts=Counter(builds[stage].docs)
        require(counts=={name:int(r["a3_examples"]) for name,r in docs.items() if r["role"]==stage},
                stage+" belge sayıları")
    require(not set(builds["a3_fit"].docs).intersection(builds["a3_stop"].docs),"Belge kesişimi")
    tick("Aday ve hedef denetimi · 576 yardımcı kayıt")
    helpers=read(AUX/"curriculum-train-metadata.json")
    meta=table(INDEX/"yardimci_576.tsv")
    auxlab=labels(AUX/"curriculum-train-labels.npz")
    for j,(v,r) in enumerate(zip(helpers,meta,strict=True)):
        keys=tuple(v["keys"])
        require(r["draft_fit"]=="1" and int(r["example"])==j and int(r["row_start"])==builds["helper"].stop
                and int(r["row_stop"])==int(r["row_start"])+len(keys),"P17 dizini")
        check_block(auxlab,j,int(r["row_start"]),keys,v["gold_key"],None if auxlab[2] is None else auxlab[2][j])
        builds["helper"].add(str(j),"P17",tuple(v["words"]),v["token"],keys)
        seen.add(v["words"],keys,v["gold_key"])
    base=sparse.load_npz(NATIVE/"matrix-split.npz")
    require(base.shape==(944360,DIMENSIONS),"Donmuş P21 matrisi")
    lengths=np.diff(np.r_[lab[0],len(lab[1])])
    blocks={}
    for stage,kind in (("a3_fit","natural"),("a3_stop","validation")):
        selected=np.repeat(masks[stage],lengths)
        blocks[stage]=builds[stage].finish(base[selected],lab[1][selected],
                         cfg[kind+"_examples"],cfg[kind+"_rows"])
    del base
    blocks["helper"]=builds["helper"].finish(sparse.load_npz(AUX/"curriculum-train.npz"),
            auxlab[1],cfg["helper_examples"],cfg["helper_rows"])
    coverage={s:dict(b.cover.report(),partition=b.fingerprint.hexdigest(),
                examples=len(b.docs),rows=b.stop) for s,b in builds.items()}
    coverage["seen"]=dict(forms=len(seen.forms),gold_roots=len(seen.gold),pool_roots=len(seen.pool))
    coverage["matrix_bytes"]=sum(m.data.nbytes+m.indices.nbytes+m.indptr.nbytes
        for b in blocks.values() for m in (b.x,b.extra))
    coverage["checked_native_rows"]=sum(len(builds[k].sample) for k in masks)
    return blocks,coverage,directory,lab,seen,probes
