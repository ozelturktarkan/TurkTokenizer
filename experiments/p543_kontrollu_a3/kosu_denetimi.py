"""Makbuzdan sonra yayımlanmadan önce yalnız kaydedilmiş kararları denetle."""
from collections import Counter
import csv
import gzip
from .hazirla import HERE,RUN,OUTPUTS,A1,ARMS,ROLES
from .dosya import read,table,digest,require
from .ozellik import identity

def audit(out):
    receipt=read(out/"receipt.json")
    result=read(out/"result.json")
    prep=read(HERE/"preparation.json")
    tag=digest(HERE/"preparation.json")
    checks=read(out/"kontroller.json")["checks"]
    require(receipt["phase"]==result["phase"]=="P543" and receipt["preparation"]==tag and
            receipt["source_run"]==result["source_run"]==RUN.name and
            receipt["a1_contract_id"]==result["a1_contract_id"]==A1 and
            receipt["approval"]==digest(HERE/"onay.json")==read(out/"run.json")["approval"] and
            checks==result["checks"] and len(set(checks))==len(checks)==receipt["checks"]==prep["inventory"]["checks"]
            and receipt["outputs"]=={name:digest(out/name) for name in OUTPUTS},"Koşu makbuzu")
    require(result["selected"] is None and not result["independent_evaluation"] and
            receipt["split_counts"]==result["totals"] and all(r["training_applied"] and
            not any(r[k] for k in ("applied","sealed_test_used","calibration_applied","gate_changed",
                    "labels_changed","production_changed")) for r in (result,receipt)),"Kapsam")
    gates=read(out/"a2_plani.json")
    for arm in ARMS:
        m=read(out/arm/"manifest.json")
        require(m==result["arms"][arm] and m["a1_contract_id"]==A1 and m["preparation"]==tag
                and m["weights"]==digest(out/arm/"weights.npy") and m["vocabulary"]==digest(out/arm/"vocabulary.json")
                and m["model_id"]==identity(m)==gates["arms"][arm]["scorer_id"] and
                m["examples"]==189155 and m["rows"]==853727 and m["auxiliary"]==576 and
                m["auxiliary_rows"]==1494 and m["metrics"]["optimizer_success"] and
                not m["gate_calibrated"] and not gates["arms"][arm]["trained"],arm+" kimlik ve payda")
    A,B=(result["arms"][k] for k in ARMS)
    require(A["settings"]==B["settings"] and A["optimizer"]==B["optimizer"] and
            A["initialization"]==B["initialization"]=="ZERO" and A["extra_columns"]==0<B["extra_columns"]
            and abs(A["metrics"]["initial_loss"]-B["metrics"]["initial_loss"])<1e-9,"İki kolun başlangıcı")
    prior={z["address"]:z for z in table(HERE/"kontrol_100.tsv")}
    current=table(out/"kontrol_100.tsv")
    panel=table(out/"panel_908.tsv")
    require(len(prior)==len(current)==100 and len(panel)==len({z["address"] for z in panel})==908 and
            Counter(z["change"] for z in current)=={"lost":83,"gain":17} and
            sum(z["transition"]=="single_unscored" for z in panel)==209 and
            {z["address"] for z in current}==set(gates["exclude_from_fit_and_threshold"])==prior.keys() and
            current==[z for z in panel if z["address"] in prior],"Kontrol adresleri")
    records={z["address"]:z for z in panel if z["metadata"]=="1"}
    require(len(records)==699,"Çoklu panel")
    totals=Counter()
    seen=set()
    metrics={role:Counter() for role in ROLES}
    with gzip.open(out/"kararlar.tsv.gz","rt",encoding="utf8",newline="") as fp:
        for z in csv.DictReader(fp,delimiter="\t"):
            a=z["address"]
            role=z["role"]
            require(a not in seen and role in ROLES and all(int(z["hit_"+k])==int(z[k]==z["gold"]) for k in ARMS),a)
            seen.add(a)
            totals[role]+=1
            metrics[role].update(a=int(z["hit_A"]),b=int(z["hit_B"]),changed=int(z["A"]!=z["B"]))
            if a in records:
                v=records.pop(a)
                require(all(v[k]==z[k] for k in ("A","B","transition","gold","raw","role")) and
                        (a not in prior or all(prior[a][k]==v[k] for k in prior[a])),a+" eski kontrol")
    require(not records and totals=={"fit":6754,"threshold":7120,"assessment":7053} and
            all(result["groups"][role]["n"]==totals[role] and
                all(result["groups"][role][k]==n for k,n in metrics[role].items()) for role in ROLES)
            and result["groups"]["assessment/iki işaret"]["n"]==105,"Karar paydaları")
