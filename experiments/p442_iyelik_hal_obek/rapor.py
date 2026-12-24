"""P442 karşılaştırma ve olası düzeltme notları."""
import json

NAMES={"direct":"Yalnız bitişik","modifier":"Niteleyiciye izin ver","compound":"İç ada da izin ver",
       "person":"Yalnız kişi uyumu","joint":"Kişi ve taslak hâl beklentisi"}
SCOPE={"direct":"Bitişik","modifier":"Niteleyici olası","compound":"İç ad olası","uncertain":"Sınır belirsiz"}
CASES={"NONE":"ek yok","CASE_ACC":"belirtme","CASE_DAT":"yönelme","CASE_LOC":"bulunma",
       "CASE_ABL":"ayrılma","CASE_GEN":"ilgi"}
PERSON={"POSS_1_SING":"1. tekil","POSS_2_SING":"2. tekil","POSS_3_SING":"3. tekil",
        "POSS_1_PLUR":"1. çoğul","POSS_2_PLUR":"2. çoğul","POSS_3_PLUR":"3. çoğul"}


def describe(key):
    lemma,start,seq,_=json.loads(key)
    tags=[a for a,_ in seq]
    kind={"NOUN":"ad","ADJ":"sıfat"}.get(start,start)
    extras=[PERSON.get(a,CASES.get(a,{"ZERO_NOUN":"adlaşma","NUMBER_PL":"çoğul"}.get(a,a))) for a in tags]
    return " + ".join([f"{lemma} ({kind})",*extras])


def report(result):
    t=result["totals"]
    c=t["control"]
    d=t["review"]
    free=t["modes"]["person"]
    rows=result["rows"]
    lines=["# P442 · İyelik, dış hâl ve öbek sınırı","",
           f"Yalnız kişi uyumu, korunan beş kaynak çiftinden **{free['preserved']}** tanesini adaylar arasında tutuyor. "
           f"Beş uyuşmazlığın {d['source_case']} tanesinde kaynak yolu da bağlam notundaki hâle uyuyor. "
           f"{d['person_only']} örnekte yalnız iyelik kişisini değiştirerek ulaşılan bir aday var.","",
           f"On öbekten {c['same_p441']+d['same_p441']} tanesinde kişiyle uyumlu çift kümesi P441’in uyum ve ek koluyla aynı. "
           "Bunlar önceden seçilmiş TRAIN örnekleri. Hiçbir aday otomatik kabul edilmedi.","",
           "## Öbek sınırının etkisi","",
           "| Koşul | Tek çift | Birden fazla | Ertelenen | Korunan kontrol / 5 | Açık uyuşmazlık / 5 |",
           "|---|---:|---:|---:|---:|---:|"]
    for k,v in t["modes"].items():
        lines.append(f"| {NAMES[k]} | {v['one']} | {v['many']} | {v['held']} | {v['preserved']} | {v['conflicts']} |")
    lines.extend(["","İlk üç satır kişi uyumuyla başlar ve sırasıyla daha fazla öbek türüne izin verir. "
                  "Dördüncü satır aradaki sözcüklerden kaynaklanan belirsizliği dikkate almaz. "
                  "Son satırda bu dördüncü kümeye ajanın elle yazdığı hâl beklentisi eklenir. "
                  "Erteleme çözüm sayılmaz.","","## Kişi ve hâlin ayrı katkıları","",
                  f"Hâl varsayımı tek başına {d['case_reduces']+c['case_reduces']} öbekte ad yollarını azalttı. "
                  f"Kişi koşulundan sonra {d['extra_case_reduces']+c['extra_case_reduces']} öbekte ek daralma sağladı. "
                  "Hâl sütunu iyeliksiz adları da içerir. Kesişim aynı aday anahtarında aranır.","",
                  "| Öbek | Grup | Öbek sınırı | Ad | Hâl | Kişi | Kesişim | Beklenen hâl |",
                  "|---|---|---|---:|---:|---:|---:|---|"])
    for r in rows:
        n=r["counts"]
        label="Kontrol" if r["group"]=="control" else "İnceleme"
        lines.append(f"| {r['phrase']} | {label} | {SCOPE[r['scope']]} | {n['nouns']} | {n['case']} | "
                     f"{n['person']} | {n['joint']} | {CASES[r['note']['case']]} |")
    for tag,title in (("review","Beş uyuşmazlık"),("control","Beş kontrol")):
        lines.extend(["",f"## {title}"])
        for r in rows:
            if r["group"]!=tag:
                continue
            n=r["note"]
            choices=" / ".join(describe(h) for _,h in r["modes"]["person"]) or "uyumlu yol yok"
            lines.extend(["",f"### {r['phrase']} · {r['addresses'][1]}","",r["sentence"],"",
                          f"- Kaynak yolu {describe(r['reference'][1])}.",
                          f"- Kişi uyumlu yollar · {choices}.",
                          f"- Ajanın bağlam notu · {n['note']}"])
            if r["parallel"]:
                lines.append("- Yakın solda olası belirtmeli ad ve -ıp/-ip zarf-fiili, sağda yüklem adayı var. "
                             "Bu paralellik tek başına nesne ilişkisini kesinleştirmez.")
            if any(a["person_only"] for a in r["alternatives"]):
                lines.append("- Kökü ve diğer ekleri koruyup yalnız kişiyi değiştiren bir yol mevcut.")
            if len(r["joint"])>1:
                lines.append("- Hâl ve kişi birlikte birden fazla yol bırakıyor. Kök türü ayrıca incelenmeli.")
            if r["scope"]=="uncertain":
                lines.append("- Aradaki sözcük için rakip bir okuma var. Sınır denetimli kollar bu bağı bekletti.")
            if not r["p441_match"]:
                lines.append("- Adaylar P441’den farklı. Tam anahtarlar inceleme dosyasında.")
            for v in r["other_p424_heads"]:
                lines.append(f"- P424’te aynı tamlayan için diğer baş “{v['raw']}” ({v['state']}). Durumu değişmedi.")
    lines.extend(["","## Kapsam","",
                  f"{len(result['checks'])} sınama geçti. P21, kaynak etiketleri, eski bağlantılar ve üretim korundu. "
                  "Bağlam notları ajan taslağıdır. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
                  "[İzler](izler.jsonl) · [Tablo](inceleme.tsv) · [Düzeltme adayları](oneriler.json) · "
                  "[Tüm karşılaştırmalar](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
