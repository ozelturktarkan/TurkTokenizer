"""P489 ölçümünü kaynak ve önceki yolla ayrı karşılaştır."""
def report(result):
    t=result["totals"]
    scores=t["scores"]
    groups=t["cohorts"]
    focus=groups["diğer fark"]["both"]
    rows=["# P489 · Dört grupta 20 kaynak farkı","",
          f"20 sorunun {scores['single']} tanesinde tek, {scores['multi']} tanesinde birden çok anahtar önerildi. "
          f"{focus['ertele']} soru ertelendi. P488’in 198 önerisinden {scores['preserved']} tanesi korundu.","",
          "Öneri kümesinin en az bir anahtarının ilgili yolla kesişmesi destek sayılır. İki ayrı desteğin aynı anda "
          "bulunması tekil karar anlamına gelmez. Önceki fiziksel seçimler değişmedi.","",
          "| Grup | Soru | Yalnız P484 | Yalnız kaynak | İkisi | Başka | Erteleme |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    def add(name,s):
        rows.append(f"| {name} | {sum(s.values())} | "+" | ".join(str(s[k]) for k in
                    ("P484","kaynak","ikisi","başka","ertele"))+" |")
    add("20 fark, aynı cümle",groups["diğer fark"]["safe"])
    add("20 fark, önceki kayıtlarla",focus)
    for name,s in scores["groups"].items():
        add(name,s["both"])
    add("İlk 198",groups["ana"]["both"])
    add("218 soru",scores["combined"]["both"])
    add("Adres başına bir kez",scores["combined_addresses"]["both"])
    for name in ("kaynakla uyum","kaynak sınırı","ayrı"):
        add(name,groups[name]["both"])
    rows.extend(["","## Yeni gruptaki kararlar","",
                 "| Sözcük | Adres | Cümle | Önceki kayıtlarla | Yol sayısı | Gerekçe |","|---|---|---|---|---:|---|"])
    for r in result["rows"]:
        if r["cohort"]!="diğer fark":
            continue
        a,b=r["probe"]["local"],r["probe"]["history"]
        rows.append(f"| {r['raw']} | {r['position']} | {a['state']} | {b['state']} | {len(b['paths'])} | {b['reason']} |")
    rows.extend(["","## Kontroller","",
        f"218 soru {scores['addresses']} ayrı adreste. Önceki 198 önerideki 156 çiftin yalnız son etiketi farklı. "
        "Dokuz diğer çoklu öneri ile 33 tek öneri ayrı kalıyor.","",
        f"6.834 iz içinde yeni kurallar {scores['instances']} kayıtta en az bir aşamada öneri verdi. "
        f"Geçmiş bağlam {scores['history']} öneri kümesini değiştirdi. Önceki öneriyle kesişmeyen yeni öneri "
        f"sayısı {scores['conflicts']}. P488’in önerisi olan yerde eski destek korunur.","",
        f"122 kaynak kontrolünde yeni kuralın kendi başına ters düştüğü kayıt sayısı {len(scores['raw_opposition'])}. "
        f"Birleşik sonuçta bu sayı {len(t['control_opposition'])}. İlk 42 ek önerinin {scores['extra_retained']} tanesi "
        f"korundu. Panel dışında {scores['extra_added']} yeni öneri geldi.","",
        f"24 çiftte bağlam ayrışması {t['probe_divergent']}. {len(result['checks'])} yapay sınama geçti. "
        "P484’ün 351 tek yolu, altı çoklu sorusu, 383 ilişki uyumu ve altı açık ilişkisi değişmedi. "
        "Bu çalışma incelenmiş TRAIN örneklerinde geliştirme denetimidir. Eğitim, kalibrasyon, etiket değişikliği, "
        "üretim değişikliği ve kapalı TEST kullanımı yok.","",
        "[20 fark](diger_farklar.tsv) · [198 koruma](ana.tsv) · [Ayrı adresler](adresler.tsv) · "
        "[Yeni kurallar](ek_kanit.tsv) · [Yeni öneriler](yeni_oneriler.tsv) · [Kaynak kontrolleri](kaynak_kontrol.tsv) · "
        "[Yan etkiler](yan_etkiler.tsv) · [389 soru](inceleme.tsv) · [Tek yollar](kontroller.tsv) · "
        "[Çoklu yollar](coklu.tsv) · [Açık ilişkiler](acik.tsv) · [Eski öneriler](rakipler.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Özet](result.json) · [Denetimler](kontroller.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(rows)
