"""Verify the bulk decision ledger and sample the normal raw-text entry point."""
from collections import Counter, defaultdict
import json
from math import isclose

from a23.runtime import Tokenizer
from context_p21 import prepare_text
from experiments.p180_bulk_admission.model import BASE, tokenizer
from experiments.p180_bulk_admission.run import read, save
from stable_p21 import ROOT, digest


def lines(path):
    with path.open(encoding="utf8") as f:
        yield from map(json.loads,f)


def main():
    directory = BASE/"results"
    receipt = read(directory/"receipt.json")
    for root,files in ((directory,receipt["outputs"]),(ROOT,receipt["inputs"])):
        if any(digest(root/k)!=v for k,v in files.items()):
            raise ValueError("Koşu makbuzu uyuşmuyor")
    data = read(directory/"result.json")
    buckets = defaultdict(list)
    for r in lines(directory/"P180-degisen-kararlar.jsonl"):
        buckets[r["P180_accept"],r["category"]].append(r)
    base,pilot = Tokenizer(),tokenizer(directory)
    audits = []
    for items in buckets.values():
        # First, middle and last cover different portions of the original corpus.
        for index in sorted({0,len(items)//2,len(items)-1}):
            r = items[index]
            text = r["text"]
            plan = prepare_text(text)
            for name,engine in (("P21",base),("P180",pilot)):
                x = engine.analyze_sentence(text)
                if engine.decode(x["input_ids"])!=text:
                    raise ValueError("Kayıpsız kodlama değişti")
                # Source token index and surface offsets are recovered from the
                # original space-separated source, including repeated words.
                tokens = text.split(" ")
                if tokens[r["token"]]!=r["word"]:
                    raise ValueError("Kaynak sözcüğü hizalanmadı")
                start = sum(len(w)+1 for w in tokens[:r["token"]])
                j, = [i for i,u in enumerate(plan.units) if (u.start,u.end)==(start,start+len(r["word"]))]
                span=x["spans"][j]
                if (span["proposal"]["path"]["key"]!=r["selected_path"] or
                        (span["route"]=="MORPH")!=r[name+"_accept"] or
                        not isclose(span["admission"]["risk_score"],r[name+"_score"],abs_tol=1e-10)):
                    raise ValueError("Canlı çıktı önbellek kararına uymuyor")
            audits.append([r["id"],r["token"]])
    risks=[]
    for file in ("P21-yanlis-kabuller.jsonl","P21-diger-kayitlar.jsonl"):
        risks.extend(r for r in lines(directory/file) if r["P180_accept"] and
                     r["category"] in {"aday_eksik","secim_uyusmaz"})
    if len(risks)!=data["source"]["P180"]["wrong"] or len({(r["id"],r["token"]) for r in risks})!=len(risks):
        raise ValueError("Uyuşmaz kabul listesi eksik")
    # Put newly introduced mismatches first, then retain corpus order by ID.
    risks.sort(key=lambda r:(r["P21_accept"],tuple(map(int,r["id"].split("."))) if
                              all(s.isdigit() for s in r["id"].split(".")) else (10**10,),r["token"]))
    path=directory/"P180-yanlis-kabuller.jsonl"
    path.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in risks),encoding="utf8")
    save(directory/"canli-kontrol.json",dict(checked=audits,all_receipt_files_verified=True,
         mismatch_counts=dict(Counter(r["category"] for r in risks)),mismatch_file_sha256=digest(path)))
    print(f"{len(audits)} değişen hedef iki canlı tokenizer ile doğrulandı. {len(risks)} uyuşmaz kabul listelendi.")


if __name__=="__main__":main()
