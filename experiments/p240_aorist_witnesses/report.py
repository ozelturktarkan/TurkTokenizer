from experiments.p239_aorist_labels.report import number, path
from .material import CONTROL, TARGETS


def render(result, rows):
    order = [*TARGETS, CONTROL]
    order.extend(r["sid"] for r in rows if r["sid"] not in order)
    by_id = {r["sid"]: r for r in rows}
    preserved = "korundu" if result["control_preserved"] else "korunamadı"
    lines = ["# P240 · Yer yemez ve döner dönmez", "",
             f"İki hedefte A3 doğru tam yolu {result['targets_selected']}/2 kez seçti. "
             f"Yeni A2 beklenen ID’leri {result['targets_accepted']}/2 kez yayımladı. "
             f"“Ortaya çıkar çıkmaz”daki P185 ve P239 kabulü aynı ID’lerle {preserved}.", "",
             f"P239’un altı konumdaki dört doğru kabulünün {result['earlier_accepts_kept']}/4’ü korundu. "
             f"A2 eşiği P239’da {number(result['previous_threshold'])}, P240’ta {number(result['threshold'])}. "
             f"A2 ağırlıkları {result['fit_documents']} CALIB belgesinde öğrenildi. "
             f"Eşik ayrı {result['threshold_documents']} belgede seçildi.", "",
             "| TRAIN bağlamı | Beklenen ID’ler | P239 A2 puanı ve çıkışı | P240 A3 önerisi | P240 A2 puanı | P240 çıkışı ve yayımlanan ID’ler |",
             "|---|---|---|---|---:|---|"]
    for sid in order:
        c = by_id[sid]
        a, b = c["P239"], c["P240"]
        lines.append(f"| {c['phrase']} · {sid} | {c['ids']} | {number(a['admission']['risk_score'])} · "
                     f"{a['route']} {a['emitted']} | {path(b['key'])} {b['ids']} | "
                     f"{number(b['admission']['risk_score'])} | {b['route']} {b['emitted']} |")
    lines += ["", "## A2’nin kullandığı TRAIN sıklıkları", "",
              "| Yazım | P239 fiil yolu / tüm yazımlar | P240 fiil yolu / tüm yazımlar |",
              "|---|---:|---:|"]
    for raw, before in (("yer", "1/229"), ("döner", "1/9")):
        f = result["frequencies"][raw]
        lines.append(f"| {raw} | {before} | {f['full_path']}/{f['surface_total']} |")
    lines += ["", "İki hedef P239’un beş eğitim düzeltmesi arasındadır. Üç ek yer etiketi ve iki dış döner "
              "tanığı P240’ta birlikte kullanıldı. Bu panel ek tanıkların birlikte etkisini mevcut TRAIN "
              "cümlelerinde ölçer. Koşu klasöründe etiketler `label-edits.json`, dış tanıklar `witnesses.json`, "
              "sıralamalar ve kapı gerekçeleri `decisions.json` dosyasındadır."]
    return "\n".join(lines) + "\n"
