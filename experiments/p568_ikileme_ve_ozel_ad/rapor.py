"""P566 ve P567 sonuçlarıyla karşılaştırma ve ayrı etiket incelemesi."""
from .hazirla import ARMS,FILES
from .kural import path

def n(x):
    return f"{x:,}".replace(",",".")

def show(keys):
    out=[]
    for key in keys:
        p=path(key)
        out.append(" + ".join((p.root,p.pos,*p.tags))+" → "+p.end)
    return ", ".join(out) or "—"

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    s=c["all"]["p568"]
    restored=c["kayıp"]["p568"]["retained"]
    kept=c["engel"]["p568"]["same567"]
    checks=c["kontrol"]["p568"]["same567"]
    p=c["panel"]["p568"]
    conflict=c["conflicts"]["p568"]["n"]
    lines=["# P568 · İkilemeler ve özel adlar","",
        f"**{restored}/9 doğru geri alındı. P567’nin {kept}/10 yeni engellemesi korundu.** "
        f"{s['reopened']} eski yanlış yeniden kabul edildi. {checks}/8 kontrol aynı kaldı.",
        f"P566’nın {n(s['retained'])}/22.021 doğrusu ve {s['blocked_kept']}/17 engellemesi aynı kimliklerle duruyor. "
        f"P567’nin {n(c['current']['p568']['same567'])}/22.012 doğrusu korundu.",
        f"Panelde {p['proposal']}/489 tarihsel öneri doğrulandı. {p['accepted']} doğru kabul var.",
        "","## 27 konum","",
        "| Grup | Konum | Doğru | Yanlış | BPE | P566 ile aynı | P567 ile aynı |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k,title in (("kayıp","Kayıplar"),("engel","Engellemeler"),("kontrol","Ek kontroller"),("focus","Toplam")):
        z=c[k]["p568"]
        lines.append("| "+title+" | "+" | ".join(str(z[x]) for x in
            ("n","correct","wrong","bpe","same","same567"))+" |")
    lines+=["",f"Diğer 28.423 konumun {n(c['outside']['p568']['same567'])} tanesinde çıktı aynı kaldı. "
            f"P566’nın {s['gained_kept']}/46 kazanımı ve {c['restored']['p568']['retained']}/42 geri alınan doğrusu korundu.",
            f"515 panel adresinin {p['same567']} tanesi P567 ile aynı. "
            f"İlk 484 konumda {c['original']['p568']['accepted']} doğru kabul, beş ek öneride "
            f"{c['additional']['p568']['bpe']} BPE, diğer 26 konumda {c['open']['p568']['wrong']} yanlış kabul var.",
            "","## Kaynak etiketlerini karşılaştırma","",
            f"Aynı kısa öbekte farklı kaynak yolları görülen {conflict} konum ayrıca işaretlendi. "
            "Bunlar inceleme adaylarıdır. Kaynaklar ve ölçüm paydaları değişmedi.",
            "","| Öbek | Konum | Cümle | DEV etiketi | P225 etiketi | Farklı yol |",
            "|---|---:|---:|---|---|---|"]
    for row in ev["review"]:
        diff="Evet" if row["different"] else "Hayır"
        lines.append(f"| {row['phrase']} | {row['positions']} | {row['sentences']} | "
                     f"{show(row['by_panel']['DEV'])} | {show(row['by_panel']['P225'])} | {diff} |")
    lines+=["","Bir ikilemenin cümledeki zarf görevi ile tek sözcüğün sözlük türü farklı olabilir. "
            "Hâl ekli özel ad, önündeki sözcüğün ad okumasını tek başına kanıtlamaz. "
            "Aynı sözcükler farklı cümlelerde farklı görevler üstlenebilir.",
            "","Bu koşullar P567 örnekleri incelendikten sonra geliştirildi. "
            "P566 kabulünü geri almak yalnız kayıtlı kaynakla uyumu gösterir.",
            "","## DEV ve web toplamları","",
            "| Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |",
            "|---|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        v=c["all"][arm]
        lines.append("| "+arm.upper()+" | "+" | ".join(n(v[k]) for k in
                     ("correct","wrong","unknown","bpe","split"))+" |")
    lines+=["","| Kapsam | Sistem | Konum | Etiketli | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneriye ret | Kabul uyumu |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key,name in (("DEV_full","DEV tam"),("P225_full","Web tam"),("P225_root","Web kök")):
        for arm in ARMS:
            v=ev["levels"][key][arm]
            nums=" | ".join(n(v[j]) for j in ("n","judged","correct","wrong","unknown","bpe","split"))
            ret="—" if v["correct_rejected"] is None else n(v["correct_rejected"])
            rate="—" if v["agreement"] is None else ("%"+f"{100*v['agreement']:.3f}".replace(".",","))
            lines.append(f"| {name} | {arm.upper()} | {nums} | {ret} | {rate} |")
    lines+=["","Kabul uyumu doğru ve yanlış kabuller üzerinden hesaplandı. Web kök ve tam yol düzeyleri örtüşür. "
            "DEV ile P225 geliştirme verisidir. Kapalı TEST, eğitim, kalibrasyon ve üretim değişikliği yok.",
            "","## Kayıtlar",""]
    lines.extend(f"- [{f}]({f})" for f in (*FILES,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
