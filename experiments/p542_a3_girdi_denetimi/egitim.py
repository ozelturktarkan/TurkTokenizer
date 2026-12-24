"""Puanlama yapmadan P21 örnek ve matris sırasını denetle."""
from collections import Counter
import hashlib
import json

from .hazirla import require,read,stream,EXTRA,NATIVE
from path_ranker_p21 import features,DIMENSIONS
from context_p21 import prepare_text
from r5.lexicon import lower
import numpy as np


def fingerprint(seq):
    return hashlib.sha256(json.dumps(seq,ensure_ascii=False).encode()).hexdigest()


def labels(file,rows,examples):
    with np.load(file,allow_pickle=False) as batch:
        starts=batch["starts"]
        good=batch["good"]
        group=batch["inner_group"] if "inner_group" in batch.files else None
    require(starts.shape==(examples,) and good.shape==(rows,) and starts[0]==0 and
            starts.dtype.kind in "iu" and good.dtype.kind=="b" and
            (np.diff(np.r_[starts,rows])>=2).all() and
            (np.add.reduceat(good.astype(np.int32),starts)==1).all(),file.name+" hedef dizisi")
    return starts,good,group


def matrix(file,rows,ones=False):
    # Veriyi ve sütun dizisini aynı anda bellekte tutma.
    with np.load(file,allow_pickle=False) as batch:
        ptr=batch["indptr"]
        require(batch["format"].item()==b"csr" and batch["shape"].tolist()==[rows,DIMENSIONS]
                and ptr.shape==(rows+1,) and ptr[0]==0 and (np.diff(ptr)>=0).all(),file.name+" CSR")
        vals=batch["data"]
        require(vals.shape==(int(ptr[-1]),) and np.isfinite(vals).all()
                and (not ones or (vals==1).all()),file.name+" özellik değerleri")
        del vals
        idx=batch["indices"]
        require(idx.shape==(int(ptr[-1]),) and idx.dtype.kind in "iu" and
                (not idx.size or (idx.min()>=0 and idx.max()<DIMENSIONS)),file.name+" sütunlar")
    return ptr,idx


def aux_data():
    authored=read(EXTRA/"curriculum-train-metadata.json")
    ptr,_=matrix(EXTRA/"curriculum-train.npz",1494)
    pair,_=matrix(EXTRA/"paired-train.npz",288)
    starts,good,_=labels(EXTRA/"curriculum-train-labels.npz",1494,576)
    require(len(authored)==len(starts),"P17 örnek sayısı")
    stamps=set()
    diff=0
    for i,v in enumerate(authored):
        plan=prepare_text(v["text"])
        parts=[lower(plan.text[u.start:u.end]) for u in plan.units if u.kind!="LAYOUT"]
        stamps.add(fingerprint(parts))
        lo=int(starts[i])
        hi=int(starts[i+1]) if i+1<len(starts) else len(good)
        require(v["words"][v["token"]]==v["raw"] and v["gold_key"] in v["keys"],"P17 metin")
        diff+=int(good[lo:hi].tolist()!=[k==v["gold_key"] for k in v["keys"]])
    return stamps,dict(examples=len(authored),rows=len(ptr)-1,paired_rows=len(pair)-1,label_differences=diff)


def same_row(ptr,idx,row,expected):
    return idx[ptr[row]:ptr[row+1]].tolist()==expected


def matrix_order(sid,expected,source):
    """P21 fiziksel sırasını koru. Kaynak sözcük sırası farklı olabilir."""
    pending=set(expected)
    require(len(pending)==len(expected),sid+" yinelenen kaynak konumu")
    ordered=[]
    for _ in expected:
        v=next(source,None)
        require(v is not None and v["id"]==sid,sid+" P21 eksik cümle kaydı")
        i=v["token"]
        require(type(i) is int and i in pending,f"{sid}/{i} P21 yinelenen veya beklenmeyen konum")
        pending.remove(i)
        ordered.append((i,v))
    require(not pending,sid+" eksik P21 konumu")
    return ordered


