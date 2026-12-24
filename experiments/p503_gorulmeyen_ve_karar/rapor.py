"""Kayıtlı göstergeleri eğitim kararında nasıl kullanmalı?"""


def report(result):
    rows={r["group"]:r for r in result["rows"]}
    c=result["comparison"]
    risks={(v["group"],v["mode"]):v for v in c["risks"]}
    t=result["totals"]
    new=rows["yeni"]
    strict=rows["dar"]
    absent=rows["yeni_kok_yok"]
    before=risks["yeni","ortak"]
    after=risks["yeni","yol"]
    allrisk=risks["tumu","yol"]
    labels=dict(bilinen="Görülmüş yazım",ayni_yol="Yeni yazım, aynı yol",yeni_cekim="Bilinen kök ve tür, yeni çekim",
        diger_yeni_yol="Bilinen kök ve tür, diğer yeni yol",yeni_tur="Bilinen kök, yeni tür",
        yeni_kok_sozluk="Yeni kök, doğru tür sözlükte",yeni_kok_baska_tur="Yeni kök, yalnız başka tür sözlükte",
        yeni_kok_yok="Yeni kök, sözlükte yok")
    lines=["# P503 · Görülmemiş sözcükler ve eğitim kararı","",
        f"İç geliştirmede {t['positions']} sözcük konumunun {t['new']} tanesi yeni yazım. "
        f"Karşılaştırılabilir {new['valid']} yeni konumun {new['present']} tanesinde kaynak yolu adaylar arasında. "
        f"Eski seçicinin {new['matched']} önerisi kaynakla aynı. {new['absent']} kaynak yolu adaylarda yok, "
        f"{new['different']} konumda seçici başka bir yol önerdi.","",
        f"P502’nin tek aday ve bağlam koşulunu yeni yazımlarda eski seçimin yerine koymak, kıyaslanabilir "
        f"{after['tracked']} tek öneride {after['corrected']} olası düzeltme ve {after['harmed']} olası bozulma getirirdi. "
        "Hiçbir seçim değiştirilmedi.","",
        "## Eski seçici ve ön sözlük","",
        "| Grup | Kıyaslanabilir | Ayrı kök | Kaynak adaylarda | Kök eşleşti | Tam yol eşleşti | Eksik yol | Başka öneri |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,label in labels.items():
        lines.append(("| "+label+" | {valid} | {roots} | {present} | {root_hit} | {matched} | {absent} | {different} |").format(**rows[k]))
    lines+=["",
        f"Yeni yazımlarda {t['new']-new['valid']} konum kapsam dışında. Yeni kök tanımı iç kaynakta görülmemeyi esas alır. "
        f"Doğru türü sözlükte olan ve eski aday havuzunda da görünmeyen köklerden {rows['yeni_sozluk_siki']['valid']} konum var.","",
        f"Bu son gruptaki özel ad dışı, ekli ve deseni olumlu hedeflerde görülmüş {strict['valid']} konumda "
        f"{strict['root_hit']} kök ve {strict['matched']} tam yol eşleşmesi var. "
        f"Sözlükte bulunmayan yeni köklerin {absent['valid']} konumunda {absent['root_hit']} kök eşleşmesi var. "
        "Bir sözcüğün kökünü var olan ön sözlükle çözmek ile sözlüğe yeni kök kazandırmak ayrı hedeflerdir.","",
        "## Aynı yeni yazımlarda P502","",
        "| Koşul | Öneri | Destek | Çelişki | Eski seçimle kıyas | Düzeltme | Bozulma | Net |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for mode in ("yuzey","bicim","ortak","yol"):
        r=risks["yeni",mode]
        lines.append("| {mode} | {active} | {hit} | {conflict} | {tracked} | {corrected} | {harmed} | {net} |".format(**r))
    lines+=["",f"Bağlamlı iki koşulun karşılaştırılabilir tek öneri sayıları {before['tracked']} ve {after['tracked']}. "
        "Öneri kümelerinde birden çok aday bulunabilir. Destek sayısı tekil seçim doğruluğunu vermez.","",
        "## Kök ailesi ve ek zinciri","",
        "| Aile ve zincir | Konum | Farklı belge | Farklı kök | Kaynak adaylarda | Tam eşleşme |",
        "|---|---:|---:|---:|---:|---:|"]
    names=dict(kaynak="Kök kaynakta",hedef="Kök olumlu hedefte",yalniz_aday="Kök yalnız rakipte",yeni="Kök hiçbirinde yok",
        yalin="yalın",zincir_yeni="yeni olay dizisi",desen_yeni="tanıdık dizi, yeni tür veya geçiş",
        desen_bilinen="tanıdık desen")
    for row in c["cells"]:
        a,b=row["group"].split("/")
        lines.append(("| "+names[a]+", "+names[b]+" | {valid} | {documents} | {roots} | {present} | {matched} |").format(**row))
    lines+=["",
        f"Dört rol arasındaki {t['pairs']} çiftte belge, içerik, eski ham dizi ve küçük harfli birim imzası kesişimi yok. "
        "Dışlanan 11 cümle ve 21 sözcük ölçüme alınmadı. Kök ailesi aynı normalleştirilmiş madde başını ifade eder. "
        "Benzer cümleler ve önceki geliştirme kullanımı dışlanamadığı için bu sonuçlar bağımsız değerlendirme sayılmaz.","",
        "## Eğitim kararı","",
        f"1. Donmuş P21 adaylarını ve bütün alternatifleri koru. İç geliştirme genelinde {allrisk['tracked']} karşılaştırmada "
        f"{allrisk['corrected']} olası düzeltmeye karşı {allrisk['harmed']} bozulma var. P502 önerilerini doğrudan seçime veya etikete dönüştürme.",
        "2. A3 için yalnız çağrıda yeniden elde edilebilen işaretleri, kullanıcı onayından sonra, aynı bölümlü ve işaretsiz bir temel modelle karşılaştır. "
        "Arama tamlığı veya komşu adayları gerektiren işaretlerin mevcut girişte kullanılabilirliği ayrıca doğrulanmalı. Kaynak etiketleri ile görülme sınıfları yalnız ölçümde kalmalı.",
        "3. A3 puanları değişirse A2’yi o modele özel yeniden eğit ve kalibre et. Yanlış kabulü, doğru kabulü, ertelemeyi ve aday eksiklerini ayrı göster.",
        "4. Eksik kök, yanlış tür ve eksik fiziksel yol ayrı incelenmeli. Yeni A1 veya sözlük ayrı sürüm kararı gerektirir. Eğitim ve üretim değişikliği için otomatik geçiş yok.","",
        f"78 izleme adresinin {t['control_overlap']} tanesi iç bölümde. P416’nın 55 dışlaması iç bölümün dışında. "
        "Bu ajan taslağında eğitim, kalibrasyon, yeni puanlama, etiket değişikliği veya kapalı TEST kullanımı yok.","",
        "[Gruplar](gruplar.tsv) · [Kök ve zincir](kok_ve_zincir.tsv) · [Roller](roller.tsv) · [Etki](etki.tsv) · "
        "[İnceleme](inceleme.tsv) · [Örtüşme](girdiler.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
