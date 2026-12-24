"""Doğal kayıtları, ilgi kontrolünü ve tasarlanmış bağlamları ayır."""
def report(result):
    s = result["totals"]
    side = result["controls"]
    main = s["stages"]["ortak"]
    guard = side["genitive"]
    names = {"bicim":"Üç fiziksel yol","ad":"Yalnız ad kanıtı","sahip":"Yalnız sahip kanıtı",
             "ortak":"Ortak koşul","terim":"Ayrı tamlama varsayımı"}
    def paths(row,mode):
        return ", ".join(row["scores"][mode]["codes"]) or "—"
    def show(seq):
        return ", ".join(seq) or "yok"
    def cue(obj):
        if not obj:
            return "—"
        return obj["raw"]+" · "+(obj["number"] or "açık")
    def yes(value):
        return "evet" if value else "hayır"
    lines = ["# P457 · Adın ve sahibin sayısı","",
             f"Altı doğal konumun {main['hit']} tanesinde kaynak yolu ortak öneriler arasında. "
             f"{main['single']} tek kaynak yolu, {main['multiple']} çoklu öneri, {main['wrong_single']} farklı tek yol "
             f"ve {main['empty']} erteleme var. İki ayrı sayı kanıtı birlikte {sum(s['observed'].values())}/6 konumda bulundu.",
             "", "## Doğal karşılaştırma", "",
             "| Koşul | Kaynak var | Tek kaynak | Farklı tek | Çoklu | Boş | Toplam yol |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for mode,label in names.items():
        a = s["stages"][mode]
        lines.append(f"| {label} | {a['hit']} | {a['single']} | {a['wrong_single']} | {a['multiple']} | {a['empty']} | {a['paths']} |")
    lines += ["",f"Ad için {s['noun']}/6, tamlayan için {s['holder']}/6 konumda bağımsız bağlam işareti bulundu. "
              f"Ortak koşulda kaynağı dışarıda bırakan adresler {show(main['lost'])}. "
              f"Ayrı tamlama varsayımında {s['term']}/6 konumun başka bir metinde farklı hâl tanığı var. "
              "Bu varsayım ortak sayımı etkilemez.",
              "", "| Adres | Biçim | Ad kanıtı | Tamlayan kanıtı | Ortak | Ayrı varsayım | Kaynak var |",
              "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        lines.append(f"| {r['position']} | {r['raw']} | {cue(r['noun'])} | {cue(r['holder'])} | "
                     f"{paths(r,'ortak')} | {paths(r,'terim')} | {yes(r['scores']['ortak']['hit'])} |")
    lines += ["", "## Dallar ve yapay karşılaştırma","",
              "| Dal | Ad / iyelik | Kaynak | Ortak kümede | İki doğrudan kanıt | Yapay eşleşme |",
              "|---|---|---:|---:|---:|---:|"]
    for b,label in (("K05.1","çoğul / tekil"),("K05.2","çoğul / çoğul"),("K05.3","tekil / çoğul")):
        lines.append(f"| {b} | {label} | {s['source_codes'].get(b,0)} | {main['branches'][b]} | "
                     f"{s['observed'][b]} | {s['synthetic'][b]}/6 |")
    lines += ["", "Bir dalın adaylar arasında kalması o dal için iki sayı işaretinin bulunduğu anlamına gelmez. "
              "Her fiziksel aday kümesi üç tasarlanmış sol bağlamla karşılaştırıldı. "
              "Bu 18 denetim doğal ölçüme katılmadı.",
              "", "## Ayrı kontrol · tarihin verilerini", "",
              f"{guard['position']} için ilk küme {paths(guard,'bicim')}. Tamlayan kapalıyken {paths(guard,'ad')}, "
              f"açıkken {paths(guard,'ortak')}. Tamlayan işareti {cue(guard['holder'])}. "
              f"Doğrudan ad işareti {cue(guard['noun'])}. "
              f"Kaynakla tekil uyum {yes(guard['scores']['ortak']['single'])}. "
              f"İlgi okumasının yanında {len((guard['holder'] or {}).get('alternative',[]))} başka sol yol saklandı.",
              "", "## Koruma", "",
              f"{s['source_kept']}/6 kaynak anahtarı fiziksel kümede. {side['retained']} sözcükte P456 adayları korundu. "
              f"53 ayrı adreste beklenmeyen öneriler {show(side['unexpected'])}. Ana grup ve ilgi kontrolü dışında "
              f"{s['extra']} üçlü puanlanmadı. {len(result['checks'])} yapay birim sınaması geçti.",
              "", "P456’daki 12 kaynak çifti, dokuz tek çift ve dört açılmış erteleme kayıttan kontrol edildi. "
              "P455 ve P454 kararları yeniden çalıştırılmadı. Üç sol tür farkı ve iki “belirtmedikçe” kaydı açık tutuldu.",
              "", "Aynı TRAIN belgesinde geliştirme incelemesi. Bağımsız değerlendirme yapılmadı. "
              "P21 ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST yok.",
              "", "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Aşamalar](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
