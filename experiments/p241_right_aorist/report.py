from .pilot import CONTROLS, TARGETS


def render(result, rows):
    def score(value):
        return "—" if value is None else f"{value:.6f}".replace(".", ",")

    lines = ["# P241 · Kabul edilen sağ fiilin A2’ye katkısı", "",
             f"Üç hedefte doğru tam yola açılan yeni kabul **{result['targets_opened_correct']}/3**. "
             f"Kalan 41 çiftte aynı rota ve aynı fiziksel ID **{result['other_retained']}/41**.",
             f"Sabit A2 eşiği {score(result['threshold'])}. Öğrenilen logit katsayısı {score(result['weight'])}.", "",
             "| Hedef | Sağ yol kabulü kanıtı | P240 → P241 sol puanı | Sol rota | Yayımlanan ID’ler |",
             "|---|---|---|---|---|"]
    labels = ("yer yemez", "oraya gelir gelmez", "kendime gelir gelmez")
    by_id = {r["sid"]:r for r in rows}
    for sid, label in zip(TARGETS, labels):
        r = by_id[sid]
        old, new = r["left"]["before"], r["left"]["after"]
        proof = "var" if r["evidence"] else "yok"
        lines.append(f"| {label} | {proof} | {score(old['score'])} → {score(new['score'])} | "
                     f"{old['route']} → {new['route']} | {new['emitted']} |")
    lines += ["", "“Yer” için değerlendirme, cümledeki fiil okumasını kullanır. Özgün TRAIN etiketi isimdir. "
              "İki “gelir” hedefinde kaynak tam yolu ile bağlam okuması uyuşur.", "",
              "## Kontroller", "",
              "| Aile | İki sözcükte de aynı rota ve ID | Sağ fiil kanıtı | Sol puanı değişen |",
              "|---|---:|---:|---:|"]
    for name in CONTROLS:
        c = result["controls"][name]
        lines.append(f"| {name} | {c['retained']}/{c['total']} | {c['marked']} | {c['score_changed']} |")
    for sid, label in (("1.3.255","ortaya çıkar çıkmaz"), ("1.15.538","arkasını döner dönmez")):
        row = by_id[sid]
        verdict = "korundu" if row["retained"] else "değişti"
        lines.append(f"\n“{label}” için P240 çıktısı {verdict}.")
    changed = [r for r in rows if r["sid"] not in TARGETS and not r["retained"]]
    if changed:
        lines += ["", "Hedef dışındaki fiziksel değişiklikler"]
        for r in changed:
            lines.append(f"- {r['sid']} · {r['pair']} · {r['usage']} · "
                         f"{r['left']['before']['emitted']} → {r['left']['after']['emitted']}")
    lines += ["", "## Kalibrasyon desteği", "",
              "| CALIB | Taranan belge | Kanıtlı konum / belge | Referansı çözülen | Doğru yol | Yeni doğru / yanlış / belirsiz kabul | Kapanan |",
              "|---|---:|---|---:|---:|---|---:|"]
    for key, label in (("fit","Katsayı öğrenimi"), ("hold","Ayrı eşik belgeleri")):
        v = result["folds"][key]
        lines.append(f"| {label} | {v['documents']} | {v['active']} / {v['active_docs']} | {v['resolved']} | "
                     f"{v['positive']} | {v['opens_correct']} / {v['opens_wrong']} / {v['opens_unknown']} | {v['closed']} |")
    if not result["folds"]["hold"]["active"]:
        lines += ["", "Ayrı eşik belgelerinde sağ fiil kanıtını tetikleyen konum çıkmadı. "
                  "Bu belgeler özelliğin bağımsız isabetini ölçmeye yetmiyor."]
    lines += ["", "44 konum daha önce incelenmiş geliştirme ve regresyon örnekleridir. "
              "“İster istemez”de korunma, iki sözcüğün mevcut ID’lerinin korunması anlamına gelir. "
              "Yapının zamansal işlevini doğrulamaz.",
              "", "Tam yolları, kanıtı ve iki sözcüğün puanlarını koşudaki `decisions.json` dosyası gösterir. "
              "`calibration.json` katsayıyı besleyen etiketleri ve ayrı belgelerin sonuçlarını içerir.", ""]
    return "\n".join(lines)
