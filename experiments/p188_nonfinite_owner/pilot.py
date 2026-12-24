from collections import Counter
from functools import lru_cache

from context_p21 import MORPH_KINDS
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, read, records, sig
from experiments.p181_path_support.run import context
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p186_plural_selector.pilot import outcome
from experiments.p187_direct_owner import pilot as old
from experiments.p188_nonfinite_owner import model
from experiments.p188_nonfinite_owner.calibration import calibrate
from stable_p21 import digest


def design():
    reviewed = read(model.AUDIT)["kayitlar"]
    review = read(model.prior.BASE/"YANLIS-BAG-TRAIN-INCELEMESI.json")
    if (digest(model.AUDIT) != review["kaynak_42_sha256"] or
            Counter(r["bag_okumasi"] for r in reviewed) !=
            {"tamlayan_bagi":40,"fiilimsi_ve_nesne":1,"ilgi_cumlesi_ve_karsilastirma":1}):
        raise ValueError("42 konumun incelemesi değişti")
    docs = {r["belge"] for r in reviewed} | {r["belge"] for r in review["trmor_taniklari"]}
    texts = {r["cumle"] for r in reviewed} | {r["text"] for r in read(model.PARENT/"decisions.json")["targets"]}
    texts.update(r["ornek"] for r in review["ud_taniklari"])
    texts.update(r["cumle"] for r in review["trmor_taniklari"])
    return reviewed, dict(documents=docs, texts=texts)


def comparator(parent, child):
    @lru_cache(maxsize=8)
    def compare(text):
        a,b = (engine.analyze_sentence(text) for engine in (parent,child))
        if any(parent.decode(doc["input_ids"]) != text for doc in (a,b)):
            raise ValueError("Geri çözüm uyuşmuyor")
        before, after, changes = [], [], {}
        for j,(left,right) in enumerate(zip(a["spans"],b["spans"],strict=True)):
            if any(left[k] != right[k] for k in ("raw","start","end","boundary")):
                raise ValueError("P21 sınırları değişti")
            was,now = old.state(left,parent.codec),old.state(right,child.codec)
            d = right["proposal"]
            proof = d.get(model.MARK) if d else None
            if proof:
                if (not was["witness"] or now["witness"] or was["key"] != proof["original"]
                        or now["key"] != proof["restored"] or now["selected_id"] != was["witness"]["singular_id"]
                        or (now["route"] == "MORPH" and now["ids"][-1] != now["selected_id"])):
                    raise ValueError("Geri alınan yol veya fiziksel ID uyuşmuyor")
                changes[j] = proof
            elif was != now or left["proposal"] != right["proposal"] or left["admission"] != right["admission"]:
                raise ValueError("P187 yerel puanı dışındaki bir karar değişti")
            before.append(was)
            after.append(now)
        return before,after,changes
    return compare


def evaluate_review(reviewed, compare):
    cases = []
    for r in reviewed:
        j = r["birim"]
        before,after,changes = compare(r["cumle"])
        was,now = before[j],after[j]
        w = was["witness"]
        ctx = context(r["cumle"])
        u = ctx.units[j]
        if (r["cumle"][u.start:u.end] != r["hedef"] or not w or w["owner"] != r["tamlayan_adayi"]
                or w["owner_index"] != u.index-1 or was["key"] != w["rival"]
                or model.prior.p185.parse(w["rival"]) != model.prior.p185.parse(encode_key(r["P187_kanonik_secimi"]))):
            raise ValueError("P187 başlangıç bağı incelemeyle uyuşmuyor "+r["cumle_id"])
        proof = changes.get(j)
        cases.append(dict(id=r["cumle_id"],unit=j,word=r["hedef"],kind=r["bag_okumasi"],P187=was,P188=now,
                          unchanged=was==now, proof=proof, reference=encode_key(r["referans_kanonik_yol"]),
                          object_selected=bool(proof and proof["object_key"]==now["key"]),
                          object_emitted=bool(proof and proof["object_key"]==now["key"] and now["route"]=="MORPH")))
    return cases


def encode_key(path):
    import json
    return json.dumps(path,ensure_ascii=False,separators=(",",":"))


