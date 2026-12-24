from pathlib import Path
import hashlib
import json
import os
import sys
from copy import deepcopy

BASE=Path(__file__).resolve().parent
LIVE=BASE.parent/"P140-20261126"
sys.path.insert(0,str(LIVE))
sys.dont_write_bytecode=True
from canli import load_selected, local_model, MODEL, evidence, prompt
from candidates_p21 import encodable, encode_path
from anlam import resolve, render_state, noun_reading

ARMS=("metin","p21","olay")
def read(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def save(name,data):
    with (BASE/name).open("x",encoding="utf-8") as stream:
        json.dump(data,stream,indent=2,ensure_ascii=False)
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def inventory(tok,text):
    analysis=tok.analyze_sentence(text)
    assert tok.decode(analysis["input_ids"])==text
    words=[]
    for span in analysis["spans"]:
        surface=span["raw"]
        if not any(ch.isalpha() for ch in surface):continue
        assert text[span["start"]:span["end"]]==surface
        bundle=tok.analyzer.candidates(surface)
        paths={}
        for p in bundle["paths"]:
            if not encodable(p,tok.codec):continue
            ids=encode_path(p,tok.codec,surface)
            record=dict(record_ids=p["registry_analysis"]["record_ids"],token_ids=ids)
            row=paths.setdefault(p["key"],dict(key=p["key"],root=p["root"],root_pos=p["root_pos"],
                       pos=p["final_pos"],events=[e[0] for e in p["events"]],realizations=[]))
            if record not in row["realizations"]:row["realizations"].append(record)
        accepted=span["accepted_path"]
        key=accepted["key"] if accepted else None
        assert key is None or key in paths
        words.append(dict(raw=surface,start=span["start"],end=span["end"],complete=bundle["search_complete"],
                          route=span["route"],baseline_key=key,physical_ids=span["input_ids"],paths=list(paths.values())))
    return words

def prepare():
    tok=load_selected()
    fixtures=read("pilot.json")
    # Select only public inputs. Semantic inference uses just the indexed sentence.
    public=[(r["id"],r["text"],r["question"]) for r in fixtures["rows"]]
    data=[]
    for ident,text,q in public:
        words=inventory(tok,text)
        result=resolve(words)
        semantic=render_state(result)
        frozen=evidence(tok,text)
        messages=dict(metin=prompt(text,q,live=True),p21=prompt(text,q,frozen,live=True))
        addition="\nOlay ve eklerin ortak yorumu:\n"+semantic
        messages["olay"]=prompt(text,q,{"text":frozen["text"]+addition},live=True)
        assert messages["olay"].replace(addition,"",1)==messages["p21"]
        assert messages["p21"].replace("Sözcük çözümlemesi:\n"+frozen["text"]+"\n","",1)==messages["metin"]
        data.append(dict(id=ident,text=text,question=q,words=words,semantic=result,state_text=semantic,prompts=messages))
    tests={}
    eg=inventory(tok,"Defteri Ece'ye verdim.")
    tests["non_target_noun_and_object_first"]=any(r["item"]=="defter" and r["recipient"]=="Ece" and r["owner"]=="unstated" for r in resolve(eg)["readings"])
    eg=inventory(tok,"Ben sana telefonu verdim.")
    damaged=deepcopy(eg)
    target=next(t for t in damaged if t["raw"]=="telefonu")
    target["paths"]=[p for p in target["paths"] if noun_reading(p)!=("CASE_ACC",)]
    tests["no_acc_candidate_no_forced_object"]=resolve(damaged)["status"]=="unsupported"
    partial=deepcopy(eg)
    partial[1]["complete"]=False
    tests["incomplete_search_abstains"]=resolve(partial)["status"]=="unsupported"
    tests["agreement_conflict_abstains"]=resolve(inventory(tok,"Sen sana telefonu verdim."))["status"]=="unsupported"
    tests["genitive_agreement_required"]=resolve(inventory(tok,"Senin telefonu bozuldu."))["status"]=="unsupported"
    assert all(tests.values()),tests
    assert len(data)==len({r["id"] for r in data})==9
    save("girdiler.json",dict(rows=data,controls=tests))
    return data

def main():
    if (BASE/"girdiler.json").exists() or (BASE/"cevaplar.jsonl").exists():raise SystemExit("Bu koşu kaydedilmiş")
    tmp=BASE/"tmp";tmp.mkdir(exist_ok=True)
    for k in ("TMP","TEMP","TMPDIR"):os.environ[k]=str(tmp)
    cfg=json.loads((BASE.parent/"P141-20261126/kosu.json").read_text(encoding="utf-8"))
    exe=LIVE/"runtime/llama-server.exe"
    for p in (MODEL,exe,LIVE/"canli.py"): assert sha(p)==cfg["sha256"][str(p)]
    data=prepare()
    with local_model(exe,BASE) as chat,(BASE/"cevaplar.jsonl").open("x",encoding="utf-8") as out:
        for idx,r in enumerate(data):
            order=ARMS[idx%3:]+ARMS[:idx%3]
            for arm in order:
                answer=chat(r["prompts"][arm])
                assert answer["usage"]["prompt_tokens"]+answer["usage"]["completion_tokens"]<=1024
                record=dict(id=r["id"],arm=arm,**answer)
                out.write(json.dumps(record,ensure_ascii=False)+"\n");out.flush()
            print(r["id"],r["semantic"]["status"],flush=True)
    from stable_p21 import verify_lock,DIRECTORY
    lock=verify_lock()
    save("kosu.json",dict(status="COMPLETE",calls=len(data)*3,arms=ARMS,model=str(MODEL),seed=140,
           max_new_tokens=32,decoding="greedy",training_steps=0,p21_verified=len(lock["files_sha256"]),
           p21_lock_sha256=sha(DIRECTORY/"lock.json"),sha256={str(p):sha(p) for p in
           (MODEL,exe,LIVE/"canli.py",BASE/"anlam.py",Path(__file__),BASE/"pilot.json",BASE/"girdiler.json",BASE/"cevaplar.jsonl")}))

if __name__=="__main__":main()
