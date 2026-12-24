"""Korunan kararlarla ek önerileri ayır."""
from .bag import MODES,PRIMARY

TITLES={"p453":"P453","sinir":"Ad sınırı","eylem":"Fiil tabanı ve çatı","virgul":"Virgül sonrası",
        "tekrar":"Aynı adın tekrarı","basvuru":"Ayrı başvuru önerisi"}


def report(s):
    t=s["totals"]
    c=s["comparison"]
    side=s["controls"]
    m=t["stages"][PRIMARY]
    def join(values):
        return ", ".join(values) or "—"
    lines=["# P454 · Araç adlarında sınır ve bağlam","",
           f'13 ertelemenin {t["recovered"]} tanesi ana karşılaştırmada eşleşti. '
           f'Önceki tek sınır farkında tam eşleşme sayısı {t["fixed"]}/1.',
           f'Önceki 23 eşleşmenin {t["preserved"]} tanesi, 16 tek önerinin {t["single_kept"]} tanesi korundu. '
           f'{t["unchanged"]}/23 konumda ad sınırı ve önerilen anahtarlar bire bir aynı.',
           f'Ana sonuçta {m["verdicts"].get("uyum",0)}/37 tam uyum, {m["unique"]} tek uyumlu öneri, '
           f'{m["multiple"]} çoklu eşleşme var. {t["reference_only"]} ek başvuru eşleşmesi bu sayılara dahil edilmedi.',
           f'{t["stable_controls"]}/49 ayrı kontrol ve {t["stable_extra"]}/2 ek kontrol korundu.',"",
           "## Birikimli karşılaştırma","",
           "| Koşul | Uyum | Tek | Çoklu | Sınır farkı | Yol farkı | Erteleme | Tekrarsız uyum |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for stage in MODES:
        x=t["stages"][stage]
        v=x["verdicts"]
        unique=c["deduplicated"][stage]
        lines.append(f'| {TITLES[stage]} | {v.get("uyum",0)} | {x["unique"]} | {x["multiple"]} | '
                     f'{v.get("sinir_farki",0)} | {v.get("yol_farki",0)} | {v.get("ertele",0)} | '
                     f'{unique["verdicts"].get("uyum",0)}/{unique["total"]} |')
    lines.extend(["","Ana sonuç aynı adın tekrarına kadarki koşulları içerir. Son satır yalnız kısaltılmış adla başvuru bağını sınar. "
                  "Tam uyum için hem adın başlangıç ve bitişi hem de öneriler arasındaki kaynak anahtarı aranır.","",
                  "## Hangi koşul neyi değiştirdi?","",
                  "| Koşul | Yeni eşleşmeler | Kaybedilen eşleşmeler | Kaybedilen tek öneriler |","|---|---|---|---|"])
    for step,row in c["changes"].items():
        lines.append(f'| {TITLES[step]} | {join(row["gained"])} | {join(row["lost"])} | {join(row["lost_unique"])} |')
    lines.extend(["","## Önceden açık kalan 14 konum","",
                  "| Adres | Eski öbek | Önerilen öbek | İlk uyum | Dayanak | Ana sonuç |","|---|---|---|---|---|---|"])
    for r in s["rows"]:
        if r["scores"]["p453"]["verdict"]=="uyum":
            continue
        proof=r["proof"]
        v=proof.get(r["step"]) or proof.get("sinir",{})
        detail=" · ".join(str(x) for x in (v.get("raw"),v.get("rule"),v.get("address")) if x)
        if v.get("witnesses"):
            detail+=" "+str(len(v["witnesses"]))+" ayrı metin"
        lines.append(f'| {r["position"]} | {r["old_name"]} | {r["proposed"]} | {TITLES.get(r["first_gain"],"—")} | '
                     f'{detail.strip() or "—"} | {r["scores"][PRIMARY]["verdict"]} |')
    lines.extend(["","## Koruma denetimleri","",
                  f'- Ana sonuçta açık kalan adresler — {join(c["unresolved"])}.',
                  f'- Ayrı başvuru desteğiyle eşleşenler — {join(c["reference_only"])}.',
                  f'- 47 boş liste ve iki kök eksikliğinde değişiklik — {join([r["position"] for r in side["rows"] if not r["unchanged"]])}.',
                  f'- Hedefler dışındaki değişiklikler — {join(side["outside_changes"])}.'])
    for pos,r in side["extra"].items():
        lines.append(f'- {pos} · {r["name"] or r["raw"]} · '+
                     ("korundu" if r["unchanged"] and r["source_retained"] else "inceleme gerekiyor")+".")
    lines.extend(["",f'{len(s["checks"])} yapay sözleşme sınaması geçti. {t["kept"]}/37 kaynak yolu adaylar arasında korundu. '
                  "Aynı belgeden seçilen TRAIN örnekleri ve tekrar eden adlar bağımsız doğruluk ölçümü sağlamaz. "
                  "Hiçbir seçim uygulanmadı. P21 sabit. Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Koşullar](karsilastirma.json) · "
                  "[Kontroller](kontroller.json) · [Sonuç](result.json) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
