"""P434 · Sayımlar yalnız kayıtlı TRAIN bağlantılarını betimler."""
from .kanit import LABELS


def num(x):
    return f"{x:,}".replace(",",".")


def report(s):
    a,t = s["alerts"],s["totals"]
    lines = ["# P434 · Tamlayan ile olası baş arasındaki kanıtlar","",
        f"{num(t['n'])} bağın {num(s['eligible'])} tanesinde üçüncü kişi iyelik adayı var. "
        f"{s['any_rival']} biçimsel rakibin **{a['n']}** tanesinde P430 bağlam uyarısı da var. "
        f"Bunlar {a['unique']} tekrarsız bağa ve {a['documents']} belgeye ait. "
        "Elde doğru baş etiketi yok. Gruplar gözlem türünü gösteriyor.","",
        "## Her bağ tek satırda","","| Gözlem | Bağ | Tekrarsız bağ | Belge |","|---|---:|---:|---:|"]
    for k,label in LABELS.items():
        b = s["groups"][k]
        lines.append(f"| {label} | {num(b['n'])} | {num(b['unique'])} | {b['documents']} |")
    lines.extend(["",f"İlk sekiz satır uyarı kümesidir. P431’in {s['counter']} karşı kanıtı bu kümenin içindedir. "
        f"Tüm tabloda {num(t['unique'])} farklı metin imzası ve sıra çifti, {num(t['contents'])} farklı içerik "
        f"ve {t['documents']} belge vardır. {s['nonordinal']} bağda kayıt dizini ile söz birimi sırası farklıdır. "
        "Her iki bilgi saklandı. Belge sayıları toplanmaz.","",
        "## Yüklem şartının etkisi","",
        f"Belirtme hâlindeki {s['objects']} adıl olasılığında P432’nin geniş ölçütü {s['extended']} "
        f"uyumlu fiilimsi gösterdi. Çekimli aday da istenirse {s['predicate']} kalıyor. "
        f"Uyarı dışında kalan {s['extra']} örneğin {s['extra_local']} tanesi yerel ölçütü de sağlıyor. "
        "Uyarı seçilirken kullanılan çekimli fiil ikinci bir bağımsız kanıt sayılmadı.","",
        "| Adıl ve yerel fiilimsi görülen uyarılar | Korunmuş çekim adayları | -mA ve bitişik emir adayı |",
        "|---|---|---|"])
    for r in s["detail"]["alerts"]:
        if r["group"]!="verb_alt":
            continue
        sites = r["finite"]
        trace = ", ".join(v["raw"]+" ("+"/".join(v["tenses"])+")" for v in sites)
        mark = "var" if any(v["vn_imp"] for v in sites) else "yok"
        lines.append(f"| {r['context']} | {trace} | {mark} |")
    lines.extend(["",f"Bu grupta {s['single']} bağ tek bir çekimli konuma dayanıyor. "
        f"{s['vn_imp']} bağda iyelikli -mA adayı ile bitişik emir okuması var. "
        "Emir yolu ilgeç okumasıyla yarışabilir. Hiçbir çekim yolu silinmedi.","",
        "## Ayrı kontroller","",
        f"P429’un 29 kontrolünde P428’in {s['held']} askısı ile {29-s['held']} açık varsayımı değişmedi. "
        f"{s['ctrl_alerts']} kontrol uyarısı ana tabloya katılmadı. İlk 113 bağ, onların içindeki dört dayanak, "
        "iki doğal kontrol, beş kurgu, tek kaynak incelemesi ve P417’nin üç yazım ile 52 eski aday eksikliği "
        "kontrolü ayrı kayıtlarda korundu.","",
        f"{len(s['checks'])} yapısal sınama geçti. Bu bir ajan incelemesidir. Aday seçilmedi, etiket yazılmadı. "
        "P21 sabit kaldı. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[Tablo](inceleme.tsv) · [Aday yolları](baglar.jsonl) · [Kesitler](karsilastirma.json) · "
        "[Kontroller](kontroller.json) · [Sayımlar](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
