import json


def path(key):
    root, pos, events, _ = json.loads(key)
    return " + ".join([f"{root}/{pos}"] + [name for name, _ in events])


def number(value):
    return "—" if value is None else f"{value:.5f}".replace(".", ",")


def render(result, rows):
    control = "korundu" if result["control_preserved"] else "korunamadı"
    lines = ["# P239 · Geniş zaman ikilemelerinde beş TRAIN düzeltmesi", "",
             f"İki hedefte A3 beklenen fiil yolunu **{result['targets_selected']}/2** kez seçti. "
             f"A2 aynı fiziksel ID dizisini **{result['targets_accepted']}/2** kez yayımladı. "
             f"“Ortaya çıkar çıkmaz”daki P185 kabulü {control}.", "",
             f"A2 uyumu {result['fit_docs']} CALIB belgesinde öğrenildi. Eşik ayrı {result['cut_docs']} "
             f"belgede belirlendi. Eşik değeri {number(result['threshold'])}.", "",
             "| TRAIN bağlamı | Beklenen fiil ID’leri | P185 çıkışı | P239 A3 önerisi ve ID’leri | P239 A2 puanı | P239 çıkışı ve yayımlanan ID’ler |",
             "|---|---|---|---|---:|---|"]
    for r in rows:
        a, b = r["P185"], r["P239"]
        lines.append(f"| {r['phrase']} · {r['sid']} | {r['ids']} | {a['route']} {a['emitted']} | "
                     f"{path(b['key'])} {b['ids']} | {number(b['admission'].get('risk_score'))} | "
                     f"{b['route']} {b['emitted']} |")
    lines += ["", "## A3 puan farkı", "",
              "Değerler fiil adayının puanından yalın isim adayının puanı çıkarılarak hesaplandı.", "",
              "| TRAIN bağlamı | P185 yerel → P239 | P185 bağlam → P239 | P185 toplam → P239 |",
              "|---|---:|---:|---:|"]
    for r in rows:
        pairs = []
        for arm in ("P185", "P239"):
            ranked = {v["key"]: v for v in r[arm]["ranking"]}
            pairs.append([ranked[r["gold"]][k] - ranked[r["noun"]][k] for k in ("local", "context", "total")])
        cells = [f"{number(a)} → {number(b)}" for a, b in zip(*pairs)]
        lines.append("| " + " | ".join([r["phrase"], *cells]) + " |")
    lines += ["", "Beş düzeltme dört TRAIN belgesindedir. İki ana hedef bu beş satırın içindedir. "
              "“Ortaya çıkar çıkmaz” özgün fiil etiketiyle eğitimde kalan kontroldür. "
              "Ölçüm etiket düzeltmesine uyumu ve bu kontroldeki gerilemeyi gösterir. "
              "Yeni belgelerde genelleme ayrıca ölçülmelidir.", "",
              "Koşu klasöründe `label-edits.json` beş değişikliği, `decisions.json` iki modelin aday puanlarını ve "
              "kabul gerekçelerini, `gate.json` A2’nin bağlı olduğu A3 kimliğini ve kalibrasyon belgelerini içerir."]
    return "\n".join(lines) + "\n"
