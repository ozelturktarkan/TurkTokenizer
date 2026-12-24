"""Yalnız P416–P443 kayıtlarının sayımı. Hiçbir karar fonksiyonu çağrılmaz."""
import csv
import io
import json
from collections import Counter

# P438'deki doğrudan dal ölçütü sabit. Bileşen gözlemlerini ayrı tut.
NOTES={
"K03.1":"P439–443 · Açık ilgi tamlayanı ve rakip ad yolları sınandı. Tamlayanın yerini verme koşulu sürüyor.",
"K03.2":"P441–443 · İki uzak baş önerildi. Tek baş birden çok çözümleme taşıyabiliyor.",
"K03.3":"P443 · İç ad olasılığına izin verildi. Tür bildirme işlevi kendiliğinden çıkarılmadı.",
"K04.1":"P442–443 · Nesne olasılığı gözlendi. Fiil ile nesnenin bağı ayrıca doğrulanmalı.",
"K04.2":"P439–440 · Önceden uyumlu 161 çiftte koruma 150 → 160 → 161. Çoğul ve yanlış bağlantı riski açık.",
"K04.3":"P442 · Elle verilen hâl beklentisi denendi. Otomatik nesne görevi kanıtı eksik.",
"K05.4":"P438 · Tasarım denetimi var. Doğal çoğul ilgi bağlantısı açık.",
"K05.5":"P441–443 · Açık sen zamiriyle ikinci kişi alt durumu sınandı. Örtük sahip ve gönderge açık.",
"K18.1":"P443 · Tek baş konumu sayıldı. İki rakip konumu olan yalnız K2. Tümce sınırı genel olarak doğrulanmadı."
}


def inventory(h):
    read,require=h.read,h.require
    a=read(h.P416/"summary.json")
    b=read(h.CONTROLS)
    branches=read(h.P438/"dallar.json")["branches"]
    prior=read(h.P438/"summary.json")
    groups={s:sorted(r["id"] for r in branches if r["status"]==s) for s in prior["labels"]}
    require(groups=={k:sorted(v) for k,v in prior["groups"].items()} and
            len(branches)==len({x["id"] for x in branches})==a["branches"]==b["total"]["branches"]==62,
            "Dal sayıları")
    require(a["card_count"]==b["prior_card_count"]==1315 and a["remaining_total"]==b["remaining_total"]==0
            and a["open_work"]=={"positions":0,"forms":0},"Kart kuyruğu")
    require(not set(b["controls"]["spelling"]) & set(b["controls"]["no_native_path"])
            and a["spelling"]==len(b["controls"]["spelling"])==3
            and a["gaps"]==len(b["controls"]["no_native_path"])==52,"Ayrı kontroller")
    require(all((r["direct"] is not None)==(r["status"]=="partial") for r in branches),"P438 kanıtları")
    require({k:len(v) for k,v in groups.items()}==prior["counts"],"Kanıt sınıfları")
    signals={k:sorted({s for r in branches for s in r["groups"][k]}) for k in "BACYS"}
    require({k:len(v) for k,v in signals.items()}==b["total"]["signal_counts"]
            and len(set().union(*[set(v) for v in signals.values()]))==98
            and sum(len(r["requires"]) for r in branches)==131,"Bağlam işaretleri")
    pending=[r for r in branches if r["status"] in ("open","semantic")]
    structural=Counter((len(r["groups"]["Y"]),bool(r["groups"]["S"])) for r in pending)
    split=dict(syntax_one=structural[1,False],syntax_two=structural[2,False],
               semantics_only=structural[0,True],both=structural[1,True])
    require(sum(split.values())==len(pending)==58,"Bekleyen koşullar")
    single={}
    for r in pending:
        if r["status"]=="open" and len(r["groups"]["Y"])==1:
            single.setdefault(r["groups"]["Y"][0],[]).append(r["id"])
    families={}
    for r in branches:
        x=families.setdefault(r["family"],dict(title=r["title"],partial=[],open=[],semantic=[]))
        x[r["status"]].append(r["id"])
    require(len(families)==a["language_families"]==19 and len(single)==5 and
            sum(map(len,single.values()))==7,"Aileler ve ortak bağlar")
    p439,p440,p441,p442,p443=[read(folder/"result.json") for folder in (h.P439,h.P440,h.P441,h.P442,h.RUN)]
    for item in (p439,p440,p441,p442,p443):
        require(not item["applied"],item["phase"])
    require(p439["totals"]["recovered"]==10 and p440["totals"]["recovered"]==1
            and p441["train"]["form"]["eleven"]==11 and p442["totals"]["control"]["n"]==5
            and p443["totals"]["modes"]["full"]["control"]["source"]==5,"Son gelişmeler")
    review=read(h.PREV/"kosu_incelemesi.json")
    require(review["counts"]["active"]==8 and review["competing_positions"]==["K2"],"Eski çiftler")
    summary=dict(through="P443",basis="P438",agent_draft=True,experiment_started=False,
        prior_cards=a["card_count"],old_word_queue=a["open_work"],branches=len(branches),
        counts=prior["counts"],groups=groups,awaiting_direct_test=len(pending),breakdown=split,
        families=families,signals=signals,shared_next=single,updates=NOTES,
        separate_controls=dict(spelling=a["spelling"],candidate_gap=a["gaps"]),
        open_rivals=review["counts"]["active"],rival_cases=review["next_proposed"]["open_cases"])
    buf=io.StringIO(newline="")
    t=csv.writer(buf,delimiter="\t",lineterminator="\n")
    t.writerow(["Dal","Aile","Okuma","P438 ölçütü","Doğrudan kanıt","Sözdizimi","Anlam ve gönderge",
                "Güncel not","Kalan inceleme"])
    for r in branches:
        t.writerow([r["id"],r["title"],r["interpretation"],r["decision"],r["evidence_level"],
            " · ".join(r["groups"]["Y"])," · ".join(r["groups"]["S"]),NOTES.get(r["id"],""),
            r["next_check"] if r["id"]!="K04.2" else "Çoğul iyeliği ve yanlış rakip baş riskini birlikte ölç."])
    return {"sayim.json":(json.dumps(summary,ensure_ascii=False,indent=2)+"\n").encode(),
            "dallar.tsv":buf.getvalue().encode("utf-8-sig")}
