from experiments.p198_input_lm.report import compare
from experiments.p201_ufak_hybrid.inputs import SEEDS

# All signs express an increase in loss for the first condition.
CONTRASTS = {
    "root": ("no_root", "both"),
    "affix": ("no_affix", "both"),
    "root_minus_affix": ("no_root", "no_affix"),
    "joint": ("neither", "both"),
}
LABELS = {"root":"Kökü kapatınca", "affix":"Eki kapatınca",
          "root_minus_affix":"Kökü kapatma eksi eki kapatma", "joint":"İkisini kapatınca"}


def summarize(scores, training, role, target_bytes):
    rows = []
    for seed in SEEDS:
        measurement = scores[seed]["measurements"][role]
        values = {mode:score["bpb"] for mode,score in measurement.items()}
        rows.append(dict(seed=seed, **values, **{
            name:values[left]-values[right] for name,(left,right) in CONTRASTS.items()}))
    effects = {}
    for name,(left,right) in CONTRASTS.items():
        operands = {}
        for seed in SEEDS:
            # P198's paired document comparison names its two operands P185 and BPE.
            record = training[f"{seed}-hybrid"]
            for key,mode in (("P185",left),("BPE",right)):
                operands[seed,key] = dict(record, final=scores[seed]["measurements"][role][mode])
        c = compare(operands, SEEDS, {"dev_bytes":target_bytes})
        lo,hi = c["document_ci95"]
        consistent = ((lo > 0 and all(row[name] > 0 for row in rows)) or
                      (hi < 0 and all(row[name] < 0 for row in rows)))
        effects[name] = dict(delta=c["delta"], ci95=[lo,hi], consistent=consistent)
    return dict(rows=rows, effects=effects)


def verdict(effects):
    gap = effects["root_minus_affix"]
    if not gap["consistent"]:
        return "Üç tohum ve eşlenmiş belge aralığı, kök ile ek katkısı arasında güvenilir bir sıralama vermedi."
    winner = "root" if gap["delta"] > 0 else "affix"
    label = "Kök" if winner == "root" else "Ek"
    own = effects[winner]
    if own["consistent"] and own["delta"] > 0:
        return f"{label} ID’leri, diğer kanal açıkken hibrit kaybını daha fazla azalttı."
    return (f"{label} kanalını kapatınca göreli kayıp farkı daha büyüktü. "
            "Bu kanalın tek başına kapatılmasıyla kaybın arttığına ilişkin ölçüt sağlanmadı.")


def render(r):
    lines = ["# P202 · P201 hibritinde kök ve ek katkısı", "",
             "**512 haberdeki sonuç**", "", verdict(r["summary"]["news"]["effects"]), "",
             "Birim hedef UTF-8 baytı başına bittir. Kapatınca farkın pozitif olması, "
             "o bilgiyi çıkarınca tahminin kötüleştiğini gösterir."]
    for role,title in (("news","P200 haberleri"), ("dev","Eski DEV")):
        s = r["summary"][role]
        c = r["coverage"][role]
        lines += ["", "## " + title, "",
                  f"{c['samples']} örnek, {c['docs']} belge, {c['bytes']} hedef baytı. "
                  f"{c['root']} örnekte kök, {c['affix']} örnekte ek, {c['both']} örnekte her ikisi var.",
                  "", "| Tohum | İkisi açık | Kök kapalı | Ek kapalı | İkisi kapalı | Kökü kapatınca fark | Eki kapatınca fark |",
                  "|---:|---:|---:|---:|---:|---:|---:|"]
        for p in s["rows"]:
            lines.append(f"| {p['seed']} | {p['both']:.5f} | {p['no_root']:.5f} | {p['no_affix']:.5f} | "
                         f"{p['neither']:.5f} | {p['root']:+.5f} | {p['affix']:+.5f} |")
        lines += ["", "| Karşılaştırma | Üç tohum ortalaması | Eşlenmiş %95 belge aralığı |",
                  "|---|---:|---:|"]
        for k,v in s["effects"].items():
            lo,hi = v["ci95"]
            lines.append(f"| {LABELS[k]} | {v['delta']:+.5f} | [{lo:+.5f}, {hi:+.5f}] |")
    worst = max(err for seed in r["replay"].values() for panel in seed.values() for err in panel.values())
    lines += ["", f"P201’in iki kontrolüne göre en büyük mutlak tekrar farkı {worst:.8f} bit/bayt. "
              "Haberlerdeki kök–ek karşılaştırması birincildir. Karar üç tohumda aynı yönü ve 4.000 "
              "eşlenmiş belge örneklemesinden gelen %95 aralığın sıfırı dışlamasını gerektirir. "
              "Aralık bu üç sabit tohum için belge değişkenliğini gösterir. "
              "Tek kanalı kapatma etkisi, diğer kanal açıkken ölçülür. İki etki etkileşim nedeniyle toplanamayabilir."]
    return "\n".join(lines) + "\n"
