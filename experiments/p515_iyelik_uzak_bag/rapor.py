"""Eski karar, basit zamir yakınlığı ve süzülmüş öneri için karşılaştırma."""
from .hazirla import require


def rate(n,total):
    return f"%{100*n/total:.2f}".replace(".",",") if total else "—"


def report(summary):
    t=summary["totals"]
    groups=summary["groups"]
    diag=summary["diagnostics"]
    actual=groups["second"]["combined"]
    lines=["# P515 · İkinci tekil iyelik ve uzak bağ","",
           f"126 ertelemenin {t['recovered']} tanesinde yeni ikinci tekil önerisi var. "
           f"{actual['deferred']} konumda erteleme sürüyor. Eski dokuz uyumun {t['kept']} tanesi korundu. "
           "Sekiz eski uyuşmazlık açık kaldı.","",
           f"Kaynağı üçüncü tekil olan 16.726 konumda {t['reverse']} yeni ters yön var. "
           f"Kaynağın çiftte olmadığı konumlarda ayrıca {t['new_outside']} yeni öneri çıktı. "
           "Bu son grup kişi başarımına katılmadı.","","## Karşılaştırma","",
           "| Grup | Yöntem | N | 2. tekil | 3. tekil | Erteleme | Uyum | Uyuşmazlık | Kapsam | Uyuşmazlık / öneri |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for group,title in (("second","2. tekil"),("deferred","126 erteleme"),("third","3. tekil"),
                        ("clean_second","2. tekil, süzülmüş"),("clean_third","3. tekil, süzülmüş"),
                        ("paired_matches","Kayıtlı doğru seçimler")):
        g=groups[group]
        for key,name in (("previous","P514"),("loose","Yalnız uzak zamir"),("combined","P515")):
            v=g[key]
            n=g["n"]
            d=v["second"]+v["third"]
            require(d==v["agreement"]+v["mismatch"]==n-v["deferred"],"Rapor paydası")
            lines.append(f"| {title} | {name} | {n} | {v['second']} | {v['third']} | {v['deferred']} | "
                         f"{v['agreement']} | {v['mismatch']} | {rate(d,n)} | {rate(v['mismatch'],d)} |")
    lines.extend(["","Her iki yeni karşılaştırma da P514’ün dolu önerilerini korur. Yalnız uzak zamir satırında "
        "arada bir ile dört sözcük varken yalnız “senin” yazımı aranır. P515’te zamir adayı, ara sözcükler "
        "ve hedefin yapısı birlikte denetlenir. Süzülmüş gruplar P514’teki tekrar ve örtüşme süzgecini kullanır. "
        "Satırlar bağımsız gruplar değildir. Boş payda — ile gösterilir.","",
        "## Sekiz uyuşmazlık ve 126 erteleme","",
        "Sekizinde de özgün kayıt ikinci tekil, önceki öneri üçüncü tekildir. Sol bağlamın sunduğu ipuçları "
        "inceleme içindir. Dokuz uyumun tamamı P14’te düzeltilmiş yakın “senin” örnekleridir. "
        "Bu kararlar tasarım gereği sabit kaldı.","",
        "| Grup | Gözlenen işaret | Konum |","|---|---|---:|"])
    for code,name in (("risk","Uyuşmazlık"),("deferred","Erteleme"),("deferred_head","Erteleme · baş"),
                      ("deferred_right","Erteleme · sağ bağlam"),("outside","Yeni · çift dışı")):
        for label,n in sorted(diag[code].items(),key=lambda x:(-x[1],x[0])):
            lines.append(f"| {name} | {label} | {n} |")
    lines.extend(["","Erteleme, baş ve sağ bağlam satırları aynı 126 adresin farklı dökümleridir. "
        "Yüklemin kişisi tek başına iyelik önerisi vermez.","","## Koruma ve izler","",
        f"Tüm izlerde eski kararla çatışan {t['conflicts']} ham işaret var. Eski 140 dış öneri ve "
        "bunların içindeki dokuz doğru seçim ayrı tutuldu. "
        f"İzlerdeki {t['original_matches']} kayıtlı doğru seçimin {t['paired_matches']} tanesi ana çiftlerde. "
        f"Tüm doğru seçimler arasında {t['new_on_matched']} konumda yeni bir kişi işareti görüldü. "
        "Hiçbir fiziksel seçim değişmedi.","",
        "- [143 konum](ana_143.tsv), [sekiz uyuşmazlık](uyusmazlik_8.tsv), [126 erteleme](erteleme_126.tsv) ve [dokuz koruma](koruma_9.tsv)",
        "- [Üçüncü tekil karşılaştırması](ucuncu_16726.tsv), [140 dış kontrol](ana_disi_140.tsv) ve [yeni öneriler](yeni_oneriler.tsv)",
        "- [Kontroller](kontroller.json), [sayılar](result.json) ve [makbuz](receipt.json)","",
        f"{len(summary['checks'])} yapay sınama geçti. Bu bir iç TRAIN incelemesi ve ajan taslağıdır. "
        "Bağımsız başarı iddiası yok. P21 ve kaynak etiketleri korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.",""])
    return "\n".join(lines)
