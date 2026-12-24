"""Calibrate A2 only after the epoch selector has locked the A3 checkpoint."""
from collections import Counter

from a23.runtime import Tokenizer
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p166_pair_local.run import groups
from experiments.p176_poss_acc_refit import data,model,pilot
from experiments.p177_document_train import run as parent
from training_controls.architecture_p21.data import Provider
from stable_p21 import digest


def measure(rows,old,gate):
    metrics,details = pilot.measure(rows,old,gate)
    metrics["P178"] = metrics.pop("P176")
    for r in details:
        r["P178"] = r.pop("P176")
    return metrics,details


def evaluate(out,roles,tick,previous_run):
    lock = data.read(out/"A3-receipt.json")
    if lock["scorer"]!=digest(out/"scorer.json") or lock["epochs"]!=digest(out/"epochs.json"):
        raise ValueError("Seçilen A3 makbuzu farklı")
    old = Tokenizer()
    provider = Provider({})
    provider.live = old.analyzer
    scorer = model.Scorer(old.scorer,provider,out/"scorer.json")
    splits,blocked = data.partitions()
    tick("Seçilen A3 ile CALIB önerileri")
    raw,cal_sigs = data.evaluation("calib",splits,blocked,set())
    fit_sigs = {data.context(r["text"])[1] for r in raw if r["document"] in splits["fit"]}
    if any(data.context(r["text"])[1] in fit_sigs for r in raw if r["document"] in splits["threshold"]):
        raise ValueError("A2 fit/eşik içerik örtüşmesi")
    cal = pilot.predict(raw,old,scorer)
    admission,support = pilot.calibrate(cal,splits,old,scorer)
    admission.update(version="P178-epoch-A2",selected_epoch=lock["selection"]["epoch"])
    atomic_json(out/"admission-model.json",admission)
    gate = model.load_gate(scorer,out/"admission-model.json")
    threshold,_ = measure([r for r in cal if r[0]["document"] in splits["threshold"]],old,gate)
    if (threshold["P178"].get("scoped_accepted_wrong",0)>support["wrong_budget"] or
        threshold["P178"]["unknown"]>threshold["P21"]["unknown"]):
        raise ValueError("CALIB yanlış/belirsiz kabul sınırı aşıldı")
    del cal,raw
    tick("Sabit A2 ile DEV karşılaştırması")
    raw,dev_sigs = data.evaluation("dev",splits,blocked,set())
    if dev_sigs & cal_sigs:
        raise ValueError("DEV ile CALIB örtüşmesi")
    dev,details = measure(pilot.predict(raw,old,scorer),old,gate)
    prior = data.read(previous_run/"result.json")
    if prior["dev"]["P21"]!=dev["P21"]:
        raise ValueError("P21 değerlendirme popülasyonu değişmiş")
    dev["P177"] = prior["dev"]["P177"]
    by_side = prior["dev_top1_by_side"]
    for row in details:
        if row["reference_suffix_id"] is not None:
            c = by_side[model.parse(row["gold_key"])[2][-1][0]]
            c["P178"] = c.get("P178",0)+int(row["gold_key"]==row["P178"]["key"])
    atomic_json(out/"dev-id-decisions.json",details)
    tick("Epoch seçiminden ayrılan belge tanısı")
    hold = {}
    for r in parent.generate(parent.HOLD,data.read(parent.CATALOG)):
        if roles[r["document"]]!="assessment":
            continue
        side = model.parse(r["gold_key"])[2][-1][0]
        c = hold.setdefault(side,Counter())
        scores = scorer.score(r["words"],r["index"],r["keys"]).total
        best = max(range(len(scores)),key=scores.__getitem__)
        c["total"] += 1
        c["correct"] += int(r["keys"][best]==r["gold_key"])
    live = Tokenizer(scorer,gate)
    controls = groups()
    fixed = controls["adj59"]+controls["noun45"]
    if len(fixed)!=104 or any(scorer.active(r["raw"]) for r in fixed):
        raise ValueError("104 kontrolün kapsamı değişmiş")
    diag = pilot.diagnostic(old,live)
    for r in diag:
        r["P178"] = r.pop("P176")
    spoons = []
    for row in data.read(previous_run/"controls.json")["spoon"]:
        result = live.analyze_sentence(row["text"])
        if live.decode(result["input_ids"])!=row["text"]:
            raise ValueError("Canlı geri çözme değişmiş")
        span, = [s for s in result["spans"] if s["raw"]=="kaşığı"]
        spoons.append(dict(row,P178=dict(selected=model.parse(span["proposal"]["path"]["key"])[2][-1][0],
                          route=span["route"],emitted=span["input_ids"][-1] if span["route"]=="MORPH" else None)))
    atomic_json(out/"controls.json",dict(historical=diag,spoon=spoons,outside_scope=len(fixed)))
    before,after = dev["P21"],dev["P178"]
    success = (after["accepted_ID_and_path_correct"]>before["accepted_ID_and_path_correct"] and
               all(after.get(k,0)<=before.get(k,0) for k in ("wrong","unknown","accepted_ID_mismatch")))
    return dict(selection=lock["selection"],a1=scorer.a1_contract_id,a3=scorer.model_id,a2=gate.model_id,
                dev=dev,by_side=by_side,assessment=hold,threshold=admission["threshold"],calibration=support,
                threshold_results=threshold,production_changed=False,
                verdict="ÖLÇÜT KARŞILANDI" if success else "ÖLÇÜT KARŞILANMADI")


def render(result):
    s = result["selection"]
    lines = ["# P178 · Epoch ve A2 sonucu","",result["verdict"],"",
             f"{s['epochs']} epoch tamamlandı. {s['reason']} ile {s['epoch']}. epoch seçildi.","",
             "| Aynı DEV hedefleri | P21 | P177 | P178 |","|---|---:|---:|---:|"]
    for k,label in (("scoped_selected_correct","Kapsamda doğru A3 tam yolu"),
                    ("accepted_ID_and_path_correct","Kabul edilen doğru yol ve ek ID"),
                    ("wrong","Tüm yanlış kabuller"),("unknown","Referansı belirsiz kabuller")):
        lines.append("| "+label+" | "+" | ".join(str(result["dev"][name].get(k,0)) for name in ("P21","P177","P178"))+" |")
    for side,c in result["by_side"].items():
        lines.append(f"| {side} · {c['denominator']} hedefte doğru A3 yolu | {c['P21']} | {c['P177']} | {c.get('P178',0)} |")
    lines.extend(["","Ayrılan dış belgelerde tam yol uyumu",""])
    for side,c in sorted(result["assessment"].items()):
        lines.append(f"- {side} için {c['correct']} / {c['total']}")
    return "\n".join(lines)+"\n"
