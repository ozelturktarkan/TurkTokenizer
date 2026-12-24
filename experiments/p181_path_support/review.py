"""Keep linguistic review separate from model labels. Verify live inference and paired counts."""
from collections import Counter, defaultdict
import json
from math import isclose

from experiments.p181_path_support.audit import BASE, P180
from experiments.p181_path_support.consensus import OUT, tokenizer
from experiments.p180_bulk_admission.run import P21, P25, ROOT, read, save
from experiments.p181_path_support.support import TRAIN
from stable_p21 import digest, verify_lock

READINGS = {"R":"Referans yolu daha güçlü","S":"Seçili yol daha güçlü","T":"Belirsiz veya temsil sorunu"}


def lines(path):
    return [json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]


def check_live(engine,targets):
    by_sentence = defaultdict(list)
    for r in targets.values():
        by_sentence[r["text"]].append(r)
    for text,items in by_sentence.items():
        output = engine.analyze_sentence(text)
        if engine.decode(output["input_ids"])!=text:
            raise ValueError("Geri çözülemeyen cümle")
        for r in items:
            s = output["spans"][r["unit"]]
            admission = s["admission"]
            actual = s["proposal"]["path"]["key"] if s["proposal"] else None
            if s["raw"]!=r["word"] or actual!=r["new_path"] or (s["route"]=="MORPH")!=(r["P181"]!="bpe"):
                raise ValueError(f"Canlı yol veya karar değişti {r['id']} {r['word']}")
            a,b = admission["risk_score"],r["new_score"]
            if a!=b and (a is None or b is None or not isclose(a,b,abs_tol=1e-10)):
                raise ValueError("Canlı A2 puanı uyuşmuyor")
    return dict(rows=len(targets),sentences=len(by_sentence))


def main():
    verify_lock()
    receipt = read(P180/"receipt.json")
    if any(digest(root/k)!=v for root,files in ((P180,receipt["outputs"]),(ROOT,receipt["inputs"])) for k,v in files.items()):
        raise ValueError("P180 girdileri veya çıktıları değişmiş")
    risk_file = P180/"P180-yanlis-kabuller.jsonl"
    if digest(risk_file)!=read(P180/"canli-kontrol.json")["mismatch_file_sha256"]:
        raise ValueError("Kuyruk makbuzu değişmiş")
    scored = read(BASE/"puanlar-160.json")
    before = lines(risk_file)
    reviews = {}
    for line in (BASE/"okuma.txt").read_text(encoding="utf8").splitlines():
        ids,k,note = line.split("|")
        for n in map(int,ids.split(",")):
            if n in reviews or k not in READINGS:
                raise ValueError("İnceleme kayıtları çakışıyor")
            reviews[n] = k,note
    if set(reviews)!=set(range(1,161)):
        raise ValueError("Eksik inceleme")
    a = lines(BASE/"kararlar-160.jsonl")
    b = lines(OUT/"kararlar-160.jsonl")
    diagnostics,distribution = [], Counter()
    def key(r):
        return r["id"],r["token"]
    for score,parent,first,second in zip(scored,before,a,b,strict=True):
        n = score["number"]
        if key(score)!=key(parent) or key(first)!=key(parent) or key(second)!=key(parent) or n!=second["number"]:
            raise ValueError("Satır kimlikleri uyuşmuyor")
        k,note = reviews[n]
        distribution[(k,second["reachable"])] += 1
        diagnostics.append(dict(number=n,id=parent["id"],token=parent["token"],word=parent["word"],
             sentence=parent["text"],new_in_P180=second["new_in_P180"],reachable=second["reachable"],
             reference=parent["reference_path"],P180_path=first["old_path"],review=READINGS[k],reason=note,
             proposed_reference_for_review=parent["selected_path"] if k=="S" else None,
             A3_reference_rank=score["reference_rank"],A2_logit=score["a2_logit_contributions"],
             P21_score=score["P21_score"],P180_score=score["P180_score"],P180_cut=score["a2_threshold"],
             P181A=first["P181"],P181B=second["P181"],P181B_path=second["new_path"]))
    (BASE/"inceleme-160.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in diagnostics),encoding="utf8")
    original = lines(P180/"P180-degisen-kararlar.jsonl")
    added = {key(r) for r in original if r["category"]=="dogru_yol" and r["P180_accept"]}
    lost = {key(r) for r in original if r["category"]=="dogru_yol" and not r["P180_accept"]}
    if len(added)!=377 or len(lost)!=153:
        raise ValueError("Kazanım ve kayıp listesi uyuşmuyor")
    summary = {}
    for name,d in (("P181A",BASE),("P181B",OUT)):
        changed = {key(r):r for r in lines(d/"tum-degisimler.jsonl")}
        retained = sum(changed[i]["P181"]=="correct" if i in changed else True for i in added)
        recovered = sum(i in changed and changed[i]["P181"]=="correct" for i in lost)
        summary[name] = dict(retained_from_377=retained,recovered_from_153=recovered,
                             A3_path_changes_among_changed_accepts=sum(r["old_path"]!=r["new_path"] for r in changed.values()))
    inspect = {key(r):r for r in b}
    inspect.update({key(r):r for r in lines(OUT/"tum-degisimler.jsonl")})
    live = check_live(tokenizer(),inspect)
    save(BASE/"denetim.json",dict(review_kind={k:dict(reachable=distribution[k,True],missing=distribution[k,False])
        for k in READINGS},gains=summary,live_B=live,review_is_agent_draft=True,production_selected=False,
        source_list=digest(risk_file)))
    files = [f for d in (BASE,OUT) for f in d.iterdir() if f.is_file() and f.suffix in (".py",".txt",".json",".jsonl") and f.name!="makbuz.json"]
    sources = [TRAIN,P25/"document-plan.json",P21/"calib-aligned-units.jsonl.gz",P21/"dev-aligned-units.jsonl.gz",
               P21/"dev-aligned-source.jsonl.gz",ROOT/"releases/p21-stable/lock.json",P180/"model.json",
               P180/"P180-degisen-kararlar.jsonl",P180/"receipt.json",risk_file,*sorted(P25.glob("fold-*-gate.json"))]
    save(BASE/"makbuz.json",dict(files={str(p.relative_to(ROOT)):digest(p) for p in sorted(files+sources)}))
    print(json.dumps(dict(gains=summary,live=live),ensure_ascii=False))


if __name__=="__main__":
    main()
