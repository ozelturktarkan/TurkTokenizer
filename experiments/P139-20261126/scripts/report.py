"""Read the saved baselines by pair ID. Model scores are never used to select inputs."""
from common import BASE,read,rows,save,verify_ready
from schedule import validate_scores

def scored(row):
    validate_scores(row)
    choices=row["choices"]
    scores=dict(zip(choices,row["logits"]))
    ties=[choices[i] for i in row["top_logit_ties"]]
    return dict(question=row["question"],scores=scores,margin=scores["ressam"]-scores["Belirtilmedi"],
                winner=choices[row["prediction"]],letter="ABCD"[row["prediction"]],ties=ties,
                layout=row["token_layout"])

def analyze(predictions,archive):
    assert len(predictions)==len(archive)==12 and {r["id"] for r in predictions}==set(archive)
    pairs={}
    for row in predictions:
        key=row["id"]
        prior=archive[key]
        assert row["phase"]=="new" and prior["phase"]=="archive"
        assert all(row[k]==prior[k] for k in ("id","object","layout","arm","choices"))
        a,b=scored(prior),scored(row)
        change=(a["winner"]=="ressam",b["winner"]=="ressam")
        status={(False,True):"düzeldi",(True,False):"bozuldu",(True,True):"doğru kaldı",(False,False):"yanlış kaldı"}[change]
        t0,t1=len(a["ties"])>1,len(b["ties"])>1
        tie={(True,False):"eşitlikten çıktı",(False,True):"eşitliğe girdi",(False,False):"ikisi de tekil",(True,True):"iki biçimde eşitlik"}[t0,t1]
        pairs[key]=dict(choices=row["choices"],archive=a,new=b,
            delta_scores={c:b["scores"][c]-a["scores"][c] for c in row["choices"]},
            delta_margin=b["margin"]-a["margin"],transition=status,tie_transition=tie)
    swaps={}
    for obj in ("resim","tahta"):
        for arm in ("SF","P0G0"):
            p10,r2=(pairs[f"{obj}:{layout}:{arm}"] for layout in ("P10","R2"))
            old=r2["archive"]["margin"]-p10["archive"]["margin"]
            new=r2["new"]["margin"]-p10["new"]["margin"]
            swaps[f"{obj}:{arm}"]=dict(archive=old,new=new,delta=new-old)
    repairs=["resim:P06:P0G0","resim:R2:P0G0"]
    controls=[k for k in pairs if k.endswith(":P0G0") and k not in repairs]
    assert len(controls)==4
    assert all(pairs[k]["archive"]["winner"]=="Belirtilmedi" for k in repairs)
    assert all(pairs[k]["archive"]["ties"]==["ressam"] for k in controls)
    def passes(keys):
        return {k:pairs[k]["new"]["ties"]==["ressam"] for k in keys}
    repaired,preserved=passes(repairs),passes(controls)
    return dict(pairs=pairs,r2_minus_p10=swaps,
                p0g0_decision=dict(repaired=repaired,preserved=preserved,passed=all(repaired.values()) and all(preserved.values())),
                scope="Arşivdeki doğru olay ve alan sabitken soru biçiminin etkisi. İki doğal bağlam.")

def write_report():
    verify_ready()
    res=BASE/"results"
    assert read(res/"technical.json")["status"]=="PASS"
    summary=analyze(rows(res/"predictions.jsonl"),read(BASE/"data/archive.json"))
    save(res/"summary.json",summary)
    lines=["P139 · Soru biçimi ve cevap seçimi",summary["scope"],
           "Her satırda eski → yeni ham puanlar ve parantez içinde değişim gösterilir.",""]
    for key,p in summary["pairs"].items():
        a,b=p["archive"],p["new"]
        lines.append(f"{key} | {a['question']} → {b['question']}")
        for letter,c in zip("ABCD",p["choices"]):
            lines.append(f"  {letter} {c}   {a['scores'][c]:g} → {b['scores'][c]:g} ({p['delta_scores'][c]:+g})")
        lines.append(f"  Marj {a['margin']:g} → {b['margin']:g} ({p['delta_margin']:+g}) | {a['letter']} {a['winner']} → {b['letter']} {b['winner']} | {p['transition']}")
        lines.append(f"  En yüksek şıklar {', '.join(a['ties'])} → {', '.join(b['ties'])} | {p['tie_transition']}")
    lines.append("\nR2 marjı eksi P10 marjı")
    for key,gap in summary["r2_minus_p10"].items():
        lines.append(f"{key}   {gap['archive']:g} → {gap['new']:g} ({gap['delta']:+g})")
    verdict=summary["p0g0_decision"]
    lines.append("\nP0G0 ölçütü "+("karşılandı" if verdict["passed"] else "karşılanmadı"))
    (res/"SONUC.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
