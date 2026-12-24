"""Join one linguistic reading per occurrence to both cohorts and their original outcomes."""
from collections import Counter, defaultdict
import json

from experiments.p183_review.extract import BASE, P180, P181, P21, ROOT, RUN, digest, lines, read, token

VERDICTS = {"A":"Belirtme yolu", "P":"İyelik yolu",
            "a":"Belirtme işlevi, tam yol belirsiz","p":"İyelik işlevi, tam yol belirsiz",
            "x":"İki adayın dışında","?":"Karar açık"}


def load_readings():
    result = {}
    for line in (BASE/"okuma.txt").read_text(encoding="utf8").splitlines():
        ids,verdict,note = line.split("|")
        for i in ids.split(","):
            if i in result or verdict not in VERDICTS:
                raise ValueError(i)
            result[i] = verdict,note
    return result


def ref_assessment(side,verdict):
    if verdict in ("A","P"):
        return "destekli" if side==verdict else "şüpheli"
    if verdict=="x" and side!="X":
        return "şüpheli"
    if verdict in ("a","p") and side in ("A","P") and side!=verdict.upper():
        return "şüpheli"
    return "tam yol açık"


def main():
    source = list(lines(BASE/"kayitlar.jsonl"))
    notes = load_readings()
    read_once, sets, counters = {}, defaultdict(set), defaultdict(Counter)
    tables = defaultdict(list)
    full = []
    base_cut = read(P180/"model.json")["threshold"]
    for r in source:
        k,i,g = token(r),r["case"],r["group"]
        if i in notes:
            if k in read_once:
                raise ValueError("Tek konuma iki inceleme "+i)
            read_once[k] = i
        v,note = notes[read_once[k]]
        sets[g].add(k)
        p,a = r["paths"]
        side = {p:"P",a:"A"}.get(r["reference"],"X")
        ref = ref_assessment(side,v)
        if g=="A":
            action = {"A":"P181D seçici hatası, P182 düzeltiyor",
                      "P":"P182 gerçek seçici gerilemesi",
                      "x":"İki seçici de beklenen yolu vermiyor"}.get(v,"Tam yol için çekimser")
            assert not r["P182"]["accepted"]
        else:
            assert side in ("A","P") and not r["P181D_accept"]
            if v==side:
                action = "Gereksiz ret adayı"
            elif v in ("A","P","x"):
                action = "Ret şüpheli tam yolun yayımını engelliyor"
            else:
                action = "Tam yol için çekimser"
            if r["gate_reason"]=="P180_BPE":
                assert r["gate_score"]<base_cut
            counters["B_karar_kapisi"][r["gate_reason"]+" / "+action]+=1
        counters[g+"_ref"][ref]+=1
        counters[g+"_karar"][action]+=1
        counters[g+"_capraz"][side+" / "+v]+=1
        reviewed_key = {"A":a,"P":p}.get(v)
        full.append(dict(r,reading=VERDICTS[v],review_key=reviewed_key,review_note=note,
                         review_source_case=read_once[k],reference_assessment=ref,assessment=action))
        text = r["text"]
        center = (("…" if r["start"]>80 else "")+text[max(0,r["start"]-80):r["start"]]+
                  "**"+r["word"]+"**"+text[r["end"]:r["end"]+80]+("…" if r["end"]+80<len(text) else "")).replace("|","／")
        tables[g].append(f"| {i} | {r['id']} · {r['token']} | {center} | {VERDICTS[v]} | {action} | {note} |")
    assert set(read_once.values())==set(notes) and len(notes)==278
    assert len(sets["A"] & sets["B"])==30 and len(sets["A"] | sets["B"])==278
    assert len(sets["A"])==94 and len(sets["B"])==214
    for g,title in (("A","P182’de iyelikten belirtmeye dönen 94 karar"),("B","P181D’de reddedilen 214 referans eşleşmesi")):
        header = [f"# {title}","","Ajanın bağlamsal inceleme taslağı. Kaynak etiketleri korunmuştur. Kimlikte ikinci sayı sıfır tabanlı kaynak sözcük sırasıdır. Kesilmiş cümlelerin tamamı, iki tam yol, fiziksel ID’ler ve özgün referans inceleme.jsonl dosyasındadır.","",
                  "| Kayıt | Konum | Bağlam | Okuma | Karar | Gerekçe |","|---|---|---|---|---|---|"]
        (BASE/(g+"-inceleme.md")).write_text("\n".join(header+tables[g])+"\n",encoding="utf8")
    (BASE/"inceleme.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in full),encoding="utf8")
    unique = {token(r):r for r in full}
    near = Counter(r["assessment"] for r in full if r["group"]=="B" and r["gate_reason"]=="P180_BPE"
                   and 0<base_cut-r["gate_score"]<=.02)
    stats = dict(summary=counters,unique=len(notes),overlap=len(sets["A"] & sets["B"]),
                 unique_reference=Counter(r["reference_assessment"] for r in unique.values()),
                 near_cut_002=near,
                 docs={g:len({r["document"] for r in source if r["group"]==g}) for g in sets},
                 parent_threshold=base_cut,review_is_agent_draft=True)
    (BASE/"sayim.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    sources = [RUN/"degisimler.json",RUN/"receipt.json",P21/"live-dev-decisions.jsonl.gz",P21/"dev-aligned-source.jsonl.gz",
               P180/"P21-diger-kayitlar.jsonl",P180/"P180-degisen-kararlar.jsonl",P180/"model.json",
               P181/"tum-degisimler.jsonl",P181/"son-makbuz.json",ROOT/"releases/p21-stable/lock.json",
               ROOT/"DEVAM-NOKTASI-P183.md",
               *(BASE/f for f in ("okuma.txt","extract.py","report.py","kayitlar.jsonl","inceleme.jsonl","sayim.json","A-inceleme.md","B-inceleme.md","SONUC.md"))]
    (BASE/"makbuz.json").write_text(json.dumps({str(f.relative_to(ROOT)):digest(f) for f in sources},indent=2)+"\n",encoding="utf8")
    print(json.dumps(stats,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