class Natural:
    def __init__(self):
        self.ptr,self.idx=matrix(NATIVE/"matrix-split.npz",944360,True)
        self.starts,self.good,self.codes=labels(NATIVE/"training-labels.npz",944360,210096)
        require(self.codes is not None and self.codes.shape==self.starts.shape,"P21 rol dizisi")
        self.meta=iter(stream(NATIVE/"example-metadata.jsonl.gz"))
        self.n=self.rows=0
        self.origins=Counter()
        self.bad=0
        self.first=[]
        self.order_diff=0
        self.reordered=0

    def sentence(self,s,batch,plan,bounds,values):
        sid=s["id"]
        require(len(batch)==len(values)==len(bounds),sid+" cümle boyu")
        expected=[i for i,b in enumerate(batch) if b["metadata"]]
        ordered=matrix_order(sid,expected,self.meta)
        self.reordered+=int(expected!=[i for i,_ in ordered])
        sizes={}
        for i,v in ordered:
            require(batch[i]["address"]==f"{sid}/{i}",sid+" P435 adresi")
            sizes[i]=self._add(v,s,batch[i],plan,bounds,values[i])
        return sizes

    def _add(self,v,s,ref,plan,bounds,observed):
        from .girdi import shape
        address=ref["address"]
        i=int(address.rsplit("/",1)[1])
        require(v and v["id"]==s["id"] and v["token"]==i and
                v["document"]==s["document"] and v["context_signature"]==s["signature"] and
                v["label_origin"]==ref["origin"] and v["unit"]==ref["unit"] and
                v["inner_group"]==ref["group"]==self.codes[self.n] and v["gold_key"]==ref["gold_key"],
                address+" P21 hizası")
        j=v["unit"]
        u=plan.units[j]
        words=plan.words(u)
        require(u.index==v["context_index"] and words[u.index]==v["raw"]==plan.text[u.start:u.end],
                address+" P21 sözcüğü")
        lo,hi,exact=bounds[i]
        if v["label_origin"]=="EXACT_WORD":
            require(j==exact and v["raw"]==ref["raw"],address+" tam sözcük")
        else:
            require(v["label_origin"]=="PROJECTED_WORD" and exact is None and lo<=u.start<u.end<=hi
                    and v["raw"]==ref["core"],
                    address+" tek çekirdek")
        keys=v["keys"]
        begin=self.rows
        stop=begin+len(keys)
        end=int(self.starts[self.n+1]) if self.n+1<len(self.starts) else len(self.good)
        require(begin==self.starts[self.n] and stop==end and len(keys)==len(set(keys))>=2 and
                self.good[begin:stop].tolist()==[k==v["gold_key"] for k in keys],address+" olumlu yol")
        self.order_diff+=int(keys!=sorted(keys))
        if isinstance(observed,list):
            common,varied,stamp=shape(tuple(sorted(keys)))
            require(observed[1:]==[common,len(keys),int(varied),stamp],address+" A3 anahtarları")
        for row,k in enumerate(keys,begin):
            computed=features(words,u.index,{"key":k},"split")
            if not same_row(self.ptr,self.idx,row,computed):
                self.bad+=1
                if len(self.first)<20:
                    self.first.append(dict(address=address,row=row))
        self.rows=stop
        self.origins[v["label_origin"]]+=1
        self.n+=1
        return len(keys)

    def finish(self):
        require(next(self.meta,None) is None and self.n==210096 and self.rows==944360 and
                self.origins=={"EXACT_WORD":210010,"PROJECTED_WORD":86},"P21 matris kapsamı")
        return dict(examples=self.n,rows=self.rows,origins=self.origins,dimensions=DIMENSIONS,
                    nonzero=int(self.ptr[-1]),row_differences=self.bad,first_differences=self.first,
                    order_differences=self.order_diff,reordered_sentences=self.reordered)
