"""Öneri ile çıktı etkisini ve olası gerilemeyi ayrı göster."""
from .hazirla import ARMS,FILES,GROUPS

def n(x):
    return f"{x:,}".replace(",",".")

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    alt=ev["probes"]
    s=c["all"]["p567"]
    p=c["panel"]["p567"]
    history=(c["original"]["p567"]["accepted"]==484 and
             c["additional"]["p567"]["same"]==c["additional"]["p567"]["bpe"]==5
             and p["proposal"]==489)
    kept=(s["retained"]==22021 and s["blocked_kept"]==17 and history)
    headline="Koruma hedefleri sağlandı." if kept else "Koruma kaybı var. Değişen kararları inceleyin."
    lines=["# P567 · Dört grupta 398 yanlış kabul","",
        f"**{s['fixed']}/398 yanlış kabul BPE’ye döndü, {s['wrong']} yanlış kabul kaldı.** "
        f"Doğru adayın bulunduğu 299 konumda {alt['reachable']['match']} doğru alternatif saptandı.",
        f"{headline} Aynı kimliklerle {n(s['retained'])}/22.021 doğru ve {s['blocked_kept']}/17 engelleme korundu. "
        f"{p['proposal']}/489 tarihsel öneri doğrulandı, {p['accepted']} doğru kabul var.",
        f"{s['lost']} doğru kaybı ve {s['new_wrong']} yeni yanlış kabul var. "
        f"P566’ya göre BPE farkı {s['bpe']-c['all']['p566']['bpe']:+d}.",
        "","## Dört grup","",
        "| Grup | Konum | Rakip önerisi | Doğru rakip | BPE’ye dönüş | İkisi birden | Kalan yanlış |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in (*GROUPS,"reachable","focus"):
        title={"reachable":"Adayı olan toplam","focus":"Tümü"}.get(k,k)
        r=c[k]["p567"]
        v=alt[k]
        lines.append(f"| {title} | {r['n']} | {v['offered']} | {v['match']} | {r['fixed']} | "
                     f"{v['both']} | {r['wrong']} |")
    q=alt["all"]
    part=c["particle"]["p567"]
    lines+=["","Doğru rakip, kaynakla eşleşen ve P21’de fiziksel olarak doğrulanmış alternatif öneridir. "
            "Mevcut A3 ve A2 sabit. Alternatifler çıktıya aktarılmadı. Bir konumda hem doğru rakip bulunabilir "
            "hem de eski yanlış kabul BPE’ye dönebilir. İki sütun toplanmaz.",
            "",f"Tüm veride önerilen {q['offered']} rakibin {q['match']} tanesi kaynakla eşleşti. "
            f"{q['wrong']} anahtar uyuşmazlığı, {q['ids_mismatch']} kimlik uyuşmazlığı, "
            f"{q['unverified']} fiziksel belirsizlik ve {q['unknown']} etiketsiz öneri var. "
            f"Rakipleri doğrudan kabul etmek {q['risk']} mevcut doğruyu yanlışla değiştirirdi.",
            "",f"Parçacık ve sıfır ek fiil grubunda {part['n']} konumun {part['correct']} tanesi doğru, "
            f"{part['wrong']} tanesi yanlış kabul. Bu gözlem tek başına BPE gerekçesi olmadı.",
            "","## P566 korumaları","",
            f"- {s['gained_kept']}/46 kazanım ve {c['restored']['p567']['retained']}/42 geri alınan doğru korundu. "
            "İki sayı da 22.021 doğrunun içindedir.",
            f"- Önceki dört ek yanlışın {c['added_wrong']['p567']['bpe']}/4 tanesi BPE’de. "
            f"398 dışında {n(c['outside']['p567']['same'])}/28.052 karar ve kimlik aynı kaldı.",
            f"- 515 panel konumunun {p['same']} tanesinde karar ve kimlikler aynı. "
            f"İlk grupta {c['original']['p567']['accepted']}/484 doğru kabul, "
            f"ek beş öneride {c['additional']['p567']['bpe']}/5 BPE, "
            f"diğer 26 konumda {c['open']['p567']['wrong']} yanlış kabul var.",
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
