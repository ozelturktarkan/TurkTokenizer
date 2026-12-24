"""P437 karar dosyasının salt kayıt denetimi. Hiçbir eğitim veya deney çağrısı yok."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES={}
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN={259:"11ebb538a92b10005f63675d40c22c72f2c2c9c8c48b05abf432524e177949e4",
     260:"ff6767fed395708d6ffcefb2e061b48f9f7c1b9a95af32857972a693a3cbfb51",
     436:"6c9d057cdba9604928ff336fb477c4d77e101084d039115096e4725f3dd0b8f0"}


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def pin(p,expected=None):
    key=p.resolve().relative_to(ROOT).as_posix()
    with p.open("rb") as f:
        value=hashlib.file_digest(f,"sha256").hexdigest()
    require((not expected or value==expected) and FILES.setdefault(key,value)==value,key)
    return p


def archive(n):
    folder,=HERE.parent.glob(f"p{n}_*")
    return folder


def run(n):
    base=archive(n)
    name=pin(base/"LATEST_COMPLETE.txt").read_text().strip()
    p=(base/"runs"/name).resolve()
    require(p.parent==(base/"runs").resolve(),n)
    name=p.name
    receipt=p/"receipt.json"
    if n<=260:
        pin(receipt,PIN[n])
        paper=read(pin(base/"inceleme-makbuzu.json"))
        require(paper["archive"]==name and not paper["sealed_test_used"],n)
        for file,sha in paper["output_sha256"].items():
            pin(ROOT/file,sha)
    else:
        state=read(pin(base/"status.json"))
        require(state["state"]=="COMPLETE" and state["run"]=="runs/"+name,n)
        paper=read(pin(base/"kosu_inceleme_makbuzu.json",PIN.get(n)))
        require(paper["run"]==name,n)
        pin(receipt,paper["receipt_sha256"])
        pin(base/"preparation.json",paper["preparation_sha256"])
        for file,sha in paper["outputs"].items():
            pin(base/file,sha)
        r=read(receipt)
        require(r["a1_contract_id"]==A1 and not any(r[k] for k in
                ("applied","production_changed","training_applied","sealed_test_used")),n)
    for file,sha in read(receipt)["outputs"].items():
        pin(p/file,sha)
    return p


def rows(path):
    with gzip.open(path,"rt",encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def lower(s):
    return unicodedata.normalize("NFC",s).replace("I","ı").replace("İ","i").lower()


def address(x):
    return x["id"]+"/"+str(x["token"])


def profile(records):
    return dict(positions=len(records),words=len({r["fold"] for r in records}),
                roots=len({r["root"] for r in records}),documents=len({r["document"] for r in records}),
                unique=len({(r["signature"],r["slot"]) for r in records}),
                root_matches=sum(r["proposal_root"] for r in records),
                status=Counter(r["status"] for r in records),choice=Counter(r["selector"] for r in records),
                registry=Counter(r["lexicon"] for r in records))


def audit():
    selected=read(pin(ROOT/"releases/selected.json"))
    require(selected["release"]=="S06E-P21-Stable-v1.0.0" and selected["A1_optimization_closed"],"P21")
    lock=read(pin(ROOT/"releases/p21-stable/lock.json",selected["lock_sha256"]))
    require(lock["a1_contract_id"]==A1 and lock["vocabulary_size"]==345127,"A1")
    require(read(pin(ROOT/"a23/protocol.json"))["a1_contract_id"]==A1,"A2/A3")
    for name in ("a23/runtime.py","YOL-HARITASI-P257.md","README-STABLE.md"):
        pin(ROOT/name)
    for n,file in [(261,"ON-SOZLUK.md"),(416,"SONUC.md"),(417,"SONUC.md")]:
        pin(archive(n)/file)
    p={n:run(n) for n in (259,260,*range(429,437))}
    ex=archive(436)
    review=(ex/"KOSU-INCELEMESI.md").read_text(encoding="utf8")
    for file in ("desen_kesisimi.py","desen_kesisimi.json"):
        dest=pin(ex/file)
        require(FILES[dest.relative_to(ROOT).as_posix()] in review,file)
    data=read(ex/"desen_kesisimi.json")
    narrow={r["address"] for r in data["details"] if r["seen_pattern"]}
    check=read(p[436]/"result.json")
    comp={r["address"]:r for r in rows(p[436]/"bicimler.jsonl.gz") if r["comparable"]}
    require(len(comp)==check["groups"]["all"]["valid"]==31231,"P436")
    known=set()
    roots=set()
    identity=set()
    for x in rows(p[259]/"units.jsonl.gz"):
        if x["role"] in {"fit","threshold"}:
            known.add(lower(x["raw"]))
            if x["gold_key"]:
                roots.add(lower(json.loads(x["gold_key"])[0]))
        if not x["eligible"] or x["source_alignment"]!="EXACT_WORD":
            continue
        key=address(x)
        r=comp[key]
        require(key not in identity and x["role"]==r["role"] and x["signature"]==r["signature"]
                and x["document"]==r["document"] and x["raw"]==r["raw"] and x["form"]==r["fold"]
                and x["gold_key"]==r["gold_key"] and x["selected_key"]==r["proposal_key"]
                and x["candidate_count"]==r["candidates"] and x["seen"]==(r["surface"]!="new")
                and x["reachable"]==(r["selector"]!="absent"),key)
        identity.add(key)
    require(identity==comp.keys(),"P259")
    missing={k for k,r in comp.items() if r["surface"]=="new" and r["selector"]=="absent"}
    by_stage=Counter()
    for x in read(p[260]/"cases.json"):
        key=address(x)
        r=comp[key]
        require(key in missing and x["gold_key"]==r["gold_key"] and x["signature"]==r["signature"] and
                x["selected_key"]==r["proposal_key"] and {"missing":"missing","other":"other_pos",
                "generated":"typed","direct":"typed"}[x["lexical"]]==r["lexicon"] and
                {"empty":"empty","different_root":"root_gap","same_root_different_pos":"pos_gap",
                 "same_root_and_pos":"path_gap"}[x["all_relation"]]==r["status"],key)
        missing.remove(key)
        by_stage[x["lexical"]]+=1
    require(not missing and sum(by_stage.values())==767,"P260")
    # Yalnız eski kayıtlar. İç kapı rollerindeki kaynak yazım ve birimleri dışla.
    for r in rows(p[435]/"konumlar.jsonl.gz"):
        if r["role"] in {"fit","threshold"} and r["group"]==1:
            known.add(lower(r["raw"]))
            if r["gold_key"]:
                roots.add(lower(json.loads(r["gold_key"])[0]))
    assess=[r for r in comp.values() if r["role"]=="assessment" and r["surface"]=="new"]
    fresh=[r for r in assess if r["fold"] not in known]
    new_roots=[r for r in fresh if not r["reference"]["lemma"] and not r["pool"]["lemma"]
               and r["root"] not in roots and r["root"] not in known]
    strict=[r for r in new_roots if r["address"] in narrow]
    require(len(assess)==check["groups"]["role_assessment"]["valid"],"Bölüm")
    return dict(phase="P437",status="AWAITING_EXPLICIT_APPROVAL",a1_contract_id=A1,
        archive_only=True,experiment_started=False,training_applied=False,calibration_applied=False,
        sealed_test_used=False,production_changed=False,independent_evaluation=False,
        previous=dict(p259_matched=len(identity),p260_matched=sum(by_stage.values()),p260_lexicon=by_stage),
        assessment=dict(new_to_ranker=profile(assess),also_outside_gate_roles=profile(fresh),
            outside_with_new_root=profile(new_roots),also_narrow_pattern=profile(strict),
            narrow_addresses=[r["address"] for r in strict]),runs={n:str(v.name) for n,v in p.items()})


def preserve(p,obj):
    raw=(json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode()
    if p.exists():
        require(p.read_bytes()==raw,p.name)
    else:
        with p.open("xb") as f:
            f.write(raw)


if __name__=="__main__":
    summary=audit()
    preserve(HERE/"summary.json",summary)
    print(summary["previous"])
    for k,v in summary["assessment"].items():
        if isinstance(v,dict):
            print(k,v)
    if "--seal" in sys.argv:
        pin(HERE/"denetle.py")
        pin(HERE/"summary.json")
        for file in (HERE/"KARAR.md",ROOT/"DEVAM-NOKTASI-P437.md"):
            for href in re.findall(r"\]\(([^)]+)\)",pin(file).read_text(encoding="utf8")):
                require((file.parent/href.split("#")[0]).is_file(),href)
        preserve(HERE/"receipt.json",dict(phase="P437",archive_only=True,training=False,calibration=False,
                 automatic_training_launcher=False,sealed_test_used=False,files=FILES))
        print("P437",len(FILES),"dosya doğrulandı")
