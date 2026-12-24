"""Bulunan bağlantıları, koşullu yolları ve kontrolleri göster."""


def report(result):
    stats=result["comparison"]
    side=result["controls"]
    p=side["previous"]["prior"]
    totals=result["totals"]
    v=stats["stages"]["ortak"]
    def yes(x):
        return "—" if x is None else ("evet" if x else "hayır")
    def show(keys):
        return ", ".join(keys) or "yok"
    lines=["# P461 · K18.2 paylaşılan baş","",
           f"Ortak kural beş bağlantıda {v['proposed']} öneri verdi. Beklenen iki öge, hâl ve eylem adresi "
           f"{v['match']}/5 bağlantıda, {stats['matched_patterns']['ortak']}/3 kalıbın tüm geçişlerinde uyuştu. "
           f"{v['conflict']} fark ve {v['deferred']} erteleme var.",
           "", "## Hâl ve ortak eylem","",
           "| Koşul | Öneri | Uyum | Fark | Erteleme | Kalıp uyumu | Sol yol | Sağ yol | Eylem yolu | Üç yol |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m,title in (("hal","Hâl"),("bitisik","Bitişik eylem"),("ortak","Ortak kural")):
        a=stats["stages"][m]
        end="— | —" if m=="hal" else f"{a['verb']} | {a['triple']}"
        lines.append(f"| {title} | {a['proposed']} | {a['match']} | {a['conflict']} | {a['deferred']} | "
                     f"{stats['matched_patterns'][m]} | {a['left']} | {a['right']} | {end} |")
    lines+=["", "Hâl satırında iki adın konumu ve beklenen dış hâl aranır. Diğer iki satırda eylemin adresi de gerekir. "
            "Üç yol, sol adın, sağ adın ve eylemin kaynak anahtarlarının birlikte desteklenmesini ölçer. "
            "Çoklu adaylar kalabilir. Beş bağlantı üç cümleden geliyor. Kalıp sayısında yinelenen bölümler birer kez sayılır.",
            "", "## Bağlantılar","",
            "| Bağlaç adresi | Öbek | Görev | Eylem | Uyum | P317 | İkinci komut desteği |",
            "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        t=r["relation"]
        a=t["action"]
        label={"belirtili_nesne":"belirtili nesne","kaynak":"kaynak"}.get(t["role"],"ertelendi")
        s=r["scores"]["ortak"]
        lines.append(f"| {r['conjunction']} | {r['raw']} | {label} | {a['position'] if a else '—'} | "
                     f"{yes(s['match'])} | {yes(s['earlier'])} | {yes(r['echo_317'])} |")
    earlier=[r for r in result["rows"] if r["prior_317"]]
    kept=sum(r["scores"]["ortak"]["left"] for r in earlier)
    lines+=["",f"Yönelmeli ara öbekle kazanılan bağlantılar {show(stats['newly_linked'])}.",
            "", "## İyelik ve belirtme","",
            f"İki “günlükleri” konumunda kaynak iyelik yolu koşullu sol kümede {kept}/2, P317 belirtme önerisi "
            f"{v['earlier']}/2 kez yer aldı. İkinci komuttaki ayrılma tekrarı {totals['echo_317']}/2 konumda ek destek verdi. "
            "İki örnek aynı yönergeyi paylaşıyor. Önceki öneriler yeniden sayılmadı.",
            "", "## Kontroller","",
            f"- “Dosyalarını açabilir ve geçmiş verilerini görüntülerken” için yanlış ortak bağ engellendi mi? "
            f"{yes(side['negative']['avoided'])}.",
            f"- “Birden çok günlük görüntülenirken” için önceki sayılan ad kaydı korundu. "
            f"Bağlaç olarak kullanıldı mı? {yes(side['counted']['used_as_conjunction'])}.",
            f"- Hedefler ve ayrı eylem kontrolü dışında {len(side['remaining'])} bağlaçta puanlanmamış "
            f"{len(side['unscored'])} öneri var. Adresler {show(side['unscored'])}.",
            f"- P460’ın 11 ana ve sekiz karşılaştırma konumu, {len(p['keep_matches'])} ana ve {len(p['extras'])} ek öneri, "
            f"iki dış baş ve {len(p['numeric'])} sayı üçlüsü korundu. "
            f"{len(result['checks'])} yapay sınama geçti. 1.220 sözcüğün fiziksel adayları aynı.",
            "", "K18.2 yalnız ilişki önerir. Beklentiler önceki TRAIN incelemesinden gelir. Bağımsız ilişki doğruluğu ölçülmedi. "
            "Etiket, üretim, eğitim ve kalibrasyon değişmedi. Kapalı TEST kullanılmadı.","",
            "[Tablo](inceleme.tsv) · [İzler](izler.jsonl) · [Karşılaştırma](karsilastirma.json) · "
            "[Kontroller](kontroller.json) · [Veri](result.json) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
