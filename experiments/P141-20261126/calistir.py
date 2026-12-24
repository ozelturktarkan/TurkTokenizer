"""P141: sabit karşıt sorular, serbest cevap, etiketlerden bağımsız kanıt."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import os
import subprocess
import sys

BASE = Path(__file__).resolve().parent
EXP = BASE.parent
LIVE = EXP / "P140-20261126"
P128 = EXP / "P128-20260924"
sys.path[:0] = [str(LIVE), str(EXP/"P132-20261125/scripts")]
sys.dont_write_bytecode = True
from canli import MODEL, evidence, local_model, prompt, load_selected
from evidence_legacy import clause, UNKNOWN, ABSENT

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def dump(path, value):
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)

def bindings(sentences):
    cmd = [P128/"bin/binding.exe", EXP/"P81-20260916/data", P128/"data/frames.json",
           EXP/"P84-20260916/data/bpe.bin"]
    requests = "".join(json.dumps({"op":"analyze","text":s},ensure_ascii=False)+"\n" for s in sentences)
    with (BASE/"native.log").open("wb") as log:
        run = subprocess.run(cmd, input=requests.encode("utf-8"), stdout=subprocess.PIPE,
                             stderr=log, check=True, timeout=180, creationflags=subprocess.CREATE_NO_WINDOW)
    result = {}
    for text,line in zip(sentences,run.stdout.splitlines(),strict=True):
        row=json.loads(line)
        if not row["ok"]:
            result[text]={"native_status":"REJECTED","error":row.get("error"),"decoded":{"status":UNKNOWN}}
            continue
        raw=row["result"]["binding"]
        decoded=clause(text,raw,"C1")
        result[text]={"native_status":raw.get("status"),"decoded":decoded}
    return result

def role_text(sentences, events):
    lines=[]
    for index,sentence in enumerate(sentences,1):
        frame=events[sentence]["decoded"]
        if frame["status"]==UNKNOWN:
            continue
        parts=[]
        for name,field in (("eylem","predicate"),("özne","subject"),("nesne","object")):
            atom=frame[field]
            assert sentence[atom["source"]["start"]:atom["source"]["end"]]==atom["raw"]
            parts.append(f"{name}={atom['raw']}")
        owner="açık sahip belirtilmemiş" if frame["status"]==ABSENT else frame["owner"]["raw"]
        lines.append(f"{index}. cümle | "+" | ".join(parts+[f"açık sahip={owner}"]))
    return "\n".join(lines)

def main():
    if (BASE/"cevaplar.jsonl").exists():
        raise SystemExit("Çıktı zaten mevcut")
    tmp=BASE/"tmp"
    tmp.mkdir(exist_ok=True)
    for name in ("TEMP","TMP","TMPDIR"): os.environ[name]=str(tmp)
    os.environ["TURKTOKENIZER_LOOKUP_INDEX"]=str(EXP/"P111-20260923/data/lookup-index.bin")
    data=json.loads((BASE/"sorular.json").read_text(encoding="utf-8"))
    # Expectations and grading criteria are never passed into the prompt builder.
    inputs=[(r["id"],r["sentences"],r["question"]) for r in data]
    assert len(inputs)==len({i for i,_,_ in inputs})==20
    sentences=list(dict.fromkeys(s for _,seq,_ in inputs for s in seq))
    events=bindings(sentences)
    tok=load_selected()
    evidence_by_text={t:evidence(tok,t) for t in dict.fromkeys(" ".join(seq) for _,seq,_ in inputs)}
    dump(BASE/"kanit.json",dict(p128=events,p21=evidence_by_text))
    binary=LIVE/"runtime/llama-server.exe"
    pins={str(path):sha(path) for path in [MODEL,binary,P128/"bin/binding.exe",P128/"data/frames.json",
              BASE/"sorular.json",Path(__file__),LIVE/"canli.py",EXP/"P132-20261125/scripts/evidence_legacy.py"]}
    count=Counter()
    with local_model(binary,BASE) as chat,(BASE/"cevaplar.jsonl").open("x",encoding="utf-8") as stream:
        for i,seq,q in inputs:
            text=" ".join(seq)
            ev=evidence_by_text[text]
            fields=role_text(seq,events)
            prompts={"metin":prompt(text,q,live=True),"p21":prompt(text,q,ev,live=True)}
            prompts["roller"]=prompt(text,q,{"text":ev["text"]+"\nOlay öğeleri:\n"+fields},live=True) if fields else prompts["p21"]
            row={"id":i,"context":text,"question":q,"role_text":fields,"responses":{}}
            for arm,message in prompts.items():
                reuse=arm=="roller" and message==prompts["p21"]
                if reuse:
                    output=row["responses"]["p21"]["output"]
                else:
                    output=chat(message)
                count["reuse" if reuse else "calls"]+=1
                row["responses"][arm]={"prompt":message,"output":output,"reused_from":"p21" if reuse else None}
            stream.write(json.dumps(row,ensure_ascii=False)+"\n")
            stream.flush()
            print(i,"alan var" if fields else "alan yok",flush=True)
    dump(BASE/"kosu.json",dict(questions=len(inputs),arms=3,generated=count["calls"],reused=count["reuse"],
                              unique_sentences=len(sentences),native_status=dict(Counter(v["native_status"] for v in events.values())),
                              model="ufakzeka-1-f16.gguf",decoding="greedy",max_new_tokens=32,sha256=pins,training_steps=0))

if __name__=="__main__":
    main()
