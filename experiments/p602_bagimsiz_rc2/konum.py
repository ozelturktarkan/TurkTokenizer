"""Adres ve dizi karşılaştırması. Bu modül kurulan pakete girmez."""
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
from experiments.p543_kontrollu_a3.dosya import atomic, require
from .hazirla import GOALS, RUN
from .istemci import signatures


def table(name):
    path = RUN/name
    with (gzip.open if name.endswith(".gz") else open)(path, "rt", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def index():
    book = defaultdict(list)
    seen = set()
    for r in table("kararlar.tsv.gz"):
        addr = r["address"]
        prefix, pair = addr.rsplit("/", 1)
        lo, hi = map(int, pair.split(":"))
        require(addr not in seen and prefix==r["panel"]+"/"+r["sentence"] and lo<hi, addr)
        seen.add(addr)
        book[r["panel"], r["sentence"]].append((lo, hi, r))
    require(len(seen)==GOALS["positions"], "P601 adres sayısı")
    return book


def overlap(trace, lo, hi):
    return [s for s in trace if s[0]<hi and s[1]>lo]


def decision(panel, parts, lo, hi):
    ids = [i for s in parts for i in s[4]]
    if len(parts)==1 and parts[0][:2]==[lo, hi]:
        return parts[0][2], parts[0][3] or "", ids
    if not parts:
        return "NONE", "", []
    if panel=="DEV":
        return "SPLIT", "", ids
    return ("PARTIAL" if any(s[2]=="MORPH" for s in parts) else "BPE"), "", ids


def compare_ids(before, after):
    # Sıra cümle başına yeniden başlar. Eklenen ve silinen kimlikler kaybolmaz.
    a = [x for s in before for x in s[4]]
    b = [x for s in after for x in s[4]]
    shared = sum(i==j for i,j in zip(a,b))
    return len(a), len(b), shared


def tsv(fields, records):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue().encode("utf8")


class Audit:
    def __init__(self):
        self.book = index()
        self.unaligned = {r["address"]:r for r in table("hizasiz_2.tsv")}
        self.protected = {k:{r["address"] for r in table(name)} for k,name in (
            ("history","tarihsel_489.tsv"), ("blocks","engel_27.tsv"),
            ("same_ids","sabit_dizi_12.tsv"), ("prior4","coklu_yol_4.tsv"))}
        self.expected = Counter()
        self.matched = Counter()
        self.totals = Counter(reused=0, positions=0, same_positions=0, matched=0, same_unaligned=0)
        self.rows = []
        self.differences = []

    def add(self, name, doc, base, answer):
        panel = name.split("_")[0]
        sid = doc["sentence"]
        expected = signatures(base)
        require(answer.keys()==expected.keys(), name+" · karşılaştırma alanları")
        fields = [k for k,v in expected.items() if v!=answer[k]]
        before, after = expected["trace"], answer["trace"]
        n, m, shared = compare_ids(before, after)
        require(n==base["tokens"] and m==answer["tokens"], sid+" · dizi uzunluğu")
        self.totals.update(sentences=1, units=len(after), tokens=m, expected_tokens=n, same_tokens=shared,
                           matched=int(not fields))
        self.totals[panel] += 1
        if fields:
            self.differences.append(dict(batch=name, sentence=sid, fields=fields,
                                         expected_tokens=n, tokens=m, same_tokens=shared))
        for lo,hi,r in self.book.pop((panel,sid), []):
            addr = r["address"]
            lhs, rhs = overlap(before,lo,hi), overlap(after,lo,hi)
            prior = decision(panel,lhs,lo,hi)
            current = decision(panel,rhs,lo,hi)
            require(doc["text"][lo:hi]==r["raw"] and lhs and
                    prior==(r["live_route"], r["live_choice"], json.loads(r["live_ids"])),
                    addr+" · P601 konum ve iz bağı")
            changed = [key for key,x,y in zip(("route","choice","ids"),prior,current,strict=True) if x!=y]
            if lhs!=rhs:
                changed.append("spans")
            flags = [k for k,v in self.protected.items() if addr in v]
            for k,ok in (("gains",r["group"]=="gains"), ("correct",r["live_state"]=="correct"),
                         ("original",r["p571_state"]=="correct"), ("token",r["live_token"]=="True"),
                         ("original_token",r["p571_token"]=="True"), ("remaining",r["live_state"]=="wrong"),
                         ("token_gains",r["p571_token"]!="True" and r["live_token"]=="True")):
                if ok:
                    flags.append(k)
            self.expected.update(flags)
            if not changed:
                self.matched.update(flags)
            self.totals.update(positions=1, same_positions=int(not changed))
            self.totals[panel+"_positions"] += 1
            self.rows.append(dict(address=addr, matched=not changed, fields=",".join(changed),
                                  guards=",".join(flags), expected_route=prior[0], route=current[0],
                                  expected_choice=prior[1], choice=current[1],
                                  expected_ids=json.dumps(prior[2]), ids=json.dumps(current[2])))
        for s in before:
            addr = f"{panel}/{sid}/{s[0]}:{s[1]}"
            if addr in self.unaligned:
                row = self.unaligned.pop(addr)
                require(s[2:]==["MORPH",row["choice"],json.loads(row["ids"])],addr+" · hizasız kaynak")
                self.totals["same_unaligned"] += int(s in after)

    def finish(self, out, batches):
        t = self.totals
        require(not self.book and not self.unaligned and len(batches)==51
                and (t["DEV"],t["P225"],t["DEV_positions"],t["P225_positions"])==(1985,512,23478,4972)
                and t["sentences"]==GOALS["sentences"]==t["matched"]+len(self.differences)
                and t["expected_tokens"]==GOALS["tokens"] and t["positions"]==GOALS["positions"],
                "P601 kayıt kapsamı")
        require(self.expected=={k:v for k,v in GOALS.items() if k not in ("positions","sentences","tokens")},
                "P601 koruma adresleri")
        bad = [r for r in self.rows if not r["matched"]]
        cols = list(self.rows[0])
        atomic(out/"konumlar.tsv.gz",gzip.compress(tsv(cols,self.rows),compresslevel=4,mtime=0))
        atomic(out/"farklar.tsv",tsv(cols,bad))
        ok = (not self.differences and not bad and t["same_positions"]==t["positions"]
              and t["same_tokens"]==t["tokens"]==t["expected_tokens"]
              and self.expected==self.matched and t["same_unaligned"]==2)
        guards = {k:dict(expected=n,matched=self.matched[k]) for k,n in self.expected.items()}
        return dict(totals=dict(t),differences=self.differences,guards=guards,exact=ok,batches=batches)
