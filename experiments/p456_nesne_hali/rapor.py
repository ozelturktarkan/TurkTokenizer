"""Kaynak yolu, taslak ve eylem kanıtı farklı sütunlarda kalır."""
def report(result):
    s = result["totals"]
    c = result["comparison"]
    ctrl = result["controls"]
    joint = s["stages"]["ortak"]
    rows = result["rows"]
    def places(seq):
        return ", ".join(seq) or "yok"
    def count(values):
        seen = [v for v in values if v is not None]
        return f"{sum(seen)}/{len(seen)}"
    def mark(value):
        return "—" if value is None else ("evet" if value else "hayır")
    labels = {"belirtme":"Belirtme","iyelik_belirtme":"İyelik + belirtme",
              "yalin_iyelik":"Yalın iyelik",None:"Erteleme"}
    lines = ["# P456 · Nesne görevi ve dış hâl","",
             f"13 öneri ve dört ertelemede kaynak hedef–eylem çifti {joint['pair']}/17, "
             f"tek çift {joint['unique']}/17, taslak yapı uyumu {joint['structure']}/17. "
             f"{joint['deferred']} erteleme kaldı. Önceki dört ertelemenin {len(s['recovered'])} tanesinde kaynak çifti bulundu.",
             "", "## Aşamalar", "",
             "| Koşul | Eylem adresi | Tam eylem | Hedef | Çift | Tek çift | Dış yapı | Taslak bağ | Erteleme |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, v in [("P455 · 17",s["stages"]["p455"]),("Yalnız eylem güncel · 17",s["stages"]["eylem"]),
                    ("Ortak · 17",joint),("Önceki öneriler · 13",c["by_subset"]["oneri"]["ortak"]),
                    ("Önceki ertelemeler · 4",c["by_subset"]["erteleme"]["ortak"]),
                    ("Tekrarsız · 16",c["deduplicated"]["ortak"])]:
        lines.append("| "+name+" | "+" | ".join(str(v[k]) for k in
                     ("role","action","source","pair","unique","form","structure","deferred"))+" |")
    lines += ["","Çift, kaynak hedef yoluyla beklenen adresteki tam eylem anahtarını birlikte arar. "
              "Tek çiftte iki tarafta da birer yol kalır. Dış yapı ajan taslağıyla karşılaştırılır. "
              "Taslak bağ ayrıca tam eylemi ve varsa eylem adının başını gerektirir. Eylem adresi bir nesne varsayımıdır.",
              "", "## Dallar", "",
              "| Dal | Taslak konum | Etkin | Kaynak hedef | Taslak bağ | Kapsam dışı etkin |",
              "|---|---:|---:|---:|---:|---:|"]
    for b,v in s["branches"].items():
        lines.append(f"| {b} | {v['total']} | {v['active']} | {v['source']} | {v['structure']} | {v['outside']} |")
    lines += ["","K04.3 ve K04.1 aynı konumlarda çalışabilir. K04.2 dış hâlsiz iyelikli başı arar. "
              "Bir öbeğin nesne olması tek başına belirtme eki kanıtı sayılmaz.",
              "", "## 17 konum", "",
              "| Adres | Yazım | P455 | Taslak | Öneri | Eylem | Hedef / eylem yolu | Çift | Taslak bağ |",
              "|---|---|---|---|---|---|---:|---|---|"]
    for r in rows:
        v = r["scores"]["ortak"]
        name = (r["proposed_action"] or {}).get("raw","—")
        subset = "öneri" if r["subset"]=="oneri" else "erteleme"
        lines.append(f"| {r['position']} | {r['raw']} | {subset} | {labels[r['group']]} | {labels[r['predicted']]} | "
                     f"{name} | {v['n']} / {v['actions']} | {mark(v['pair'])} | {mark(v['structure'])} |")
    lines += ["","## Ayrı denetimler","",
              f"- Kaynak çiftinde kazanılan adresler {places(c['changes']['pair']['gained'])}. Kaybedilen adresler {places(s['lost'])}.",
              f"- Sol dayanağın tam anahtarı {count(r['left_ok'] for r in rows)}. Eylem adının başı "
              f"{count(r['scores']['ortak']['head'] for r in rows)}. Önceki incelemelerdeki hedef önerisi "
              f"{count(r['scores']['ortak']['earlier'] for r in rows)}.",
              f"- Birden fazla eylem yolu olan {joint['action_multiple']} konum var. Hedefin tek kalması eylemin kökünü kesinleştirmez.",
              f"- P455’ten {s['p455_pairs']}/10 kaynak çifti ve {5-len(ctrl['lost_single'])}/5 eski tek hedef korundu. "
              f"Yitirilen çiftler {places(ctrl['lost'])}. Tekliğini yitiren hedefler {places(ctrl['lost_single'])}.",
              f"- P455’in ayrı iki konumunda {sum(v['proposal'] for v in ctrl['separate'].values())} nesne önerisi var. "
              f"Baş uyumu {count(v['head_ok'] for v in ctrl['separate'].values())}. İki sol farkta doğrudan uyum "
              f"{count(v['direct'] for v in ctrl['left'].values())}, alternatif uyum {count(v['possible'] for v in ctrl['left'].values())}.",
              f"- P454’ün 36 eşleşmesi, 27 tek önerisi ve bir ertelemesi kayıt üzerinden denetlendi. "
              f"49 kontrol ve iki ek konumda {sum(v['proposal'] for v in ctrl['controls'].values())} öneri var.",
              f"- {s['source_kept']}/17 kaynak yolu korundu. {s['traces']} sözcük izinde hedef ve P455 kontrolleri dışında "
              f"{s['extra']} öneri puanlanmadı. {len(result['checks'])} yapay sınama geçti.",
              "", "Aynı TRAIN belgesindeki geliştirme kayıtlarıdır. Bağımsız değerlendirme yapılmadı. "
              "P21 ve eğitim etiketleri korundu. Eğitim, kalibrasyon ve kapalı TEST yok.",
              "", "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
