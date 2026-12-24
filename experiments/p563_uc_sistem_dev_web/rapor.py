"""Aynı paydadaki sonuçlar ve kontrol grubu."""
from .hazirla import ARMS,FILES

def n(x):
    return f"{x:,}".replace(",",".")

def percent(x):
    return "—" if x is None else "%"+f"{100*x:.3f}".replace(".",",")

def signed(x):
    return f"{x:+d}"

def report(result):
    ev=result["evaluation"]
    control=ev["control"]
    lines=["# P563 · P185 ile iki A3 ve A2 çiftinin karşılaştırması",""]
    for k,title in (("DEV_full","DEV"),("P225_full","P225 tam yol")):
        totals=ev["reports"][k]["totals"]
        lines.append(title+" · "+" · ".join(
            f"{a} {n(v['correct'])} doğru, {n(v['wrong'])} yanlış, {n(v['bpe'])} BPE" for a,v in totals.items()))
        lines.append("")
    lines+=["489 eski eşleşmeden son çıktıda korunanlar "+", ".join(
        a+" "+str(control["all"][a]["retained"]) for a in ARMS)+".",
        "","P185 kendi kapısıyla çalıştı. A ve B, P561’in en iyi ağırlıkları ve P562’nin iki ayrı sabit eşiğini kullandı. "
        "Eşikler ve modeller değiştirilmedi. Bu çalışma daha önce incelenmiş geliştirme verileriyle sınırlı."]
    for k,title in (("DEV_full","DEV · tam yol"),("P225_full","P225 web · tam yol"),("P225_root","P225 web · kök")):
        q=ev["reports"][k]
        lines+=["","## "+title,"","| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş | Bilinen kabullerde uyum | Doğru / tüm konumlar |",
                "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for a in ARMS:
            v=q["totals"][a]
            lines.append(f"| {a} | {n(v['correct'])} | {n(v['wrong'])} | {n(v['unknown'])} | "
                         f"{n(v['bpe'])} | {n(v['split'])} | {percent(v['agreement'])} | {percent(v['correct']/v['n'])} |")
        if k=="DEV_full":
            lines+=["","23.478 sözcük ve 36 belge. P250 ile aynı kaynak hizası kullanıldı. Birden fazla birime bölünen "
                    "sözcükler ayrı sayıldı. Kabulde kanonik yol karşılaştırıldı."]
        else:
            lines+=["",f"4.972 kaynak sözcüğünün {n(q['totals']['P185']['judged'])} tanesinde bu düzeyde tekil "
                    "referans var. P225 kuralıyla kısmi morfoloji kabulü, puanlanabilir bir konumda uyuşmazlıktır. "
                    "BPE sütunu referansı belirsiz sözcükleri de kapsar. Tekil referansı olan konumlarda doğru kabul payı "
                    +", ".join(a+" "+percent(v["correct_share"]) for a,v in q["totals"].items())+"."]
        if k!="P225_root":
            lines+=["","| Sistem | Doğru yol önerildi | Doğru yol BPE’ye döndü | Eşik nedeniyle | Aday eksikliğinde yanlış kabul |",
                    "|---|---:|---:|---:|---:|"]
            for a in ARMS:
                v=q["totals"][a]
                t=v["threshold_rejected"]
                lines.append(f"| {a} | {n(v['proposal_match'])} | {n(v['correct_rejected'])} | "
                             f"{n(t) if t is not None else '—'} | {n(v['absent_wrong'])} |")
            lines+=["","Doğru öneride ret, tam hizalı ve kodlanabilir doğru bir yolun BPE’ye dönmesidir. "
                    "P185’te birden çok kural ve güven denetimi olduğundan yalnız eşik etkisi ayrılmadı."]
        lines+=["","| Fark | Doğru + / − | Net doğru [%95] | Yanlış + / − | Net yanlış [%95] | Net belirsiz | Net BPE |",
                "|---|---:|---:|---:|---:|---:|---:|"]
        for pair,x in q["paired"].items():
            delta=x["delta"]
            s="| "+pair+" |"
            for field in ("correct","wrong"):
                v=delta[field]
                lo,hi=v["ci"]
                s+=f" {v['added']} / {v['removed']} | {signed(v['net'])} [{lo:.2f}, {hi:.2f}] |"
            lines.append(s+f" {signed(delta['unknown']['net'])} | {signed(delta['bpe']['net'])} |")
    lines+=["","Farklar soldaki sistem eksi sağdaki sistemdir. Her veri kümesinde aynı belgelerle 2.000 eşlenmiş "
            "örnekleme yapıldı. Aralıklar adet farkının %2,5 ve %97,5 yüzdelikleridir. Belirsiz kabulde doğruluk bilinmiyor.",
            "","## 515 adres · tarihsel öneri ve son kabul","",
            "| Sistem | A3 önerisi / 489 | Korunan / 489 | Aynı kimliklerle | BPE’ye giden | Yanlış kabul | Kazanılan / 26 | Doğru / 515 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for a,v in control["all"].items():
        lines.append(f"| {a} | {v['target_proposal']} | {v['retained']} | {v['same_ids']} | "
                     f"{v['lost_bpe']} | {v['lost_wrong']} | {v['recovered']} | {v['correct']} |")
    lines+=["","| Alt grup | Konum | P185 doğru | A doğru | B doğru |","|---|---:|---:|---:|---:|"]
    for k,name in (("original","İlk kazanımlar"),("additional","Sonraki beş"),("open","Eski uyuşmazlıklar"),
                   ("DEV","DEV paneli"),("P225","Web paneli")):
        q=control[k]
        lines.append(f"| {name} | {q['P185']['n']} | "+" | ".join(str(q[a]["correct"]) for a in ARMS)+" |")
    lines+=["","P185’in 484 doğru kabulüne daha sonraki bağlam incelemelerinde beş doğru öneri eklenmişti. "
            "489, o önerilerin kontrol sayısıdır. Önceki kuralları yeni sistemlere eklemedik. "
            "Kaynakla doğru eşleşen kabuller ve eski kimlik dizisini de koruyanlar ayrı gösterildi. "
            "Bu seçilmiş 515 konum genel sonuçların içindedir, toplamlara yeniden eklenmez.",
            "","## Ham metinden çıktıya","","| Küme | Sistem | Cümle | Toplam kimlik | 1.000 bayt başına kimlik | Süre (sn) |",
            "|---|---|---:|---:|---:|---:|"]
    for name,systems in ev["performance"].items():
        for a,v in systems.items():
            lines.append(f"| {name} | {a} | {n(v['sentences'])} | {n(v['tokens'])} | "
                         f"{1000*v['tokens']/v['bytes']:.2f} | {v['seconds']:.1f} |")
    lines+=["","Süreye aday izleme ek yükü dahildir. Kimlik sayısı tüm cümleyi kapsar ve dil modeli bit/bayt "
            "ölçümünden ayrıdır. Öncelik yanlış ve belirsiz kabullerdedir. Otomatik seçim veya üretim değişikliği yapılmadı.",
            "","## Kayıtlar",""]
    for name in (*FILES,"receipt.json","run.log"):
        if name!="SONUC.md":
            lines.append(f"- [{name}]({name})")
    return "\n".join(lines)+"\n"
