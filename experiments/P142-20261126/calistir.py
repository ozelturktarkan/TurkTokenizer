"""P141 karşılaştırması: eski rol istemine yalnız son durum eklenecek."""
from pathlib import Path
import hashlib
import json
import os
import sys

BASE=Path(__file__).resolve().parent
OLD=BASE.parent/"P141-20261126"
LIVE=BASE.parent/"P140-20261126"
sys.dont_write_bytecode=True
sys.path.insert(0,str(LIVE))
from canli import MODEL, local_model, load_selected, prompt
from olay import SPEAKER, ADDRESSEE, Unsupported, object_lookup, token_parts, track, state_text

IDS=("01A","01B","10A","10B","09A","09B")
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def controls(seq_by_id,morph,bindings,acc):
    def subset(id,indices,frames=bindings,lookup=acc):
        seq=seq_by_id[id]
        words=token_parts(seq,morph[" ".join(seq)])
        part=[seq[i] for i in indices]
        return track(part,{"words":[w for i in indices for w in words[i]]},frames,lookup)
    def missing(_):
        raise Unsupported("doğrulanmış nesne adayı yok")
    first=subset("01A",[0])
    rev=subset("01A",[1,0])
    neg=subset("10B",[2])
    unknown_owner=subset("09A",[0],{})
    checks={
        "first_transfer_recipient":first["holders"]=={"anahtar":ADDRESSEE},
        "reversed_event_order":rev["holders"]=={"anahtar":ADDRESSEE} and rev["trace"][0]["after"]==SPEAKER,
        "negative_alone_does_not_initialize_holder":neg["status"]=="SUPPORTED" and not neg["holders"],
        "right_requires_rule":subset("10A",[1,2])["decision"] is None,
        "mismatched_giver_abstains":subset("10A",[1,1])["status"]=="UNKNOWN",
        "unknown_frame_is_not_absence":unknown_owner["status"]=="UNKNOWN" and not unknown_owner["owners"],
        "no_accusative_candidate_abstains":subset("01A",[0],lookup=missing)["status"]=="UNKNOWN",
        "unknown_followup_discards_partial_state":subset("10A",[1,0,1])["status"]=="UNKNOWN",
    }
    assert all(checks.values()), checks
    return checks

def main():
    if any((BASE/name).exists() for name in ("cevaplar.jsonl","girdiler.json","kosu.json")):
        raise SystemExit("Deney kayıtları mevcut")
    tmp=BASE/"tmp";tmp.mkdir(exist_ok=True)
    for k in ("TEMP","TMP","TMPDIR"):os.environ[k]=str(tmp)
    runtime=read(OLD/"kosu.json")
    for path,pin in runtime["sha256"].items():
        assert sha(Path(path))==pin,path
    cases={r["id"]:(r["sentences"],r["question"]) for r in read(OLD/"sorular.json") if r["id"] in IDS}
    historical={r["id"]:r for r in map(json.loads,(OLD/"cevaplar.jsonl").read_text(encoding="utf-8").splitlines()) if r["id"] in IDS}
    assert set(cases)==set(historical)==set(IDS)
    archived=read(OLD/"kanit.json")
    morph,bindings=archived["p21"],archived["p128"]
    acc=object_lookup(load_selected().analyzer)
    checks=controls({i:c[0] for i,c in cases.items()},morph,bindings,acc)
    data=[]
    for id in IDS:
        sentences,question=cases[id]
        text=" ".join(sentences)
        old=historical[id]
        assert (old["context"],old["question"])==(text,question)
        result=track(sentences,morph[text],bindings,acc)
        note=state_text(result)
        extra="\nSon durum:\n"+note
        tail="\n"+text+"\n"+question
        prior=old["responses"]["roller"]["prompt"]
        body=morph[text]["text"]
        if old["role_text"]:body+="\nOlay öğeleri:\n"+old["role_text"]
        assert prior==prompt(text,question,{"text":body},live=True) and prior.endswith(tail)
        message=prior.removesuffix(tail)+extra+tail
        assert extra not in prior and message.replace(extra,"",1)==prior
        data.append(dict(id=id,context=text,question=question,tracker=result,state_note=note,prompt=message,
                         baseline_sha256=hashlib.sha256(prior.encode()).hexdigest()))
    source_files=[OLD/f for f in ("sorular.json","cevaplar.jsonl","kanit.json","degerlendirme.json","kosu.json")]
    source_files += [BASE/"olay.py",Path(__file__),LIVE/"canli.py",MODEL,LIVE/"runtime/llama-server.exe"]
    save(BASE/"girdiler.json",dict(rows=data,controls=checks,source_sha256={str(p):sha(p) for p in source_files}))
    with local_model(LIVE/"runtime/llama-server.exe",BASE) as chat,(BASE/"cevaplar.jsonl").open("x",encoding="utf-8") as f:
        for r in data:
            out=chat(r["prompt"])
            assert out["usage"]["prompt_tokens"]+out["usage"]["completion_tokens"]<=1024
            f.write(json.dumps(dict(id=r["id"],**out),ensure_ascii=False)+"\n");f.flush()
            print(r["id"],r["state_note"],repr(out["answer"]),out["finish_reason"],flush=True)
    from stable_p21 import verify_lock,DIRECTORY
    lock=verify_lock()
    save(BASE/"kosu.json",dict(status="COMPLETE",new_calls=len(data),archive_replays=0,
                              comparison="P141 roller plus state note",decoding="greedy",seed=140,max_tokens=32,
                              gguf_sha256=sha(MODEL),p21_verified_files=len(lock["files_sha256"]),
                              lock_sha256=sha(DIRECTORY/"lock.json"),training_steps=0,
                              files_sha256={n:sha(BASE/n) for n in ("girdiler.json","cevaplar.jsonl")}))

if __name__=="__main__":
    main()
