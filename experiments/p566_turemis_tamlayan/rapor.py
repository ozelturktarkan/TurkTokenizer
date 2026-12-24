"""İzleri kapanmış koşunun sonuçlarını ve koruma kayıplarını birlikte göster."""
from .hazirla import ARMS,FILES

def n(x):
    return f"{x:,}".replace(",",".")

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    t=ev["target"]
    s=c["all"]["p566"]
    b=c["all"]["p565"]
    p=c["panel"]["p566"]
    fixed=t["p566_state"]=="bpe" and t["p566_ids"]==t["P185_ids"]
    history=(c["original"]["p566"]["accepted"]==484 and
             c["additional"]["p566"]["same"]==c["additional"]["p566"]["bpe"]==5
             and p["proposal"]==489)
    kept=(s["retained"]==22021 and s["blocked_kept"]==17 and history)
    msg="P185’in BPE yoluna döndü" if fixed else "yanlış kabul sürüyor"
    conclusion="Hedef ve korumalar sağlandı." if fixed and kept else "Hedef veya korumalarda açık var."
    lines=["# P566 · Türemiş tamlayan ve eylem adı","",
        f"**{t['raw']}** için {msg}. {conclusion}",
        f"Aynı kimliklerle {n(s['retained'])}/22.021 doğru ve {s['blocked_kept']}/17 engelleme korundu. "
        f"Panelde {p['proposal']}/489 tarihsel öneri doğrulandı, {p['accepted']} tanesi doğru kabul edildi.",
        f"P565’e göre {s['fixed']} yanlış kabul BPE’ye döndü. "
        f"{s['lost']} doğru kaybedildi, {s['new_wrong']} yeni yanlış kabul oluştu.",
        "","## Tek adayın bulunduğu örnek","",
        f"“{t['context']}”","",
        f"Sol komşu “{t['left']}”, gözlenen bağımsız ad “{t['stem']}”. "
        f"Eksiz ad sayısı {t['noun_count']}, bu yazımda seçili eylem adı yolunun sayısı {t['observed']}. "
        f"Kuralın gerekçesi “{t['reason']}”.",
        "","P21 aramasında “yarışma” ad köklü kaynak yolu yok. "
        "BPE’ye dönüş yanlış kabulü önleyebilir. Doğru bir morfolojik çözüm üretmez.",
        "","## P565 ile aynı konumlardaki değişimler","",
        "| Grup | Konum | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Aynı karar ve kimlikler | Doğru kaybı |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for group,title in (("dative","3. tekil iyelik ve yönelme"),("other_third","Diğer 3. tekil iyelik"),
            ("other","Diğer eylem adları"),("controls","Son iki grubun toplamı"),
            ("vn","Tüm eylem adları"),("outside","752 dışında"),("all","Tümü"),("changed","Değişenler")):
        v=c[group]["p566"]
        lines.append("| "+title+" | "+" | ".join(n(v[k]) for k in
                     ("n","correct","wrong","unknown","bpe","split","same","lost"))+" |")
    lines+=["",f"Toplam doğru farkı {s['correct']-b['correct']:+d}, yanlış farkı {s['wrong']-b['wrong']:+d}, "
            f"BPE farkı {s['bpe']-b['bpe']:+d}.",
            f"22.021 doğru içinde {s['gained_kept']}/46 kazanım ve "
            f"{c['restored']['p566']['retained']}/42 geri alınan doğru aynı kimlikleri korudu.",
            "","## 515 konumluk panel","",
            "Tarihsel eşleşme, P546 önerisinin aday anahtarı ve kimliklerinin arşivde doğrulanmasıdır. "
            "Kabul sütunu yalnız hedef kimlikleriyle üretilen doğru çıktıları sayar.",
            "","| Grup | Hedef | Doğru kabul | Yanlış kabul | BPE | P565 ile aynı |",
            "|---|---:|---:|---:|---:|---:|"]
    for key,name in (("original","İlk 484"),("additional","Ek beş"),("open","Kalan 26")):
        m=c[key]["p566"]
        lines.append(f"| {name} | {m['target']} | {m['accepted'] if m['target'] else '—'} | "
                     f"{m['wrong']} | {m['bpe']} | {m['same']} |")
    lines+=["","## Veri kümeleri ve ölçüm düzeyleri","",
            "| Kapsam | Sistem | Konum | Etiketli | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneriye ret | Kabul uyumu |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key,name in (("DEV_full","DEV tam"),("P225_full","Web tam"),("P225_root","Web kök")):
        for arm in ARMS:
            v=ev["levels"][key][arm]
            nums=" | ".join(n(v[j]) for j in ("n","judged","correct","wrong","unknown","bpe","split"))
            ret="—" if v["correct_rejected"] is None else n(v["correct_rejected"])
            rate="—" if v["agreement"] is None else ("%"+f"{100*v['agreement']:.3f}".replace(".",","))
            lines.append(f"| {name} | {arm.upper()} | {nums} | {ret} | {rate} |")
    lines+=["","Kabul uyumunun paydası doğru ve yanlış kabul toplamıdır. Webde kök ve tam yol ölçümleri örtüşür. "
            "DEV ve P225 geliştirme verisidir. Bağımsız test, eğitim, eşik değişikliği veya üretime aktarım yapılmadı.",
            "","## Kayıtlar",""]
    lines.extend(f"- [{f}]({f})" for f in (*FILES,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
