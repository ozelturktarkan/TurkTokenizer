"""UfakZeka GGUF ile ham metin ve canlı P21 kanıtını aynı soruda karşılaştır."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener
from contextlib import contextmanager

BASE = Path(__file__).resolve().parent
PROJECT = Path("C:/TurkTokenizer")
MODEL = Path("V:/TurkTokenizer-ModelEgitimi/ufakzeka-1-f16.gguf")
sys.path.insert(0, str(PROJECT))
sys.dont_write_bytecode = True
from turktokenizer import load_selected

CASES = [
    ("Ressam resmi sildi.", "Resmi kim sildi?", "ressam"),
    ("Ressam resmi sildi.", "Resmi silen kimdi?", "ressam"),
    ("Ressam resmi sildi.", "Silinen resim kime aitti?", "Belirtilmedi"),
    ("Yazar ressamın resmini sildi.", "Resmi kim sildi?", "yazar"),
    ("Yazar ressamın resmini sildi.", "Resmi silen kimdi?", "yazar"),
    ("Yazar ressamın resmini sildi.", "Silinen resim kime aitti?", "ressam"),
]

def evidence(tokenizer, text):
    result = tokenizer.analyze_sentence(text)
    assert tokenizer.decode(result["input_ids"]) == text
    words = []
    for span in result["spans"]:
        if not any(c.isalpha() for c in span["raw"]):
            continue
        path = span.get("accepted_path")
        item = dict(raw=span["raw"], route=span["route"])
        if path:
            item.update(root=path["root"], pos=path["root_pos"],
                        suffixes=[event[0] for event in path["events"]])
        words.append(item)
    lines = []
    for w in words:
        if "root" in w:
            suffixes = ", ".join(w["suffixes"]) or "yok"
            lines.append(f"{w['raw']} → kök {w['root']}, tür {w['pos']}, ekler {suffixes}")
        else:
            lines.append(f"{w['raw']} → kabul edilmiş kök/ek çözümlemesi yok")
    return dict(text="\n".join(lines),words=words,release=result["tokenizer_version"],roundtrip=True)

def prompt(text, question, analysis=None, *, live=False):
    if live:
        parts=["Soruyu cümleye göre kısaca cevapla."]
        if analysis is not None:
            parts.append("Sözcük çözümlemesi:\n"+analysis["text"])
        parts.extend((text, question))
        return "\n".join(parts)
    parts=["Cümle: "+text]
    if analysis is not None:
        parts.append("Sözcük çözümlemesi:\n"+analysis["text"])
    parts += ["Soru: "+question,
              "Yalnız cümleye göre cevap ver. Kişinin adını veya mesleğini yalın hâlde tek sözcükle yaz. Cümlede söylenmemişse Belirtilmedi yaz."]
    return "\n".join(parts)

def normalized(s):
    return s.strip().strip('.,!?"\'“”* ').replace("İ","i").replace("I","ı").lower()

@contextmanager
def local_model(exe,out):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1",0))
        port=probe.getsockname()[1]
    root=f"http://127.0.0.1:{port}"
    client=build_opener(ProxyHandler({}))
    def request(path,data=None,timeout=60):
        body=json.dumps(data,ensure_ascii=False).encode() if data is not None else None
        req=Request(root+path,data=body,headers={"Content-Type":"application/json"})
        with client.open(req,timeout=timeout) as response:
            return json.load(response)
    args=[str(exe),"-m",str(MODEL),"--host","127.0.0.1","--port",str(port),
          "-c","1024","-np","1","-t","4","-ngl","0","--no-webui","--jinja"]
    with (out/"llama.log").open("wb") as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+75
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    raise RuntimeError("GGUF açılamadı. "+str(out/"llama.log"))
                try:
                    if request("/health",timeout=2).get("status")=="ok":
                        break
                except (OSError,URLError): pass
                time.sleep(.25)
            else: raise TimeoutError("GGUF yükleme süresi aşıldı")
            model_id=request("/v1/models")["data"][0]["id"]
            def chat(user_text):
                payload=dict(model=model_id,messages=[{"role":"user","content":user_text}],temperature=0,
                             seed=140,repeat_penalty=1.0,max_tokens=32,stream=False)
                resp=request("/v1/chat/completions",payload)
                choice=resp["choices"][0]
                return dict(answer=choice["message"]["content"],finish_reason=choice["finish_reason"],usage=resp["usage"])
            yield chat
        finally:
            if proc.poll() is None:
                proc.terminate()
                try: proc.wait(8)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--metin")
    p.add_argument("--soru")
    p.add_argument("--server",type=Path)
    p.add_argument("--canli", action="store_true")
    args=p.parse_args()
    if args.canli:
        args.metin=input("Cümle (boşsa çıkış): ").strip()
        if not args.metin:
            return
        args.soru=input("Bu cümle hakkında sorun: ").strip()
        if not args.soru:
            return
    if bool(args.metin)!=bool(args.soru): p.error("--metin ve --soru birlikte verilmeli")
    exe=args.server or next((BASE/"runtime").rglob("llama-server.exe"),None) or (Path.home()/".lmstudio/extensions/backends/llama.cpp-win-x86_64-avx2-2.28.2/llama-server.exe")
    out=BASE/("canli-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    tmp=out/"tmp";tmp.mkdir()
    for k in ("TMP","TEMP","TMPDIR"): os.environ[k]=str(tmp)
    pairs=[(args.metin,args.soru,None)] if args.metin else CASES
    with MODEL.open("rb") as f:
        model_sha=hashlib.file_digest(f,"sha256").hexdigest()
    with local_model(exe,out) as chat:
        tok=load_selected()
        evidence_for={c:evidence(tok,c) for c in dict.fromkeys(c for c,_,_ in pairs)}
        with (out/"cevaplar.jsonl").open("x",encoding="utf-8") as stream:
            for text,q,gold in pairs:
                result=dict(context=text,question=q,expected=gold)
                for arm,ev in (("metin",None),("p21",evidence_for[text])):
                    message=prompt(text,q,ev,live=bool(args.metin))
                    answer=chat(message)
                    result[arm]=dict(prompt=message,**answer)
                    if gold is not None:
                        result[arm]["exact"]=normalized(answer["answer"])==normalized(gold)
                stream.write(json.dumps(result,ensure_ascii=False)+"\n");stream.flush()
                print("Soru:",q,flush=True)
                print("Yalnız metin:",result["metin"]["answer"],flush=True)
                print("P21 çözümlemesi:",evidence_for[text]["text"],sep="\n",flush=True)
                print("Metin ve P21:",result["p21"]["answer"],flush=True)
    meta=dict(gguf=str(MODEL),gguf_sha256=model_sha,server=str(exe),sentence_evidence=evidence_for,
              prompt_mode="live_general_v2" if args.metin else "p140_person_v1",
              decoding="greedy",max_new_tokens=32,arms=["metin","p21"],pairs=len(pairs),training_steps=0)
    (out/"deney.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    print(out)

if __name__=="__main__":
    main()
