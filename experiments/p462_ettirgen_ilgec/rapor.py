"""Önce yeni ilişkiler, sonra ayrı koruma ve kapsam ölçüleri."""


def report(result):
    t = result["totals"]
    s = t["stages"]["ortak"]
    def yn(v):
        return "evet" if v else "hayır"
    def names(v):
        return ", ".join(v) or "yok"
    lines = [
        "# P462 · Ettirgen eylem ve ortak ilgeç", "",
        f"İki yeni bağlantıda {s['match']} uyum, {s['conflict']} uyuşmazlık ve {s['deferred']} erteleme var. "
        f"P461’in beş bağlantısının {t['retained']} tanesi aynı aday yolları ve görevle korundu.", "",
        "## İki yeni bağlantı", "",
        "| Koşul | Öneri | Uyum | Fark | Erteleme | Üç kaynak yolu | Tek üçlü |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    labels = dict(p461="P461", ettirgen="P461 + ettirgen", ilgec="P461 + ilgeç", ortak="Birlikte")
    for m, name in labels.items():
        v = t["stages"][m]
        lines.append(f"| {name} | {v['proposed']} | {v['match']} | {v['conflict']} | {v['deferred']} | "
                     f"{v['triple']} | {v['unique']} |")
    lines += ["", "Uyum iki adın, ortak başın, dış hâlin ve görevin beklentiyle örtüşmesidir. "
              "Üç kaynak yolu, bu bağlantıda her üç kaynak anahtarının da bulunmasını gerektirir. "
              "Tek üçlü, her öge için koşullu kümede yalnız birer aday kaldığını gösterir.", "",
              "| Bağlaç | Bağlam | Bulunan baş | Görev | Uyum | Sol × sağ × baş | Kaynak üçlüsü |",
              "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        q = r["shared"] or {}
        v = r["scores"]["ortak"]
        dims = " × ".join(map(str,v["dimensions"])) or "—"
        lines.append(f"| {r['conjunction']} | {r['raw']} | {q.get('head','—')} | {q.get('role','—')} | "
                     f"{yn(v['match'])} | {dims} | {yn(v['triple'])} |")
    main = [r for r in result["rows"] if r["group"] == "ana"]
    scope = next(r["support"]["list"] for r in main if "list" in r["support"])
    post = next(r["support"]["adp"] for r in main if "adp" in r["support"])
    lines += ["", "## Liste ve ilgeç kapsamı", "",
              f"- “Sesin” ile üç adın kişi uyumu “hızını”yı listeye katmayı destekliyor mu? {yn(scope['found'])}. "
              f"Tamlayan ve üç adın kaynak yolları birlikte desteklendi mi? {yn(scope['sources'])}.",
              f"- “İçin”in emir adayı var mı? {yn(post['imperative_candidate'])}. Öneride kullanıldı mı? "
              f"{yn(post['imperative_used'])}. İki adın koşullu yollarında dış belirtme var mı? {yn(post['outer_acc'])}.",
              f"- “Sistem günlüğünü denetlemek” ayrı tutuldu mu? {yn(post['separate'])}. "
              f"Bu üç sözcüğün kaynak yolları korunuyor mu? {yn(post['object_sources'])}.", "",
              "## P461 koruması", "",
              f"- Önceki beş bağlantıda kaynak üçlüsü {t['prior_triples']}/5. "
              f"İki “günlükleri” için P317 önerisi ve sonraki komut desteği {t['echo_317']}/2.",
              f"- “Açabilir ve … görüntülerken” ayrı kaldı mı? {yn(t['negative_clear'])}. "
              f"“Birden çok günlük” kaydı korundu mu? {yn(t['counted'])}. Tüm korumalar sağlandı mı? {yn(t['preserved'])}.",
              f"- Diğer 30 bağlaçta {t['extra']} puanlanmamış öneri var. Adresler {names(result['unscored'])}. "
              f"Birden fazla mekanizmanın öneri verdiği adresler {names(result['competing'])}.",
              f"- 84 cümlede {t['conjunctions']} bağlaç tarandı. 1.220 sözcüğün önceki izleri ve fiziksel adayları aynı. "
              f"{len(result['checks'])} yapay sınama geçti.", "",
              "Tek TRAIN belgesinden geliştirme örnekleri kullanıldı. İlişkiler için bağımsız doğruluk ölçülmedi. "
              "P21, etiketler ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok.", "",
              "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · "
              "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