def regression(plan, compare):
    archive = read(model.PARENT/"decisions.json")
    baseline = archive["regression"]["P187"]
    protected = {r["word"]:r for r in archive["regression"]["protected"]}
    cal_rows = read(old.prior.PARENT/"decisions.json")["calib"]
    cal_targets = {(r["id"],r["unit"]):r for r in cal_rows}
    cal, gains, checked = [], [], []
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        j = r["unit"]
        target = cal_targets.get((r["id"],j))
        if target:
            a,b,_ = compare(r["text"])
            if (a[j]["route"],a[j]["key"],a[j]["reason"]) != ("MORPH",r["gold_key"],target["reason"]):
                raise ValueError("CALIB başlangıcı doğrulanamadı")
            cal.append(dict(id=r["id"],unit=j,word=r["raw"],kept=a[j]==b[j]))
    for r in archive["targets"]:
        a,b,_ = compare(r["text"])
        j = r["unit"]
        if a[j] != r["P187"]:
            raise ValueError("P187 TRAIN kararı yeniden üretilemedi")
        checked.append(dict(id=r["id"],unit=j,word=r["word"],kept=a[j]==b[j]))

    affected, switches = {}, []
    for r in records(P21/"dev-aligned-units.jsonl.gz"):
        sid,j = r["id"],r["unit"]
        if r["document"] not in plan["dev_documents"] or sig(r["text"]) != plan["context_by_id"][sid]:
            raise ValueError("DEV rolü veya metni değişti")
        ref = protected.get(r["raw"])
        focus = bool(ref and ref["id"] == sid and r["gold_key"] == ref["P187"]["key"])
        ctx = context(r["text"])
        u = ctx.units[j]
        if not focus and (u.kind not in MORPH_KINDS or not model.candidate_window(ctx.words(u),u.index)):
            continue
        a,b,changes = compare(r["text"])
        if changes:
            affected[sid] = (a,b)
        if j in changes:
            switches.append(dict(id=sid,unit=j,P187=a[j],P188=b[j],reference=r["gold_key"],proof=changes[j]))
        if focus:
            if a[j] != ref["P187"] or a[j]["route"] != "MORPH":
                raise ValueError("P187 korunacak kazanım uyuşmuyor")
            gains.append(dict(id=sid,unit=j,word=r["raw"],before=a[j]["ids"],after=b[j]["ids"],kept=a[j]==b[j]))
    totals, transitions = Counter(baseline), Counter()
    partial_opened = 0
    n = 0
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        n += 1
        if r["id"] in affected:
            (a,pa),(b,pb) = [outcome(r,states) for states in affected[r["id"]]]
            totals["partial_morph"] += pb-pa
            partial_opened += int(pb>pa)
            if a != b:
                totals[a] -= 1
                totals[b] += 1
                transitions[a+"->"+b] += 1
    if n != totals["words"] or (len(gains),len(cal),len(checked)) != (3,4,18):
        raise ValueError("DEV veya koruma paydası değişti")
    risk = Counter()
    for r in read(old.prior.p185.PARENT/"inceleme-214.json"):
        if r["cohort"] in ("suspect","open_reading") and r["id"] in affected:
            a,b = affected[r["id"]]
            risk[r["cohort"]] += int(a[r["unit"]]["route"] != "MORPH" and b[r["unit"]]["route"] == "MORPH")
    bad = sum(n for k,n in transitions.items() if k.startswith("correct->") or k.endswith(("->wrong","->unknown")))
    bad += sum(r["P188"]["route"] == r["P187"]["route"] == "MORPH" and r["P188"]["key"] != r["reference"] for r in switches)
    return dict(P187=baseline,P188=totals,transitions=transitions,switches=switches,regressions=bad,
                partial_opened=partial_opened,risk_opened=risk,gains=gains,calib=cal,train18=checked)


