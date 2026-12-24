from .measurement import ARMS

GROUPS = {"all":"Bütün BPE dönüşleri", "morph":"Morfolojik birimdeki retler",
          "eligible":"İç kök sınırı belirli", "multi":"Birden çok aday sınırda uzlaşıyor",
          "unique":"Tek aday iç sınır veriyor", "apostrophe":"İç sınırı belirli kesmeli yazımlar"}
STATUS = {"internal":"Sözcük içinde ortak sınır", "word_edge":"Kök sözcüğün tamamı veya uç sınır",
          "disagree":"Adaylar farklı kök sonları veriyor", "incomplete":"Aday araması eksik",
          "no_candidate":"Aday yok", "non_morph":"Morfoloji dışı", "protected":"Korunan birim",
          "unsupported_layout":"Tek başlangıç köküyle hizalanamayan yol"}


def display(enc):
    return " · ".join((bytes.fromhex(h).decode("utf8",errors="backslashreplace").replace(" ","␠")
                        .replace("|","\\|")) for h in enc["pieces"])


def render(result):
    counts, totals = result["source"], result["totals"]
    lines = ["# P205 · BPE retlerinde kök sınırı ve token maliyeti", "",
             f"P185’in {counts['words']} DEV sözcüğü içinde BPE’ye dönen {counts['bpe']} kaynak konumu ölçüldü. "
             "Ana karşılaştırma P185’in gerçekten kodladığı yalın yüzeyi kullanır."]
    if "eligible" in totals:
        scores = totals["eligible"]["word"]
        best = max(s["hits"] for s in scores.values())
        fewest = min(s["tokens"] for s in scores.values())
        leaders = ", ".join(k for k in ARMS if scores[k]["hits"] == best)
        shortest = ", ".join(k for k in ARMS if scores[k]["tokens"] == fewest)
        n = scores[ARMS[0]]["assessed"]
        lines += ["", f"**{leaders}** ortak iç sınırı {best}/{n} konumda koruyarak ilk sırayı aldı. "
                  f"Aynı {n} konumda en düşük token toplamına {shortest} ulaştı ({fewest} token)."]
    for mode,title in (("word","P185’in özgün BPE girdisi"), ("space","Aynı sözcüklere bir ASCII boşluk eklenince")):
        lines += ["", "## " + title, "", "| Grup | Tokenizer | Konum | Korunan sınır | Kökü bütün koruyan | Toplam token | Token/konum | Geri çözüm hatası | Hizalama hatası* |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for group,label in GROUPS.items():
            if group not in totals:
                continue
            for arm in ARMS:
                c = totals[group][mode][arm]
                valid = c["assessed"]
                hits = f"{c['hits']}/{valid} (%{100*c['hits']/valid:.1f})" if valid else "—"
                intact = f"{c['intact']}/{valid}" if valid else "—"
                lines.append(f"| {label} | {arm} | {c['rows']} | {hits} | {intact} | {c['tokens']} | "
                             f"{c['tokens']/c['rows']:.3f} | {c['roundtrip_fail']} | {c['alignment_fail']} |")
    lines += ["", "\\* Hizalama hatası geri çözüm hatalarını da kapsar. Ortak sınırı olan konumda "
              "hizalama başarısızsa o tokenizer için sınır korunmamış sayılır. "
              "Kökü bütün korumak, kök sonunda bir kesme olması ve kökün içinde başka kesme bulunmamasıdır. "
              "Alt gruplar iç içedir. Token sayısı her kaynak konumunun tekrarlarını içerir.",
              "", "## Kök sınırı için payda", "",
              "| Adayların durumu | Konum |", "|---|---:|"]
    for k,n in result["boundary_status"].items():
        lines.append(f"| {STATUS[k]} | {n} |")
    lines += ["", "## Deniz, Kaya ve İlham", "",
              "P191 TRAIN kayıtlarındaki kişi ve cins isim kullanımları aşağıdadır. P185 bu altı konumda "
              "morfolojik yol yayımladı. Bunlar ana ret sayımlarının dışında kalan yalın ad kontrolleridir.",
              "", "| Yazım | Referans | Kaynak | P185’in yayımladığı ID | Cümle |",
              "|---|---|---|---|---|"]
    for r in result["controls"]:
        text = r["text"].replace("|","\\|").replace("\n"," ")
        lines.append(f"| {r['word']} | {r['pos']} | {r['id']} | {r['P185']['ids']} | {text} |")
    lines += ["", "| Yazım | Boşluk | P185 BPE | NC-32k | Gemma + NC |", "|---|---|---|---|---|"]
    for word in ("Deniz","Kaya","İlham"):
        r = next(r for r in result["controls"] if r["word"] == word)
        for mode, enc in r["encodings"].items():
            cells = [f"{display(enc[k])} ({len(enc[k]['ids'])})" for k in ARMS]
            lines.append(f"| {word} | {'yok' if mode=='word' else 'bir'} | "+" | ".join(cells)+" |")
    lines += ["","Ölçüm adayların yüzeyde anlaştığı kök sonunu sınar. Kök türü ve ek işlevi için "
              "bağlamsal doğruluk ölçümü ayrı bir görevdir. DEV daha önce geliştirmede kullanılmıştır. "
              "Konum, bayt sınırları, fiziksel ID’ler ve parçaların UTF-8 baytları `rejects.jsonl` içindedir."]
    return "\n".join(lines)+"\n"
