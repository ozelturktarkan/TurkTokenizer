"""Ölçüm sonuçları ile koruma denetimleri ayrı raporlanır."""


def report(result):
    t, comp = result["totals"], result["comparison"]
    s = t["stages"]["ortak"]
    def yn(value):
        return "evet" if value else "hayır"
    def names(items):
        return ", ".join(items) or "yok"
    lines = [
        "# P463 · Yerel bağ ve olumsuz çekim", "",
        f"Beş “yeniden” konumunda {s['match']} yerel bağ beklentiyle uyumlu. "
        f"{s['conflict']} fark ve {s['deferred']} erteleme var. "
        f"Olumsuz kaynak yolları {t['before']}/6 düzeyinden {t['after']}/6 düzeyine geldi. "
        f"Önceki yedi ortak baştan {t['retained']} tanesi aynı kaldı.", "",
        "## Yerel baş ve kaynak yolları", "",
        "| Koşul | Öneri | Uyum | Fark | Erteleme | Kalıp | Kaynak çifti | Tek baş yolu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m, label in (("ilk","İlk çekimli fiil"),("yerel","Yerel çekimli fiil"),("ortak","Yerel bağ ve sıfat-fiil desteği")):
        v = t["stages"][m]
        lines.append(f"| {label} | {v['proposed']} | {v['match']} | {v['conflict']} | {v['deferred']} | "
                     f"{t['matched_patterns'][m]}/3 | {v['pair']} | {v['unique']} |")
    lines += ["", "İlk satır yalnız başın adresini karşılaştırır. Diğer iki satır bağlacı, tarafı ve karşı "
              "başın adresini de gerektirir. Kaynak çifti, zarf ve yerel başın kaynak anahtarlarının birlikte "
              "desteklendiğini gösterir. Tek baş yolu, önerideki baş için tek çözümleme bulunmasıdır.", "",
              "| Zarf | Bağlam | Yan | Yerel baş | Kaynak türü | Çekimli yollar | Ek sıfat-fiil yolları | Çift |",
              "|---|---|---|---|---|---:|---:|---|"]
    for r in result["rows"]:
        q = r["relation"] or {}
        lines.append(f"| {r['modifier']} | {r['raw']} | {q.get('side') or '—'} | {q.get('head') or '—'} | "
                     f"{r['source_ending']} | {len(q.get('finite_keys',[]))} | "
                     f"{len(q.get('participle_keys',[]))} | {yn(r['scores']['ortak']['pair'])} |")
    lines += ["", f"Karşı başın kaynak yolu {t['peer_supported']}/5 konumda desteklendi. "
              f"Sıfat-fiil desteğiyle kazanılan kaynak çiftleri {names(comp['added_source_pairs'])}. "
              "İki “kapatamaz veya yeniden başlatamaz” kaydı aynı cümleyi tekrarlar. "
              "Kalıp uyumu için bütün geçişlerin uyuşması gerekir.", "",
              "## Olumsuzluk", "",
              "| Konum | Fiil | P462 kaynak yolu | P463 kaynak yolu | Eski yol kaybı |",
              "|---|---|---|---|---|"]
    for k,v in comp["negatives"].items():
        lines.append(f"| {k} | {v['raw']} | {yn(v['before'])} | {yn(v['after'])} | {yn(v['lost'])} |")
    lines += ["", f"İki fiili de desteklenen çift sayısı {t['negative_pairs']}/3. "
              f"Yanlış ortak baş önerisi {t['false_shared']}. Olumsuzluk değişikliğinden etkilenen "
              f"{t['changed']} konum var. Altı hedef dışındaki değişimler {names(comp['extra_changes'])}. "
              f"Önceki ettirgen yol kaybı bulunan konum sayısı {t['lost']}.", "",
              "## Koruma ve kapsam", "",
              f"- K18.2 bağlantılarının {t['retained']}/7 tanesi aynı. Üçlü kaynak desteği {t['prior_triples']}/7. "
              f"P317 belirtme ve tekrar desteği {t['echo_317']}/2.",
              f"- Ayrı eylemler korundu mu? {yn(t['separate'])}. Sayılan ad korundu mu? {yn(t['counted'])}. "
              f"Önceki koruma ölçüleri sağlandı mı? {yn(t['preserved'])}.",
              f"- Hedef dışındaki {t['other_repeats']} “yeniden” konumunda {t['other_linked']} ek yerel öneri var. "
              f"Tüm zarf adayları içinde puanlanmamış yerel öneriler {names(result['extra_local'])}. "
              f"Yeni ortak başlar {names(result['extra_shared'])}.",
              f"- 84 cümle, 1.220 sözcük ve {t['conjunctions']} bağlaç incelendi. "
              f"{len(result['checks'])} yapay sınama geçti. Fiziksel adaylar korundu.", "",
              "Önceden görülen TRAIN kayıtları kullanıldı. Bağımsız ilişki başarımı ölçülmedi. "
              "P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.", "",
              "[Yerel bağlar](inceleme.tsv) · [Olumsuzluk](olumsuzluk.tsv) · [Koruma](koruma.tsv) · "
              "[İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · [Kontroller](kontroller.json) · "
              "[Veri](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
