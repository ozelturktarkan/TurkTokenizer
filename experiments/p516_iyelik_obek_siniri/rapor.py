"""Bağ varsayımını, öneriyi ve korumayı ayrı raporla."""
from .hazirla import table


def report(summary,out):
    t=summary["totals"]
    g=summary["groups"]
    lines=["# P516 · İyelik ve öbek sınırı","",
        f"10 uzak bağda {g['remote']['raw_second']} ikinci tekil ve {g['remote']['raw_third']} üçüncü tekil "
        f"olasılığı bulundu. {g['remote']['added']} yeni öneri verildi, "
        f"{g['remote']['abstain']} konumda karar ertelendi. "
        "Önceki sekiz uyuşmazlığın kayıtlı etiketi ve eski önerisi sabit kaldı.","",
        f"10 ikinci ve 1.775 üçüncü tekil uyumunun {t['kept']} tanesi korundu. "
        f"Yeni kuralın ham yorumu bu grupta {t['protected_conflicts']} kez eski kararla çatıştı.","",
        "## 18 bağlam","",
        "| Öbek | Gözlenen yapı | Rakip okuma | Ham kişi | Kaynak | Birleşik kişi |",
        "|---|---|---|---|---|---|"]
    def person(code):
        return {"POSS_2_SING":"2. tekil","POSS_3_SING":"3. tekil","":"—"}[code]
    for r in table(out/"ana_18.tsv"):
        text=r["evidence"].replace("|","&#124;")
        lines.append(f"| {text} | {r['reason']} | {r['rival'] or '—'} | {person(r['raw_hint'])} | "
                     f"{person(r['reference'])} | {person(r['person'])} |")
    lines.extend(["","Ham kişi olası bağı gösterir. Birleşik kişi önceki öneri varsa onu korur. "
        "Boş kararda yalnız ek koşulları sağlayan işaretler kullanılabilir. — işareti öneri yok demektir.",
        "","## Özgün çiftteki karşılık ve koruma","",
        "| Grup | N | Ham uyum | Ham ters yön | Başka çift | Çift dışı | İşaret yok | Yeni öneri | Son erteleme |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for k,name in (("remote","Uzak bağ"),("risks","Eski uyuşmazlık"),("second","2. tekil koruma"),
                   ("third","3. tekil koruma"),("deferred","Önceki ertelemeler"),("outside","Dış kontroller"),
                   ("surname","Dur/dur"),("paired","Bütün kaynak çiftleri"),("clean","Süzülmüş çiftler"),
                   ("matches","Kayıtlı doğru seçimler")):
        x=g[k]
        values=" | ".join(str(x["raw"].get(field,0)) for field in
                          ("uyum","ters yön","başka çift","çift dışı","işaret yok"))
        lines.append(f"| {name} | {x['n']} | {values} | {x['added']} | {x['abstain']} |")
    lines.extend(["","Satırlar örtüşür. Başka çift, yazımın birden çok çiftinden yalnız bir bölümünün "
        "işareti desteklediğini ve kaynağın o bölümde olmadığını belirtir. Çift dışı, kaynak anahtarının "
        "hiçbir uygun çiftte bulunmadığını gösterir.","",
        f"19.252 izde {t['new']} yeni öneri var. Kaynağın bulunduğu çiftlerde {t['new_agreement']} uyum "
        f"ve {t['new_reverse']} ters yön, diğerlerinde {t['new_outside']} öneri kaydedildi. "
        f"Eski 1.805 doğru seçimden {t['new_on_matches']} tanesine yeni öneri geldi. "
        "Seçimler, etiketler ve P21 sabit tutuldu.","","## Kayıtlar","",
        "- [18 konum](ana_18.tsv), [10 uzak bağ](uzak_10.tsv) ve [sekiz uyuşmazlık](uyusmazlik_8.tsv)",
        "- [1.785 koruma](koruma_1785.tsv), [125 erteleme](kalan_125.tsv), [140 dış kontrol](ana_disi_140.tsv) ve [sağdaki yedi Dur/dur](dur_7.tsv)",
        "- [Yeni öneriler ve ham çatışmalar](degisimler.tsv), [denetimler](kontroller.json), [sayılar](result.json) ve [makbuz](receipt.json)","",
        f"{len(summary['checks'])} yapay sınama geçti. Bu iç TRAIN incelemesi bir ajan taslağıdır. "
        "Bilinen örneklerdeki kayıtlı kaynak uyumunu ölçer. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""])
    return "\n".join(lines)
