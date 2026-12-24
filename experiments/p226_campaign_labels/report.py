import json

LABELS = {"target":"P225 hedefi", "withdrawal":"eve çekilişi", "climb":"tırmanışına katılan",
          "train":"düzeltilen TRAIN"}


def describe(arm):
    root,pos,events,_ = json.loads(arm["key"])
    chain = " + ".join([f"{root}/{pos}"] + [e for e,_ in events])
    return f"{chain} · {arm['ids']}"


def render(result):
    rows = result["decisions"]
    target, = (r for r in rows if r["role"] == "target")
    train = [r for r in rows if r["role"] == "train"]
    controls = [r for r in rows if r["role"] in ("withdrawal","climb")]
    finding = "seçti" if target["P226"]["correct"] else "seçemedi"
    lines = ["# P226 · Kampanya etiketleri", "",
             f"P226 A3, P225 cümlesinde beklenen çekiliş/NOUN + CASE_DAT yolunu {finding}. "
             f"Bu sözcüğün A2 çıkışı **{target['P226']['route']}**.",
             "", f"İki karşı örnekte beklenen tam yolu bulan A3 sayısı P185’te "
             f"{sum(r['P185']['correct'] for r in controls)}/2, P226’da {sum(r['P226']['correct'] for r in controls)}/2. "
             f"Düzeltilen TRAIN hedeflerine uyum {sum(r['P226']['correct'] for r in train)}/3.", "",
             "| Konum | Beklenen ID | P185 A3 | P226 A3 | P185 → P226 çıkışı | Sonuç |",
             "|---|---|---|---|---|---|"]
    for r in sorted(rows,key=lambda r:(r["role"] == "train",r["role"] != "target",r["sid"])):
        a,b = r["P185"],r["P226"]
        if a["correct"] and b["correct"]:
            verdict = "doğru yol korundu"
        elif b["correct"]:
            verdict = "doğru yola geçti"
        elif a["correct"]:
            verdict = "doğru yol kayboldu"
        else:
            verdict = "iki kolda da beklenen yol seçilmedi"
        lines.append(f"| {LABELS[r['role']]} · {r['sid']} · {r['raw']} | {r['ids']} | {describe(a)} | "
                     f"{describe(b)} | {a['route']} → {b['route']} | {verdict} |")
    cut = result["cut"]
    cut_text = f"{cut:.6f}" if cut is not None else "bulunamadı, A2 çekimser"
    lines += ["",f"A2 uyumu {result['fit_documents']} CALIB belgesinde öğrenildi. "
              f"Eşik {result['threshold_documents']} ayrı belgede belirlendi. Eşik değeri {cut_text}.",
              "", "P225 hedefi daha önce incelendi. Tırmanış örneği mevcut TRAIN içinde; BOUN örneği kaynak TRAIN kontrolüdür. "
              "Üç düzeltme tek bir kampanya belgesindedir. Bu tablo hedefli bir tanı ölçümüdür.",
              "", "Her adayın yerel, bağlam ve toplam puanı, önerilen ID’ler, yayımlanan ID’ler ve A2 kararı koşu klasöründeki `decisions.json` dosyasındadır."]
    return "\n".join(lines)+"\n"
