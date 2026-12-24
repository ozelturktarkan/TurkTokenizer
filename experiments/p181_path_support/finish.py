"""Publish paired source-word results and verify the implemented rule on raw text."""
from collections import Counter
import json

from experiments.p181_path_support.audit import BASE,P180
from experiments.p181_path_support.combined import OUT,tokenizer
from experiments.p181_path_support.review import check_live,lines
from experiments.p180_bulk_admission.run import ROOT,read,save
from stable_p21 import digest,verify_lock


def key(r):
    return r["id"],r["token"]


def main():
    verify_lock()
    old = read(BASE/"makbuz.json")["files"]
    if any(digest(ROOT/k)!=v for k,v in old.items()):
        raise ValueError("Önceki denetimin dosyası değişti")
    result = read(OUT/"sonuc.json")
    audit = read(BASE/"puanlar-160.json")
    rows = lines(OUT/"kararlar-160.jsonl")
    draft = lines(BASE/"inceleme-160.jsonl")
    changes = {key(r):r for r in lines(OUT/"tum-degisimler.jsonl")}
    check = dict(changes)
    check.update({key(r):r for r in rows if r["new_in_P180"]})
    live = check_live(tokenizer(),check)
    gains = lines(P180/"P180-degisen-kararlar.jsonl")
    added = [key(r) for r in gains if r["P180_accept"] and r["category"]=="dogru_yol"]
    lost = [key(r) for r in gains if not r["P180_accept"] and r["category"]=="dogru_yol"]
    retained = sum(k not in changes or changes[k]["P181"]=="correct" for k in added)
    recovered = sum(k in changes and changes[k]["P181"]=="correct" for k in lost)
    if len(added)!=377 or len(lost)!=153:
        raise ValueError("P180 eşleştirme sayıları farklı")
    details = []
    notes = ["# P180’in 160 referans uyuşmazlığı için inceleme",
             "","Her satır mevcut DEV cümlesine göre bir ajan değerlendirmesidir. Özgün referans ve model ölçümü korunmuştur. İlk 24 satır P180’in eklediği kabullerdir.",
             "","| No | Sözcük | Referans A1’de | Dilsel değerlendirme | Birleşik pilot | Gerekçe |",
             "|---:|---|---|---|---|---|"]
    scores = ["# P180’in yeni açtığı 24 uyuşmaz kabul","",
              "A3 farkları seçilen yol eksi referans yolu olarak verilmiştir. Pozitif değer seçilen yolu öne çıkarır. A2 terimleri log-olasılık oranına eklenir. P180 eşiği 0,88184’tür. Tam puanlar ve tüm rakipler puanlar-160.json içinde yer alır.","",
              "| No | Sözcük | A1 aday sayısı | Referans sırası | A3 yerel fark | A3 bağlam farkı | P21 A2 | P180 A2 | A2’nin en büyük pozitif terimi |",
              "|---:|---|---:|---:|---:|---:|---:|---:|---|"]
    fmt = lambda x:f"{x:.3f}".replace(".",",")
    for r,s,a in zip(rows,draft,audit,strict=True):
        if key(r)!=key(s) or key(r)!=key(a):
            raise ValueError("İnceleme satırları kaymış")
        details.append(dict(s,P181D=r["P181"],P181D_path=r["new_path"]))
        state = {"bpe":"BPE","correct":"Doğru kabul","wrong":"Uyuşmaz kabul"}[r["P181"]]
        notes.append(f"| {r['number']} | {r['word']} | {'Var' if r['reachable'] else 'Yok'} | {s['review']} | {state} | {s['reason']} |")
        if r["new_in_P180"]:
            rank = a["reference_rank"]
            diag = [str(rank["rank"]),fmt(rank["local"]),fmt(rank["context"])] if rank else ["—"]*3
            family,value = max(a["a2_logit_contributions"].items(),key=lambda t:t[1])
            scores.append("| "+" | ".join([str(r["number"]),r["word"],str(len(a["candidates"])),*diag,fmt(a["P21_score"]),fmt(a["P180_score"]),family+" +"+fmt(value)])+" |")
    (OUT/"inceleme-160.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in details),encoding="utf8")
    (BASE/"INCELEME-160.md").write_text("\n".join(notes)+"\n",encoding="utf8")
    (BASE/"PUANLAR-24.md").write_text("\n".join(scores)+"\n",encoding="utf8")
    new = [r for r in changes.values() if r["P180"]!="wrong" and r["P181"]=="wrong"]
    (OUT/"tum-uyusmaz-kabuller.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in
        [r for r in rows if r["P181"]=="wrong"]+new),encoding="utf8")
    queue = lines(OUT/"tum-uyusmaz-kabuller.jsonl")
    if len(queue)!=len({key(r) for r in queue}) or len(queue)!=result["source"]["P181"]["wrong"]:
        raise ValueError("Son uyuşmazlık listesi eksik")
    save(OUT/"denetim.json",dict(live=live,retained_from_377=retained,recovered_from_153=recovered,
                                 mismatches=len(queue),real_corrected=sum(r["P181"]=="correct" for r in rows),
                                 review_closed=Counter(r["review"] for r in details if r["P181D"]=="bpe"),
                                 same_changed_paths=sum(r["old_path"]==r["new_path"] for r in changes.values()),
                                 changed_cases=len(changes),production_selected=False))
    dirs = [BASE,OUT,BASE/"islev",BASE/"belgeli"]
    receipts = {**old,**{str(p.relative_to(ROOT)):digest(p) for d in dirs for p in d.iterdir()
                if p.is_file() and p.name!="son-makbuz.json"}}
    save(OUT/"son-makbuz.json",dict(files=receipts))
    print((OUT/"denetim.json").read_text(encoding="utf8"))


if __name__=="__main__":
    main()
