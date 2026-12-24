def number(value):
    return "—" if value is None else f"{value:.6f}".replace(".", ",")


def render(result, rows):
    lines = ["# P242 · Yönelme ve gelir gelmez bağı", "",
             f"Dört hedefte A3 doğru fiziksel fiil yolunu **{result['selected']}/4** kez seçti. "
             f"Yeni A2 bu yolu **{result['accepted']}/4** kez yayımladı.", "",
             "| Hedef | Bağ | P241 rota ve ID | P242 A3 öneri ID’leri | P242 A2 puanı | P242 rota ve ID |",
             "|---|---|---|---|---:|---|"]
    for r in rows:
        if r["group"] != "target":
            continue
        old, new = r["P241"], r["P242"]
        lines.append(f"| {r['sid'][5:15]} · {r['prev']} | {'var' if r['evidence'] else 'yok'} | "
                     f"{old['route']} {old['emitted']} | {new['ids']} | {number(new['score'])} | "
                     f"{new['route']} {new['emitted']} |")
    lines += ["", f"A2 eşiği {number(result['threshold'])}. Dört hedefin "
              f"{result['targets_with_unchanged_neighbors']} tanesinde diğer tüm konumların ID’leri korundu.",
              "Hedeflerde beklenen bağlam okuması gel/VERB + TAM_AOR + AGR_3_SING, fiziksel ID’leri "
              "[216957, 224237, 223729]. Dört özgün ParlaMint etiketi de gelir/NOUN.", "",
              "## Kontroller", "", "| Grup | P241 ile aynı rota ve ID | Yeni bağ tetiklendi |",
              "|---|---:|---:|"]
    for k, title in (("income", "Gerçek gelir/NOUN"), ("manner", "İster istemez"), ("unlinked", "Açık yönelme bağı olmayan gelir gelmez")):
        c = result["controls"][k]
        lines.append(f"| {title} | {c['kept']}/{c['total']} | {c['triggered']} |")
    lines += ["", "Korunma, hedef sözcüğün ve cümledeki diğer tüm sözcüklerin P241 ile aynı çıktıyı "
              "üretmesidir. “İster istemez” grubunun P241 tabanında iki eski BPE → fiil geçişi vardır.",
              "", "## A2 kalibrasyon tanıkları", "",
              "| CALIB | Belge | Konum | Sağ fiil kanıtı | Yeni bağla değişen | Kullanılabilir etiketli / doğru |",
              "|---|---:|---:|---:|---:|---:|"]
    for k, title, n in (("fit", "Öğrenme", result["fit_documents"]),
                        ("threshold", "Eşik", result["threshold_documents"])):
        s = result["support"][k]
        lines.append(f"| {title} | {n} | {s['rows']} | {s.get('right_accepted',0)} | "
                     f"{s.get('changed',0)} | {s.get('eligible_labeled',0)} / {s.get('correct_labeled',0)} |")
    if not result["support"]["threshold"].get("eligible_labeled", 0):
        lines += ["", "Eşik belgelerinde yeni bağla seçilen yol için kullanılabilir etiketli tanık çıkmadı. "
                  "Bu panel, bağın bağımsız isabetini ölçmüyor."]
    lines += ["", "P185 sabit tabandır. Dört hedef daha önce incelenmiş TRAIN örnekleridir. "
              "Her konumun önerisi, A2 gerekçesi, puanı ve yayım ID’leri koşudaki `decisions.json` dosyasındadır.", ""]
    return "\n".join(lines)
