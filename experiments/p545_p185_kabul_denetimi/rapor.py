from .incele import STAGES,DIFF
from .hazirla import PANELS


def escape(x):
    return str(x).replace("|","&#124;").replace("\n"," ").replace("\r"," ")


def report(r):
    counts=r["counts"]
    issues=r["targets"]
    absent=sum(t["status"]=="absent" for t in issues)
    reachable=sum(t["status"]=="choice" for t in issues)
    lines=["# P545 · P185’in yeni kabulleri","",
           f"31 uyuşmazlığın {absent} tanesinde tam aramada kanonik referans yolu yok. "
           f"{reachable} konumda kodlanabilir referans yolu sunulmuş ve A3 başka bir anahtar seçmiş. "
           f"Kalan {len(issues)-absent-reachable} konum arama veya fiziksel yol açısından ayrıca incelenmeli.",
           "P185’in 388 DEV ve 96 web kazanımı kayıtlı kanonik anahtar ve kimlik dizileriyle yeniden üretildi. "
           "P21 aynı konumlarda BPE’ye döndü. Model, kapı veya eşik değişikliği uygulanmadı.","",
           "| Panel | Uyuşmazlık | A1 yolu yok | Başka aday seçildi | Diğer | Kök eşleşti | Uyuşmazlıklarda A3 seçimi değişti | Korunan |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in PANELS:
        c=counts[k]
        a=c["classified"].get("absent",0)
        b=c["classified"].get("choice",0)
        lines.append(f"| {k} | {c['n']} | {a} | {b} | {c['n']-a-b} | {c['root_matches']} | "
                     f"{c['mismatch_choice_changes']} | {c['protected']} |")
    lines+=["","DEV ölçüsünde kaynakla kanonik tam yol uyumu, P225’te buna ek olarak fiziksel kimlik dizisi aranır. "
            "DEV kök karşılaştırması kök ve başlangıç türünü, web ölçümü ayrıca fiziksel kök kimliğini kapsar. "
            "P21 ve P185 aynı yolu seçmişse kabul farkı A2 kararında görülür. A1’de bulunmayan yol A3 hatası olarak sayılmaz.","",
            "## Kabul gerekçeleri","",
            "| Panel | P185 kabul gerekçesi | Kaynakla uyuşmayan | Referansı A1’de yok | Diğer aday seçildi | Korunan |",
            "|---|---|---:|---:|---:|---:|"]
    for g in r["groups"]:
        if g["feature"]=="P185_reason":
            lines.append(f"| {g['panel']} | {escape(g['value'])} | {g['mismatches']} | {g['absent']} | "
                         f"{g['reachable']} | {g['controls']} |")
    lines+=["","Bu sayılar yalnız P21’in reddettiği ve P185’in açtığı seçilmiş örneklere aittir. "
            "Kanalın genel hata oranını vermez. Aynı sözcüğün farklı konumları ayrı sayıldı.",""]
    for panel in PANELS:
        lines.extend([f"## {panel} uyuşmazlıkları","",
             "| Sözcük | Cümle ve aralık | Durum | İlk ayrım | Referans sırası / aday | P185 puan farkı |",
             "|---|---|---|---|---:|---:|"])
        for row in issues:
            if row["panel"]!=panel:
                continue
            rank=row["gold_rank"] or "—"
            gap="—" if row["gold_score_gap"] is None else f"{row['gold_score_gap']:.5f}".replace(".",",")
            lines.append(f"| {escape(row['raw'])} | {row['sentence']} [{row['start']}, {row['end']}) | "
                         f"{STAGES[row['status']]} | {DIFF[row['detail']]} | {rank} / {row['candidate_count']} | {gap} |")
        lines.append("")
    lines+=["Yol yoksa ilk ayrım en uzun ortak kanonik öneke göre gösterilir. Referans sunulmuşsa seçilen yolla karşılaştırılır. "
            "Puan farkı, kazananın A3 puanından referansın puanı çıkarılarak hesaplanır. Etiketler değiştirilmedi. "
            "DEV ve P225 daha önce görülmüş geliştirme panelleridir. Bağımsız başarım ölçümü yok.","",
            " · ".join(f"[{title}]({path})" for title,path in (
             ("31 bağlam ve yollar","uyusmazlik_31.tsv"),("A1 eksikleri","aday_eksikleri.tsv"),
             ("Diğer engeller","diger_engeller.tsv"),("484 koruma","koruma_484.tsv"),
             ("Kanal ve rakip grupları","gruplar.tsv"),("P185 adayları","p185.json"),
             ("P21 kararları","p21.json"),("Sonuç verisi","sonuclar.json"),("Makbuz","receipt.json")))]
    return "\n".join(lines)+"\n"
