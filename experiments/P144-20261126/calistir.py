"""P144: aynı cümleler ve sorular, donmuş P143 okumalarının iki satırlık gösterimi."""
from pathlib import Path
import hashlib
import json
import os
import sys
from unittest.mock import patch

BASE = Path(__file__).resolve().parent
OLD = BASE.parent / "P143-20261126"
LIVE = BASE.parent / "P140-20261126"
sys.path.insert(0,str(LIVE))
sys.dont_write_bytecode=True
import canli
from stable_p21 import DIRECTORY, verify_lock

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def rows(path):
    return [json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]

def save(path,value):
    with path.open("x",encoding="utf8") as f:
        json.dump(value,f,ensure_ascii=False,indent=2)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def fingerprint(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()

def short_record(readings):
    # Only the previously computed semantic fields are available here.
    event, = {(r["event"],r["item"],r["giver"],r["recipient"]) for r in readings}
    action,item,giver,recipient = event
    people = {"speaker":"konuşan kişi","addressee":"hitap edilen kişi"}
    if action=="transfer":
        action_text=f"{item} verildi (veren: {people.get(giver,giver)}, alan: {people.get(recipient,recipient)})."
    else:
        verb={"break":"bozuldu","go_missing":"kayboldu","unknown":"için olay belirtilmemiş"}[action]
        action_text=f"{item} {verb}."
    owner_set=frozenset(r["owner"] for r in readings)
    names={frozenset(["unstated"]):"belirtilmemiş.",
           frozenset(["third"]):"üçüncü kişi; adı belirtilmemiş.",
           frozenset(["addressee"]):"hitap edilen kişi.",
           frozenset(["addressee","third"]):"hitap edilen kişi veya üçüncü kişi; hangisi olduğu belirsiz.",
           frozenset(["unstated","third"]):"sahip belirtilmemiş olabilir veya üçüncü kişinin olabilir; kesin değil."}
    return "Olay: "+action_text+"\nSahip: "+names[owner_set]

def prepare():
    old_receipt=read(OLD/"kosu.json")
    for name,h in old_receipt["sha256"].items():
        assert sha(Path(name))==h,name
    assert sha(DIRECTORY/"lock.json")==old_receipt["p21_lock_sha256"]
    cases={r["id"]:r for r in read(OLD/"pilot.json")["rows"]}
    data=[]
    baseline={r["id"]:r for r in rows(OLD/"cevaplar.jsonl") if r["arm"]=="olay"}
    for r in read(OLD/"girdiler.json")["rows"]:
        i=r["id"]; assert (r["text"],r["question"])==(cases[i]["text"],cases[i]["question"])
        plain=r["prompts"]["metin"]
        head,rest=plain.split("\n",1)
        assert rest==r["text"]+"\n"+r["question"]
        assert r["prompts"]["olay"].startswith(head+"\n") and r["prompts"]["olay"].endswith("\n"+rest)
        note=short_record(r["semantic"]["readings"])
        assert note==short_record(list(reversed(r["semantic"]["readings"])))
        msg="\n".join([head,note,rest])
        assert msg.replace(note+"\n","",1)==plain and "Sözcük çözümlemesi:" not in msg
        data.append(dict(id=i,record=note,prompt=msg,previous_prompt_sha256=fingerprint(r["prompts"]["olay"]),
                         previous_prompt_tokens=baseline[i]["usage"]["prompt_tokens"]))
    assert len(data)==len({r["id"] for r in data})==9 and {r["id"] for r in data}==set(cases)==set(baseline)
    protocol=dict(primary_baseline="P143 olay", grading=read(OLD/"pilot.json")["grades"],
                  extra_diagnostic="Ece'yi açıkça sahip ilan etme, sahipliği doğru açıklama ve Ece'ye vermeyi bildirme ayrı kaydedilir.",
                  reuse="P143 soruları, cümleleri, semantik okumaları, yönergesi ve üretim ayarları sabit. Yalnız görünür kanıt iki satıra indirildi.",
                  length="Ana ölçüm 32 yeni token. Kesilen cevaplar olursa aynı istemle ayrıca 96 token kontrolü yapılır.",
                  sources={str(OLD/n):sha(OLD/n) for n in ("kosu.json","girdiler.json","pilot.json","cevaplar.jsonl","degerlendirme.json")})
    save(BASE/"girdiler.json",dict(protocol=protocol,rows=data))
    return data

def length_control(chat,message):
    request=canli.Request
    def extended(url,data=None,**kwargs):
        if url.endswith("/v1/chat/completions"):
            payload=json.loads(data)
            assert payload["max_tokens"]==32
            payload["max_tokens"]=96
            data=json.dumps(payload,ensure_ascii=False).encode()
        return request(url,data=data,**kwargs)
    with patch.object(canli,"Request",extended):
        return chat(message)

def main():
    tmp=BASE/"tmp"
    tmp.mkdir(exist_ok=True)
    for k in ("TEMP","TMP","TMPDIR"):os.environ[k]=str(tmp)
    if any((BASE/n).exists() for n in ("girdiler.json","cevaplar.jsonl","kosu.json")):
        raise SystemExit("Deney kaydı zaten var.")
    data=prepare()
    truncated=[]
    exe=LIVE/"runtime/llama-server.exe"
    with canli.local_model(exe,BASE) as chat,(BASE/"cevaplar.jsonl").open("x",encoding="utf8") as stream:
        for r in data:
            out=chat(r["prompt"])
            tokens=out["usage"]["prompt_tokens"]
            assert tokens<r["previous_prompt_tokens"] and tokens+out["usage"]["completion_tokens"]<=1024
            stream.write(json.dumps(dict(id=r["id"],**out),ensure_ascii=False)+"\n"); stream.flush()
            if out["finish_reason"]=="length":
                truncated.append((r,out))
        follow=[]
        for r,old in truncated:
            ext=length_control(chat,r["prompt"])
            follow.append(dict(id=r["id"],same_prefix=ext["answer"].startswith(old["answer"].rstrip()),**ext))
        save(BASE/"uzunluk.json",follow)
    lock=verify_lock()
    save(BASE/"kosu.json",dict(status="COMPLETE",primary_calls=len(data),length_calls=len(truncated),
         training_steps=0,seed=140,decoding="greedy",max_new_tokens=32,
         p21_lock_sha256=sha(DIRECTORY/"lock.json"),p21_verified=len(lock["files_sha256"]),
         sha256={str(p):sha(p) for p in (canli.MODEL,exe,LIVE/"canli.py",Path(__file__),BASE/"girdiler.json",BASE/"cevaplar.jsonl",BASE/"uzunluk.json")}))
    print("Tamamlandı",len(data),len(truncated),flush=True)

if __name__=="__main__":
    main()
