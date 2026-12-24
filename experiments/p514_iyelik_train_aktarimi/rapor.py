"""Kapsamı ve iki yönü ayrı paydalarla göster."""
from .bag import SECOND,THIRD


def rate(n,total):
    return (f"%{100*n/total:.2f}".replace(".",",")) if total else "—"


def report(s):
    t,g,c=s["totals"],s["groups"],s["coverage"]
    two=g["all"]["person"][SECOND]
    before=g["all"]["previous"][SECOND]
    three=g["all"]["person"][THIRD]
    lines=["# P514 · TRAIN üzerinde tekil iyelik","",
        f"807 adres çıkarıldı. {t['main']} konumda kaynak iki özgün adaydan biriydi. "
        f"İkinci tekilden üçüncüye yönelen {two['wrong']} önerinin "
        f"{before['wrong']} tanesi P512’den geldi, {t['extra_wrong']} tanesini P513 ekledi.","",
        f"İkinci tekilde {two['n']} örneğin {two['correct']} tanesiyle uyum, {two['wrong']} uyuşmazlık, "
        f"{two['abstain']} erteleme var. Tümünde yanlış yön {rate(two['wrong'],two['n'])}, "
        f"kişi önerilenlerde {rate(two['wrong'],two['decided'])}. "
        f"Üçüncü tekilde {three['n']} örneğin {three['wrong']} tanesi ikinci tekile yöneldi.",""]
    if not two["n"]:
        lines.append("Uygun ikinci tekil örneği yok. Bu yöndeki risk ölçülemedi.")
    elif not two["decided"]:
        lines.append("İkinci tekilde tüm kararlar ertelendi. Öneri güvenilirliği ölçülemedi.")
    elif not two["wrong"]:
        lines.append("Bu grupta yanlış yön gözlenmemesi, başka metinlerde hatasızlık garantisi vermez.")
    lines.extend(["",f"P513 ek bağlamı {t['extra']} yeni öneri verdi. "
        f"Ek ipucu ile P512’nin çatıştığı {t['conflicts']} konumda P512 korundu. "
        f"Önceki öneri yokken {t['blocked']} ek ipucu engellendi.",
        "","## Kişi yönleri","",
        "Yanlış yön, kaynağın karşısındaki tekil kişidir. Erteleme tüm örneklerin paydasında kalır. "
        "Boş payda — ile gösterilir. Yakınlık ve tek başına ek ipucu tanısal karşılaştırmadır.","",
        "| Grup | Kaynak | N | 2. tekil | 3. tekil | Erteleme | Kapsam | Yanlış / tümü | Yanlış / öneri |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"])
    def show(name,m):
        for who,label in ((SECOND,"2. tekil"),(THIRD,"3. tekil")):
            x=m[who]
            lines.append(f"| {name} | {label} | {x['n']} | {x['second']} | {x['third']} | {x['abstain']} | "
                         f"{rate(x['decided'],x['n'])} | {rate(x['wrong'],x['n'])} | {rate(x['wrong'],x['decided'])} |")
    for name,label in (("all","807 dışı"),("clean","Örtüşmeler çıkarılınca")):
        for f,title in (("proximity","yakınlık"),("previous","P512"),("signal","tek başına ek ipucu"),("person","P513 birleşik")):
            show(label+" · "+title,g[name][f])
    show("Kayıtlı doğru öneriler · P513",g["protected"]["person"])
    for group in ("scope","case"):
        for title,m in g[group].items():
            show(title+" · P513",m["person"])
    for reason,m in g["extra"].items():
        show("Yeni öneri · "+reason,m)
    lines.extend(["","## Kapsam ve dışlamalar","",
        f"Toplam {t['tokens']} konumdan {t['positions']} kaldı. Bunların {t['comparable']} tanesi P435’te "
        f"karşılaştırılabilir. {t['paired']} konumda uygun aday çifti var, {c['no_pair']} konumda yok. "
        f"Kaynağın da çiftte olduğu {t['main']} konumdan {t['clean']} tanesi daha sıkı süzgeçte kaldı.",
        "","Sıkı süzgeç 807 ile ortak cümle veya ±3 sözcüklük bağlamı, iç gruplar arası örtüşmeleri "
        "ve yinelenen cümle konumlarını çıkarır. İki grubun sayıları toplanmaz.","",
        "| Kaynak durumları, 807 dışı | 2. tekil | 3. tekil |",
        "|---|---:|---:|"])
    for kind in ("eş çift","çift yok","başka yol","zincir kapsam dışı","kaynak yolu eksik","sınır veya etiket"):
        lines.append(f"| {kind} | {c['reference'][SECOND].get(kind,0)} | {c['reference'][THIRD].get(kind,0)} |")
    lines.extend(["","Yalnız bir tekil iyelik işareti taşıyan kaynaklar gösterilir. Başka yolda yazımın uygun "
        "bir çifti var, kaynak o çiftte yok. Çiftin dışında ayrıca "
        f"{t['risk_outside']} ikinci tekil kaynağa üçüncü tekil ipucu düştü. Bunlar ayrı inceleme kayıtlarıdır.",
        "",f"Kalan {t['proposals']} kayıtlı önerinin {t['correct']} tanesi kaynakla eşleşiyordu. Bunların "
        f"{t['protected_pairs']} tanesi ana ölçüme girdi ve {t['protected_conflicts']} tanesinde kişi ipucu "
        "kaynakla çatıştı. Eski seçimler değişmedi. İpucunun uyumu tek başına tam yol doğruluğu göstermez.",
        "","## Kayıtlar","",
        "- [İkinci tekilin tamamı](ikinci_tekil.tsv) ve [üçüncü tekile yönelenler](ikinci_ucuncu.tsv). Ana ölçüm için support sütununda “eş çift” seçilir.",
        "- [Tüm çift izleri ve ikinci tekiller](kisiler.tsv) ile [ek bağlamın yeni önerileri](ek_ipuclari.tsv).",
        "- [Eski 231 konum](karsilastirma_231.tsv) ve [69 koruma](koruma_69.tsv) ayrı tutuldu. Üç erteleme korunuyor.",
        "- [Kapsam](kapsam.json), [denetimler](kontroller.json), [sonuç](result.json) ve [makbuz](receipt.json).",
        "",f"{len(s['checks'])} yapay sınama geçti. Bu bir ajan taslağı ve iç TRAIN karşılaştırmasıdır. "
        "Bağımsız başarı iddiası yok. P21, etiketler ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.",""])
    return "\n".join(lines)
