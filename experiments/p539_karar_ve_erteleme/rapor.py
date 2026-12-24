"""Ham kararları ve erteleme maliyetini farklı paydalarda göster."""
from .bag import MODES, BASE
from .hazirla import OUTPUTS

NAMES={"ek38":"P538 ortak","genis38":"P538 geniş","ek37":"P537 ortak",
       "kok39":"Kök ve türetim","nesne39":"Nesne","tur39":"Tür","bas39":"Baş",
       "dar39":"P539 dar","ek39":"P539 ortak","genis39":"P539 geniş","ihtiyat39":"İhtiyat"}
POLICY={"P538":"P538 ortak","P539":"P539 ortak","yerel":"Yeni karar ayrılığı","geçmiş":"Tüm karar ayrılıkları"}


def fmt(n):
    return f"{n:,}".replace(",",".")


def pct(x):
    return "—" if x is None else "%"+format(x,".2f").replace(".",",")


def report(data,out):
    m={(r["scope"],r["mode"]):r for r in data["groups"]+data["branches"]}
    t=data["totals"]
    panel={z["mode"]:z for z in data["breakdown"]}
    j=panel["ek39"]
    scenarios={(z["scope"],z["policy"]):z for z in data["review"]["scenarios"]}
    raw=scenarios["ana","P539"]
    ref=scenarios["ana","P538"]
    multi=scenarios["çok aday","P539"]
    lines=["# P539 · Dört grupta karar ve erteleme maliyeti","",
        f"**P539 ortak koşulunda {fmt(j['total'])} kaynak eşleşmesi** (net {j['net']:+d}). "
        f"Önceki 6.966 eşleşmenin {fmt(j['retained'])} tanesi korundu, {j['lost']} tanesi kaybedildi. "
        f"İki eski kaybın {j['recovered']} tanesi geri alındı. Geniş koşulun 15 ek kazanımından {j['extra']} tanesi alındı.",
        "",f"Ertelemeden önce 7.632 puanlanabilir tek öneride uyum {pct(ref['agreement_pct'])} düzeyinden "
        f"{pct(raw['agreement_pct'])} düzeyine geldi. {raw['wrong']} tek öneri kaynakla uyuşmadı. "
        f"Birden çok adayın bulunduğu {fmt(multi['scored'])} puanlanan seçimde uyum {pct(multi['agreement_pct'])}.",
        "", "[Kayıplar](kayiplar.tsv) · [Kazanımlar](kazanimlar.tsv) · [59 karar](aday_denetimi_59.tsv) · "
        "[Tek öneri uyuşmazlıkları](tek_uyusmazliklar.tsv) · [Erteleme](erteleme.tsv)"]
    def row(*cells):
        lines.append("| "+" | ".join(fmt(c) if isinstance(c,int) else str(c) for c in cells)+" |")
    def header(*cells):
        lines.append("")
        row(*cells)
        row("---",*(["---:"]*(len(cells)-1)))
    lines.extend(["","## 59 konumdaki kaynak eşleşmeleri","",
                  "Gruplar P538 öncesi ve sonrası kaynak uyumundan gelir. Karar algoritması grup etiketini görmez."])
    header("Grup","Konum","P538 ortak","P538 geniş","Dar","Ortak","Geniş","İhtiyat")
    for z in data["review"]["stages"]:
        row(z["group"],z["n"],z["before"],z["wide"],z["tight"],z["selected"],z["broad"],z["alternative"])
    lines.extend(["","## Ana dallarda koruma","",
        "Her koşul P538 ortak seçimiyle karşılaştırılır. İhtiyat sütunu çift gelecek okumasında eski yola dönmeyi ayrıca sınar. "
        "Kaynakla uyuşma, dilbilimsel doğruluğu tek başına kesinleştirmez."])
    header("Koşul","Korunan","Kayıp","Kazanım","Net","Toplam","31 koruma","2 geri alım","15 ek","11 koruma","59 dışı değişim")
    for k in MODES:
        z=panel[k]
        row(NAMES[k],z["retained"],z["lost"],z["fixed"],z["net"],z["total"],z["kept31"],
            z["recovered"],z["extra"],z["kept11"],z["outside_changed"])
    lines.extend(["","## BPE’ye bırakma önerisinin maliyeti","",
        "Tablo, tek öneri kararları arasındaki ayrılıkları önceden kaydedip yalnız ölçümde erteleme varsayar. "
        "İlk iki satırda erteleme yoktur. Son iki satır aynı P539 seçimini kullanır. "
        "Uyum kalan puanlanabilir seçimlerdeki eşleşme oranıdır. Kapsam kalan puanlanabilir seçimlerin 7.632’ye oranıdır. "
        "Son sütun başlangıçtaki sabit 7.632 konumdan kaçının eşleşerek kaldığını gösterir."])
    header("Senaryo","Kalan eşleşme","Kalan uyuşmazlık","Ertelenen eşleşme","Ertelenen uyuşmazlık",
           "Ertelenen puan dışı","Uyum","Kapsam","Eşleşme / 7.632")
    for name in POLICY:
        s=scenarios["ana",name]
        row(POLICY[name],s["correct"],s["wrong"],s["held_correct"],s["held_wrong"],s["held_gap"]+s["held_unknown"],
            pct(s["agreement_pct"]),pct(s["coverage_pct"]),pct(s["raw_correct_pct"]))
    lines.extend(["","Birden fazla aday arasından tek seçim yapılan konumlar ayrıca karşılaştırıldı."])
    header("Senaryo","Puanlanabilir","Kalan seçim","Eşleşme","Uyuşmazlık","Uyum","Kapsam")
    for name in POLICY:
        s=scenarios["çok aday",name]
        row(POLICY[name],s["scored"],s["kept_scored"],s["correct"],s["wrong"],pct(s["agreement_pct"]),pct(s["coverage_pct"]))
    lines.extend(["",f"11.613 ana konumda {fmt(raw['multi'])} çoklu öneri, {raw['clash']} çelişki, "
        f"{raw['gap']} kaynak adayı eksiği bulunan tek öneri ve {raw['unknown']} diğer puan dışı tek öneri var. "
        "Bu gruplar tek öneri uyumunun paydasına girmez. Erteleme kaynak uyuşmazlığını düzeltmiş sayılmaz.",
        "", "Yeni karar ayrılığı, P539 ortak yoluyla dar, geniş veya ihtiyat seçimlerinin ayrılmasıdır. "
        "Tüm karar ayrılıkları önceki sürümlerin farklı tek önerilerini de kapsar. "
        "Bu karşılaştırmada BPE kodlanmadı ve üretimdeki kabul kararı değişmedi. "
        "BPE yazımı taşır. Kök ve ek doğrulaması sağlamaz.",
        "","## Tam tarama ve eski kontroller","",
        f"{fmt(t['sentences'])} cümle, {fmt(t['tokens'])} birim, {fmt(t['eligible'])} uygun TRAIN konumu. "
        "Kural 5.828 etkin konumu karşılaştırır. 59 kararda iki farklı eski yol bulunur. "
        "Erteleme incelemesi dört ana dala aittir."])
    header("Kapsam","Konum","P538 eşleşme","P539 eşleşme","Tek uyuşmazlık","Değişim","Kayıp","Çelişki","Sessiz")
    for name in ("tümü","ana","K02.2","K04.2","K16.2","K15.3","diğer","etkin","etkin koruma",
                 "sabit koruma","aday eksiği","diğer açık","önceki açık","risk","eski kontrol","önceki kazanım",
                 "bağlam kontrolü","kaynak şüphesi","yeni kaynak yorumu"):
        r=m[name,"ek39"]
        row(name,r["n"],m[name,BASE]["single_hit"],r["single_hit"],r["wrong_single"],
            r["changed"],r["lost"],r["conflict"],r["silent"])
    lines.extend(["","Kontrol grupları kesişebilir. Önceki 152 ve yeni dört kaynak şüphesi ajan yorumudur. "
        "Kaynak etiketleri ve sayım yöntemi sabit tutuldu. Aşağıdaki sayaçlar eski kayıpları da içerir."])
    header("Koşul","Kişi kaybı / 1.834","Zarf kaybı / 41","Risk / 257","17 içinde eşleşen")
    for k in MODES:
        z=data["protection"][k]
        row(NAMES[k],z["person_loss"],z["adv_loss"],z["panel_risk"],z["union_fixed"])
    lines.extend(["",f"Koşu `{out.name}` içinde {len(data['checks'])} yapay sınama tamamlandı. "
                  f"Tarama {data['scan_seconds']:.1f} saniye, ölçüm {data['review_seconds']:.1f} saniye sürdü.",
                  "","Bu sonuç tekrarlı TRAIN denetimidir. Bağımsız genelleme ölçülmedi. "
                  "Eğitim, kalibrasyon, etiket değişikliği ve otomatik aktarım yapılmadı.",
                  "","## Koşu dosyaları",""])
    lines.extend(f"- [{name}]({name})" for name in (*OUTPUTS,"receipt.json") if name!="SONUC.md")
    return "\n".join(lines)+"\n"
