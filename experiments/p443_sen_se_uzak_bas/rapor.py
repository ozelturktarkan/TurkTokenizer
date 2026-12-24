"""İnsan tarafından okunabilir P443 sonuçları."""
from .bas import MODES, LABELS


def report(result):
    totals=result["totals"]["modes"]
    last=totals["full"]
    nat=last["natural"]
    gap=last["gap"]
    ctrl=last["control"]
    risk=last["risk"]
    lines=["# P443 · Sen / se ve uzak başlar","",
           f"Son koşulda iki uzak baştan **{nat['only']}/2** tanesi tek baş konumu olarak bulundu. "
           f"Beş aralıklı kontrolde **{gap['paths']}/5** beklenen yol, beş eski kontrolde "
           f"**{ctrl['source']}/5** kaynak çifti adaylar arasında kaldı.","",
           f"Üç doğal ve üç tasarlanmış örnekteki 12 eski ad çiftinden {nat['held']+risk['held']} tanesi "
           f"tek baş kanıtıyla bekletilebilir. {nat['active']+risk['active']} tanesi bu ölçüte göre açık kaldı. "
           "Hiçbir karar uygulanmadı.","","## Koşulların karşılaştırması","",
           "| Koşul | Tek beklenen konum¹ / 2 | Aralıklı yol / 5 | G33 / 1 | Eski kaynak çifti / 5 | "
           "Fazladan baş çıkan örnek / 17 | Etkin eski ad çifti / 12 |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for name,label in zip(MODES,LABELS):
        groups=totals[name]
        lines.append(f"| {label} | {groups['natural']['only']} | {groups['gap']['paths']} | "
                     f"{groups['adjacent']['paths']} | {groups['control']['source']} | "
                     f"{sum(v['extra'] for v in groups.values())} | "
                     f"{groups['natural']['active']+groups['risk']['active']} |")
    lines.extend(["","¹ Önceden yazılan iki uzak baş beklentisinden kaçında yalnız beklenen konum bulunduğunu gösterir. "
                  "Kanonik yol sayısı ayrı tutulur. Beklentiler ajan taslağıdır.","",
                  "## Son koşulda her örnek","",
                  "| Kod | Öbek | Beklenen baş | Bulunan başlar | Çift | Beklenen yol | Hedefte kaynak çifti | Etkin ad rakibi |",
                  "|---|---|---|---|---:|---|---|---:|"])
    def flag(value):
        return "—" if value is None else "var" if value else "yok"
    for r in result["rows"]:
        s=r["modes"]["full"]
        spec=r["spec"]
        words=r["words"]
        idx=spec["target"]
        target=words[idx] if idx is not None else "aranmıyor"
        found=", ".join(f"{words[i]} (+{i})" for i in s["positions"]) or ("yok" if r["ready"] else "eksik veri")
        evidence=flag(s["target_path"]) if idx is not None else "—"
        if r["available"] is False:
            evidence="aday eksik" if r["ready"] else "incelenemedi"
        lines.append(f"| {r['id']} | {' '.join(words)} | {target} | {found} | {s['pairs']} | "
                     f"{evidence} | {flag(s['target_source_kept'])} | {s['active_rivals']} |")
    lines.extend(["","## Nasıl yorumlanmalı?","",
                  "- N1’de “kendisini” ara nesne, “çizdiğin” sıfat-fiil adayıdır. Aynı sözcükte birden fazla yol kalabilir.",
                  "- N2’de “beni” için belirtme hâlinde zamir yolu vardır. İkinci kişi iyelikli açık baş beklenmiyor. "
                  "Çekimserlik, örtük bir tamlamanın çözüldüğünü göstermez.",
                  "- N3’te “niyetin” için taslak ikinci tekil iyelik bekliyor. P435 kaynağı ilgi hâli veriyor. "
                  "Hedef konum ve kaynakla aynı yol ayrı sayılır.",
                  f"- G07, T08 ve T33 tasarımlarından {risk['no_match']}/3 tanesinde uyumlu baş önerilmedi. "
                  "Bu durumda eski ad çiftlerinin tümünü kaldırmak ayrıca bir erteleme kararı gerektirir.",
                  f"- A1–A5 aralıklı tasarımlarında {gap['unavailable']} eksik inceleme ve {gap['missing']} hedef yolu eksikliği var. "
                  f"{gap['only']} örnekte tek beklenen konum, {gap['unique_paths']} örnekte beklenen tek yol kaldı.",
                  f"- K1–K5 kontrollerinden {ctrl['same']}/5 tanesinde P441 çift kümesi aynen korundu. "
                  "Kaynak çiftinin korunması bütün rakiplerin ayrıldığı anlamına gelmez.","",
                  f"{len(result['checks'])} yapısal sınama geçti. Önceden seçilmiş TRAIN ve tasarım örnekleri kullanıldı. "
                  "P21, etiketler ve üretim kararları değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Aday izleri](izler.jsonl) · [Tablo](inceleme.tsv) · [Karşılaştırmalar](karsilastirma.json) · "
                  "[Sonuç verisi](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
