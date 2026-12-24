"""Kaynak başarımı, sözcük okuması ve öbek görevini üç ayrı düzeyde göster."""
from .hazirla import FILES
from .kural import PLACE,FREQ,path

def n(value):
    return f"{value:,}".replace(",",".")

def show(key):
    p=path(key)
    return " + ".join((p.root,p.pos,*p.tags))+" → "+p.end

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    stats=c["states"]
    by={(r["phrase"],r["dataset"]):r for r in ev["comparisons"]}
    a,b=by[PLACE,"all"],by[FREQ,"all"]
    lines=["# P569 · Kaynak etiketleri ve öbeklerin dilbilgisel görevi","",
        f"**{n(c['correct'])}/22.021 doğru kabul ve {c['blocked']}/27 engelleme aynı kimliklerle korundu.** "
        f"P568’deki {n(c['all'])} konum yeniden karşılaştırıldı.",
        f"Bağlam kanıtı bulunan öbekler “yer alan” için {a['supported']}/{a['phrases']}, "
        f"“sık sık” için {b['supported']}/{b['phrases']}. Öbeklerin toplamı 10, sözcük konumlarının toplamı 15.",
        f"Kaynakta ad olarak işaretlenip sıfat-fiil açısından incelenecek {len(ev['candidates'])} konum var.",
        "","## Kaynakla uyum","",
        "| Öbek | Küme | Konum | Doğru kabul | Yanlış kabul | BPE | İki aday doğrulandı |",
        "|---|---|---:|---:|---:|---:|---:|"]
    for r in ev["comparisons"]:
        lines.append(f"| {r['phrase']} | {r['dataset'].replace('all','Toplam')} | {r['positions']} | "
                     f"{r['correct']} | {r['wrong']} | {r['bpe']} | {r['both_verified']} |")
    lines+=["","## İki adayın ayrı karşılaştırması","",
        "Kaynak sütunu, aday anahtarının ve kaynakta varsa fiziksel kimliklerin uyuştuğu konumları gösterir. "
        "Çıktı sütunu, kayıtlı çıktının o adayı gerçekten kullandığı konumları sayar. BPE iki adaya da yazılmaz.",
        "","| Öbek | Küme | 1. okuma | Kaynak | Çıktı | 2. okuma | Kaynak | Çıktı |",
        "|---|---|---|---:|---:|---|---:|---:|"]
    for r in ev["comparisons"]:
        x,y=("alan · ad","al + an · sıfat-fiil") if r["phrase"]==PLACE else ("sık · sıfat","sık · zarf")
        lines.append(f"| {r['phrase']} | {r['dataset'].replace('all','Toplam')} | {x} | "
                     f"{r['lexical_source']} | {r['lexical_output']} | {y} | {r['contextual_source']} | "
                     f"{r['contextual_output']} |")
    lines+=["","## Bağlam kanıtı","",
        "“Yer alan” için önceki bulunma hâli ve sağdaki ad başı birlikte aranır. "
        "“Sık sık” için ikilemenin hangi eyleme sıklık anlamı kattığı araştırılır. "
        "Her ikileme iki sözcükten oluşur ve bir kez sayılır.",
        "","| Öbek | Kayıt | Kaynak yolu | Sol kanıt | Bağlandığı sözcük | Bağ | Öbek görevi |",
        "|---|---|---|---|---|---|---|"]
    for row in ev["review"]:
        src=" / ".join(show(x) for x in dict.fromkeys(row["source_keys"]))
        tag=" (ek kontrol)" if row["scope"]=="ek kontrol" else ""
        lines.append(f"| {row['phrase']} | {row['phrase_id']}{tag} | {src} | {row['locative'] or '—'} | "
                     f"{row['head'] or '—'} | {row['link']} | {row['role']} |")
    lines+=["","Öbek görevi bağlama dayalı bir inceleme önerisidir. Bir öbeğin zarf işlevi, her parçasının "
        "sözlük türünün zarf olmasını zorunlu kılmaz. Ad ve sıfat-fiil arasındaki fark gözden geçirme gerekçesidir. "
        "Etiketler düzeltilmedi. Adayları karşılaştırmak yeni doğru kabul üretmez."]
    if ev["candidates"]:
        lines+=["","### Ad okuması yeniden incelenebilecek konumlar",""]
        lines.extend("- "+x for x in ev["candidates"])
    if ev["extra_probes"]:
        lines+=["",f"Belirlenen 15 konumun dışında {len(ev['extra_probes'])} yüzey eşleşmesi sayımlara alınmadı."]
    lines+=["","## Tam veri ve korumalar","",
        f"- {n(stats['correct'])} doğru, {n(stats['wrong'])} yanlış, {n(stats['unknown'])} belirsiz kabul, "
        f"{n(stats['bpe'])} BPE ve {n(stats['split'])} bölünmüş konum.",
        f"- P185’e göre {c['older']} eski ve {c['newer']} yeni yanlış engelleme. "
        f"{c['gained']}/46 kazanım ve {c['restored']}/42 geri alınan doğru korundu.",
        f"- {c['historical']}/489 tarihsel öneri doğrulandı. {c['original']} doğru kabul ve "
        f"{c['additional']} ek BPE kararı var. {c['panel']} panel çıktısı P568 ile aynı.",
        "","DEV ve P225 geliştirme verisidir. Bu değerlendirme bağımsız insan incelemesi değildir. "
        "Eğitim, yeniden kalibrasyon, kapalı TEST erişimi ve üretim değişikliği yapılmadı.",
        "","## Dosyalar",""]
    lines.extend(f"- [{f}]({f})" for f in (*FILES,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
