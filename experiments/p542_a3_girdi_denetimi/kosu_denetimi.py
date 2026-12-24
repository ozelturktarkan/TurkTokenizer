"""Yayın öncesi makbuz, kapsam ve aktarım sınırları."""
from collections import Counter
from .hazirla import PREVIOUS,CHECKPOINT,HERE,RUN,OUTPUTS,LEVELS,A1,ROLES,read,require,table,digest

def audit(out):
    rc=read(out/"receipt.json")
    res=read(out/"result.json")
    prep=read(HERE/"preparation.json")
    marker=read(out/"tarama.json")
    ctrl=read(out/"kontroller.json")
    require(rc["phase"]==res["phase"]=="P542" and rc["source_run"]==res["source_run"]==RUN.name and
            rc["preparation"]==marker["preparation"]==digest(HERE/"preparation.json") and
            rc["a1_contract_id"]==A1 and rc["outputs"]=={k:digest(out/k) for k in OUTPUTS}
            and rc["checkpoint"]==digest(out/"tarama.json") and rc["split_counts"]==res["totals"]
            and marker["control_sha256"]==digest(out/"girdiler.json")
            and marker["trace_sha256"]==rc["outputs"]["izler.jsonl.gz"],"Makbuz")
    old=read(PREVIOUS/"tarama.json")
    require(marker["reused_from"]==rc["reused_from"]==PREVIOUS.name and
            marker["source_checkpoint"]==digest(PREVIOUS/"tarama.json")==CHECKPOINT and
            all(old[k]==marker[k] for k in ("trace_sha256","control_sha256")),"Tarama devri")
    require(marker["checks"]==ctrl["checks"]==res["checks"] and len(set(res["checks"]))==rc["checks"] and
            dict(res["totals"],checks=rc["checks"])==prep["inventory"],"Sınama ve sayılar")
    require(not any(res[k] for k in ("applied","model_scored","training_applied","calibration_applied",
            "production_changed","gate_changed","labels_changed","bpe_applied","sealed_test_used",
            "independent_evaluation")),"Kapsam sınırı")
    contract=read(out/"sozlesme.json")
    require(contract==res["contract"] and not contract["training_authorized"] and
            contract["inputs"]==["words","index","keys"] and not contract["applied"] and
            read(out/"matris.json")==res["training_data"],"A3 sözleşmesi")
    rows=table(out/"aktarim_98.tsv")
    details=table(out/"isaret_rol.tsv")
    old={r["feature"]:r for r in table(RUN/"isaret_denetimi_98.tsv")}
    require(len(rows)==len({r["feature"] for r in rows})==len(old)==98 and
            Counter(r["level"] for r in rows)==LEVELS and len(details)==60,"İşaret envanteri")
    for row in rows:
        name=row["feature"]
        require(row["level"]==old[name]["level"] and row["reference"]==old[name]["train"],name)
        parts=[v for v in details if v["feature"]==name]
        if row["level"] in ("B","A","C"):
            require({v["role"] for v in parts}==set(ROLES) and
                    sum(int(v["reference"]) for v in parts)==int(row["reference"]),name+" rol")
        else:
            require(not parts and not row["reference"],name+" ölçüm dışında")
        if row["level"] in ("B","A"):
            require(sum(int(v["observed"]) for v in parts)==int(row["visible"]) and
                    sum(int(v["diff"]) for v in parts)==int(row["difference"]) and
                    int(row["fit_varied"])<=int(row["fit_examples"])<=int(row["visible"]),name+" destek")
        else:
            require(not row["visible"] and not row["fit_examples"],name+" bilinmeyen")
    allowed=[r["feature"] for r in rows if r["level"]=="B" and int(r["fit_varied"]) and not int(r["difference"])]
    require(contract["feature_candidates"]==([] if contract["blocked"] else allowed),"İlk aday listesi")
    roles=table(out/"roller.tsv")
    require(len(roles)==5 and {v["role"] for v in roles}==set(ROLES) and
            all(sum(int(v[k]) for v in roles)==res["totals"][k] for k in
                ("sentences","tokens","examples","rows","eligible","held","projected")),"Rol toplamları")
    require(len(table(out/"ortusme.tsv"))==6 and len(table(out/"kontrol_gruplari.tsv"))==50,"Paneller")
    pairs=table(out/"risk_908.tsv")
    require(len({z["address"] for z in pairs})==908 and Counter(z["change"] for z in pairs)==
            {"gain":17,"lost":83,"both_hit":797,"both_miss":11},"Eski kararlar")
    require(len(table(out/"ayrik_ornekler.tsv"))+sum(int(v["aligned"]) for v in roles
            if v["role"]!="excluded")==210096,"Eğitim örnekleri")
