"""Görev ve kaynak anahtarı için farklı paydalar."""
from .bag import MODES


def report(result):
    totals, compare = result["totals"], result["comparison"]
    final = totals["stages"]["ortak"]
    def yn(v):
        return "—" if v is None else "evet" if v else "hayır"
    def names(v):
        return ", ".join(v) or "yok"
    labels = dict(yerel="Yerel öbek",esgudum="Eşgüdüm dahil",ortak="Paralel işlem dahil")
    lines = ["# P464 · Eylem adı, olumsuz emir ve yerel bağ","",
        f"Sekiz konumda görev ve baş uyumu {final['match']}/8. "
        f"{final['imperative']} emir önerisi ve {final['deferred']} erteleme var. "
        f"Kaynak adayı bulunan altı konumda hedef ve başın birlikte desteği {final['joint']}/6. "
        f"İki “kapatma” örneğinde görev ve baş uyumu {totals['missing_roles']}/2.","",
        "## Üç koşul","",
        "| Koşul | Öneri | Ad | Emir | Görev ve baş | Fark | Erteleme | Hedef yolu | İki kaynak yolu | Tek yol |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m in MODES:
        v = totals["stages"][m]
        lines.append(f"| {labels[m]} | {v['proposed']} | {v['name']} | {v['imperative']} | {v['match']}/8 | "
                     f"{v['conflict']} | {v['deferred']} | {v['source']}/6 | {v['joint']}/6 | {v['unique']} |")
    lines += ["","Görev ve baş uyumu, eylem adı önerisi ile beklenen dayanak adresini gerektirir. "
              "İki kaynak yolu, her iki sözcüğün ilgili anahtarlarının da desteklenmesi demektir. "
              "Tek yol, uyumlu öneride hedef için yalnız bir koşullu anahtar bulunmasıdır.","",
              "| Konum | Bağlam | Dal | Dayanak | Ad görevi ve baş | Hedef kaynağı | Baş kaynağı | Aday sayısı |",
              "|---|---|---|---|---|---|---|---:|"]
    for r in result["rows"]:
        v = r["scores"]["ortak"]
        lines.append(f"| {r['position']} | {r['context']} | {v['role']} | {v['reason'] or '—'} | "
                     f"{yn(v['match'])} | {yn(v['source'])} | {yn(v['anchor_source'])} | {v['count']} |")
    lines += ["","## İki eksik kaynak adayı","",
              "2.1.5522/4 ve 2.1.5544/4 için kaynakta eksiz “kapatma” adı var. P21 havuzunda bu anahtar yok. "
              "Her birinde “kapa + ettirgenlik + eylem adı” ile “kapat + eylem adı” yolları ayrı tutuldu. "
              "Bu iki örnek altı konumluk tam kaynak hesabına ve seçici hata sayısına girmiyor. "
              "[Eksik aday tablosu](eksik_aday.tsv) olası emir yollarını da gösterir.","",
              "## “Yeniden başlatma ve kapatma desenlerini”","",
              "P463’te yerel başın konumu “başlatma” idi. İki baş için yalnız emir yolları önerilmişti.","",
              "| Koşul | Karar | Baş adresi korundu | Emir kullanıldı | İki işlem adı ve ortak baş |",
              "|---|---|---|---|---|"]
    for m in MODES:
        v = compare["special"][m]
        kind = {"eylem_adi":"Eylem adı","cekimli":"Çekimli","ertele":"Erteleme"}[v["kind"]]
        lines.append(f"| {labels[m]} | {kind} | {yn(v['address_retained'])} | {yn(v['imperative'])} | "
                     f"{yn(v['resolved'])} |")
    keep = totals["retained"]
    lines += ["","## Koruma ve kapsam","",
              f"- P463’teki beş yerel bağ {keep['local']}/5, olumsuz kaynak yolları {keep['negative']}/6 ve "
              f"ortak başlar {keep['shared']}/7 oranında korundu.",
              f"- Üç kaynak yolu desteği {totals['triples']}/7. P317 desteği {totals['echo']}/2. "
              f"Ayrı eylemler korundu mu? {yn(totals['separate'])}. Sayılan ad korundu mu? {yn(totals['counted'])}.",
              f"- P451’de görev ve tercih edilen yol {totals['natural']}/33. Bunların içindeki olumsuz emirler "
              f"{totals['commands']}/26. Tasarım uyumu {totals['designs']}/16. "
              f"Karar kaydı tüm alanlarıyla aynı olanlar {totals['unchanged']}/49. "
              f"Farklı kayıtlar {names(compare['p451_changed'])}.",
              f"- Ana sekiz konumun dışında {totals['other_proposals']} puanlanmamış K08 veya nesne önerisi var. "
              f"84 cümle ve 1.220 sözcükte fiziksel adaylar aynı. {len(result['checks'])} yapay sınama geçti.","",
              "Önceden görülen TRAIN örnekleri ve tasarımlar için geliştirme kaydıdır. "
              "Bağımsız doğruluk ölçülmedi. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.","",
              "[İnceleme](inceleme.tsv) · [Koruma](koruma.tsv) · [İzler](izler.jsonl) · "
              "[P451 izleri](p451_izler.jsonl) · [Karşılaştırma](karsilastirma.json) · [Kontroller](kontroller.json) · "
              "[Sonuç verisi](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