def execute(out, tick):
    reviewed, exclusions = design()
    parent = model.parent_tokenizer()
    scorer = model.Scorer(parent)
    plan = plan_and_verify()
    tick("Tasarım belgeleri hariç TRAIN ve CALIB üzerinde modele özel A2")
    cfg,rows = calibrate(parent,scorer,plan,exclusions)
    atomic_json(out/"calib-evidence.json",rows)
    cfg.update(identity=model.identity(parent,scorer),evidence=digest(out/"calib-evidence.json"))
    path = out/"gate.json"
    atomic_json(path,cfg)
    frozen = digest(path)
    child = model.bind(parent,scorer,path)
    compare = comparator(parent,child)
    tick("42 bağın P187 ve P188 ile canlı karşılaştırması")
    cases = evaluate_review(reviewed,compare)
    tick("Eski kazanımlar, 18 TRAIN, CALIB ve tüm DEV kapsamı")
    reg = regression(plan,compare)
    if digest(path) != frozen:
        raise ValueError("A2 ölçüm sırasında değişti")
    cert, = [r for r in cases if r["kind"] == "fiilimsi_ve_nesne"]
    film, = [r for r in cases if r["kind"] == "ilgi_cumlesi_ve_karsilastirma"]
    kept = sum(r["unchanged"] for r in cases if r["kind"] == "tamlayan_bagi")
    atomic_json(out/"decisions.json",dict(review=cases,regression=reg))
    proof = cert["proof"]
    hit = bool(proof and proof["predicate"]=="depola" and proof["governor"]=="sağla"
               and proof["owner"]=="kuruluşların" and proof["coordinated"]==["anahtarları"])
    disputed_open = (cert["P187"]["route"] == "BPE" and cert["P188"]["route"] == "MORPH"
                     and not cert["object_emitted"])
    passed = (hit and not disputed_open and kept == 40 and film["unchanged"] and not reg["regressions"] and not reg["partial_opened"]
              and not any(reg["risk_opened"].values()) and all(r["kept"] for r in reg["gains"]+reg["calib"]+reg["train18"]))
    return dict(certificate=cert,bonus_withheld=hit,disputed_target_admitted=disputed_open,
                hollywood_unchanged=film["unchanged"],local_kept=kept,
                regression=reg,calibration=cfg,gate_id=child.gate.model_id,structural_criterion_met=passed)


def report(result):
    c, reg, gate = result["certificate"],result["regression"],result["calibration"]
    word = c["P188"]
    lines = ["# P188 · Fiilimsinin nesnesinde yerel iyelik puanı", "",
             f"Kuruluşların → sertifikaları bağı için P187 puanı geri alındı mı? **{yes(result['bonus_withheld'])}**.",
             f"A3 fiziksel ek ID’si {c['P187']['selected_id']} → {word['selected_id']}. "
             f"A2 yayımı **{word['ids'][-1] if word['route']=='MORPH' else 'BPE'}** ({word['reason']}). "
             f"Belirtme yolu seçildi mi? **{yes(c['object_selected'])}**. Yayımlandı mı? **{yes(c['object_emitted'])}**. "
             f"Şüpheli iyelik için yeni kabul açıldı mı? **{yes(result['disputed_target_admitted'])}**.",
             "", f"Doğru yerel bağlar **{result['local_kept']}/40**. Hollywood çıktısı P187 ile aynı mı? "
             f"**{yes(result['hollywood_unchanged'])}**. Eski kazanımlar **{sum(r['kept'] for r in reg['gains'])}/3**, "
             f"CALIB kontrolleri **{sum(r['kept'] for r in reg['calib'])}/4**, TRAIN kontrolleri "
             f"**{sum(r['kept'] for r in reg['train18'])}/18**.", "", f"A2 kararı **{gate['reason']}**.",
             "", "| A2 tanıkları | Doğru | Uyuşmaz | Çözümsüz |","|---|---:|---:|---:|"]
    for role,counts in gate["counts"].items():
        lines.append("| "+" | ".join([role,*[str(counts.get(k,0)) for k in ("correct","wrong","unknown")]])+" |")
    lines += ["","| DEV | Doğru kabul | Uyuşmaz kabul | Belirsiz | BPE | Bölünmüş |","|---|---:|---:|---:|---:|---:|"]
    for arm in ("P187","P188"):
        lines.append("| "+" | ".join([arm,*[str(reg[arm][k]) for k in ("correct","wrong","unknown","bpe","split")]])+" |")
    lines += ["",f"Yapısal pilot ölçütü karşılandı mı? **{yes(result['structural_criterion_met'])}**. "
              "Kaynak sertifikaları için tekil iyelik verir. Bağ okuması önceki incelemeye dayanır. "
              "Bu sayılar geliştirme ölçümüdür."]
    return "\n".join(lines)+"\n"


def yes(value):
    return "Evet" if value else "Hayır"
