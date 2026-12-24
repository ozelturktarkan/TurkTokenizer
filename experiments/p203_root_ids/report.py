from experiments.p201_ufak_hybrid.inputs import SEEDS


def number(x):
    return f"{x:+.5f}".replace(".", ",")


def focus_line(meta, values, tolerance):
    seed = meta["focus_seed"]
    closed = values[str(seed)]
    joint = closed["joint_bits"]
    same_direction = [(root, closed["single"][str(root["id"])]["delta_bits"]) for root in meta["roots"]]
    same_direction = [(r,x) for r,x in same_direction if x*joint > 0 and abs(x) > tolerance]
    if abs(joint) <= tolerance or not same_direction:
        return f"{seed} için toplu kapatma yönünde ayırt edilebilir bir tekil etki saptanmadı."
    largest = max(abs(x) for _,x in same_direction)
    leaders = [f"{r['surface']} (`{r['id']}`, {number(x)} bit)" for r,x in same_direction
               if largest-abs(x) <= tolerance]
    return f"{seed} için toplu kapatmayla aynı yöndeki en büyük tekil etki " + ", ".join(leaders) + "."


def render(result):
    lines = ["# P203 · İki haberde tek kök ID’sini kapatmanın etkisi", "",
             "Tablodaki fark, yalnız belirtilen kök kapalıyken hedef devamın toplam kaybından "
             "her şey açıkken ölçülen kaybın çıkarılmasıyla bulunur. Birim bittir. "
             "Pozitif değer, o kök ID’sini kapatmanın tahmini kötüleştirdiğini gösterir."]
    cases = sorted(result["cases"].values(), key=lambda c:c["meta"]["focus_seed"])
    for case in cases:
        meta,values = case["meta"],case["seeds"]
        lines += ["", "## " + meta["prefix"].strip().split()[-1] + " → " + meta["target"].strip(),
                  "", f"Görünen metin `{meta['prefix']}` → hedef `{meta['target']}` ({meta['nbytes']} UTF-8 baytı).",
                  "", focus_line(meta,values,result["replay_atol_bpb"]*meta["nbytes"]), "",
                  "| Kapatılan fiziksel kök | ID | 201 | 202 | 203 |", "|---|---:|---:|---:|---:|"]
        for root in meta["roots"]:
            k = str(root["id"])
            cells = [number(values[str(s)]["single"][k]["delta_bits"]) for s in SEEDS]
            lines.append(f"| {root['surface']} | {k} | " + " | ".join(cells) + " |")
        for label,field in (("Bütün kökler","joint_bits"), ("Toplu fark eksi tekil farkların toplamı","residual_bits")):
            lines.append(f"| {label} | | " + " | ".join(number(values[str(s)][field]) for s in SEEDS) + " |")
    worst = max(e for case in cases for s in case["seeds"].values() for e in s["replay_error_bpb"].values())
    lines += ["", f"P202 kontrol kayıplarından en büyük mutlak sapma {worst:.8f} bit/bayt. "
              "Bir kökün etkisi, diğer bütün kök ve ekler açıkken ölçüldü. "
              "Toplu etkiyle tekil etkilerin toplamı arasındaki fark, bu müdahalelerin ne ölçüde "
              "birbirine eklendiğini gösterir. Sonuçlar P202’den seçilmiş bu iki devam için geçerlidir."]
    return "\n".join(lines)+"\n"
