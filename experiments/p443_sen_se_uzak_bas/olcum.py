"""Karşılaştırma. Baş konumu, yol, kaynak ve önceki ad rakipleri ayrı ölçülür."""
import csv
import json
from .bas import MODES
from .hazirla import HERE, RUN, lines, read, require, write


def wanted(spec,pair):
    """Tam kanonik kaynak anahtarı yalnız beş P442 kontrolü için zorunlu."""
    if spec["kind"]=="source":
        return pair==spec["target_source"]
    if not spec["kind"]:
        return False
    left,right=map(json.loads,pair)
    root,pos,steps,end=right
    seq=[a for a,b in steps]
    if left!=["sen","PRON",[["CASE_GEN","-"]],"PRON"] or root!=spec["lemma"]:
        return False
    if spec["kind"]=="part":
        return pos=="VERB" and end in ("NOUN","ADJ") and seq in (
            ["PART_DIK","POSS_2_SING"],["PART_DIK","ZERO_NOUN","POSS_2_SING"])
    expected=["POSS_2_SING"]+(["CASE_ACC"] if spec["kind"]=="acc" else [])
    return pos==end=="NOUN" and seq==expected


def score(x,spec):
    obs=x["trace"]
    target=spec["target"]
    original=spec["original"]
    risk=spec["group"] in ("natural","risk")
    ready=obs["status"]=="observed"
    if original is not None:
        require(all(l in x["units"][0]["keys"] and h in x["units"][original]["keys"]
                    for l,h in spec["old"]),x["id"])
        if risk:
            require(all([original,l,h] in obs["rivals"] for l,h in spec["old"]),x["id"])
    # Önce gerekli yolun P21'de bulunup bulunmadığına bak. Eksik yolu seçiciye yükleme.
    available=None
    if target is not None:
        available=ready and any(wanted(spec,[l,h]) for l in x["units"][0]["keys"]
                                for h in x["units"][target]["keys"])
    modes={}
    for name,triples in obs["modes"].items():
        positions=sorted({j for j,l,h in triples})
        unique=len(positions)==1
        at_target=[[l,h] for j,l,h in triples if j==target]
        exact=spec["target_source"]
        # Eski ad çifti yalnız tek bir uyumlu baş bulunduğunda bekletilebilir.
        # Uyumlu baş yoksa salt erteleme maliyetini ayrıca göster.
        held=spec["old"] if risk and unique else []
        modes[name]=dict(positions=positions,pairs=len(triples),target_found=bool(at_target),
            only_target=unique and bool(at_target),target_path=any(wanted(spec,p) for p in at_target),
            target_source_kept=exact in at_target if exact else None,
            exact_prior=original is not None and sorted(triples)==sorted([original,*p] for p in spec["old"]),
            held_rivals=len(held),active_rivals=len(spec["old"])-len(held) if risk else 0,
            no_match=ready and not triples,unexpected=[j for j in positions if j!=target],
            state="unavailable" if not ready else "multiple" if len(positions)>1 else
                  "unique" if unique else "none")
    return dict(id=x["id"],words=x["words"],spec=spec,ready=ready,available=available,
                modes=modes,applied=False)


def metrics(rows,name):
    groups={}
    for g in ("natural","risk","control","adjacent","gap"):
        sub=[r for r in rows if r["spec"]["group"]==g]
        scores=[r["modes"][name] for r in sub]
        groups[g]=dict(n=len(sub),no_match=sum(s["no_match"] for s in scores),
            unavailable=sum(not r["ready"] for r in sub),
            targets=sum(r["spec"]["target"] is not None for r in sub),
            missing=sum(r["ready"] and r["available"] is False for r in sub),
            found=sum(s["target_found"] for s in scores),only=sum(s["only_target"] for s in scores),
            paths=sum(s["target_path"] for s in scores),
            unique_paths=sum(s["target_path"] and s["pairs"]==1 for s in scores),
            source=sum(s["target_source_kept"] is True for s in scores),
            same=sum(s["exact_prior"] for s in scores),extra=sum(bool(s["unexpected"]) for s in scores),
            held=sum(s["held_rivals"] for s in scores),active=sum(s["active_rivals"] for s in scores))
    return groups


def summarize(out,checks):
    notes=read(HERE/"beklentiler.json")["items"]
    rows=[score(x,notes[x["id"]]) for x in lines(out/"izler.jsonl")]
    require(len(rows)==len(notes)==17 and {r["id"] for r in rows}==set(notes),"17 örnek")
    totals=dict(all=len(rows),modes={m:metrics(rows,m) for m in MODES})
    write(out/"karsilastirma.json",dict(phase="P443",rows=rows,applied=False,agent_draft=True))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Kod","Grup","Metin","Koşul","Beklenen uzaklık","Baş uzaklıkları","Başlar",
                    "Çift","Beklenen yol var","Hedefte kaynak çifti","Bekletilen ad çifti",
                    "Etkin ad çifti","Durum","P21 hedef desteği"])
        for r in rows:
            spec=r["spec"]
            for mode,s in r["modes"].items():
                t.writerow([r["id"],spec["group"],spec["text"],mode,spec["target"],
                            ",".join(map(str,s["positions"])),", ".join(r["words"][j] for j in s["positions"]),
                            s["pairs"],int(s["target_path"]),s["target_source_kept"],
                            s["held_rivals"],s["active_rivals"],s["state"],r["available"]])
    return dict(phase="P443",source_run=RUN.name,checks=checks,totals=totals,
                rows=rows,agent_draft=True,independent_evaluation=False,applied=False)
