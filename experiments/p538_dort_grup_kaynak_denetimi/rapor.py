"""Kayıtlı TRAIN üzerinde kaynak uyumu ve ayrı koruma sayaçları."""
from .bag import MODES, BASE
from .hazirla import OUTPUTS

NAMES={"ek37":"P537 ortak","dar37":"P537 dar","eski38":"Önceki seçim","incele38":"İnceleme önerisi",
       "ad38":"K02.2 öneri dışı","iyelik38":"K04.2 öneri dışı",
       "dar38":"P538 dar","ek38":"P538 ortak","genis38":"P538 geniş"}


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(data,out):
    m={(r["scope"],r["mode"]):r for r in data["groups"]+data["branches"]}
    t=data["totals"]
    panel={z["mode"]:z for z in data["breakdown"]}
    j=panel["ek38"]
    guide=("Önceki eşleşmelerde kayıp var. Kaybedilen adresleri incele." if j["lost"] else
           "6.937 eşleşmenin tamamı korundu.")
    lines=["# P538 · Dört grupta aday seçimi ve kaynak denetimi","",
           f"**{guide}** P538 ortak koşulu P537 ortak seçimine göre {j['fixed']} kazanım ve "
           f"{j['lost']} kayıpla **{fmt(j['total'])} eşleşme** verdi (net {j['net']:+d}).",
           "",f"310 uyuşmazlığın {j['focus_open']} tanesi açık kaldı. "
           f"Yeni kayıplar dahil iki etkin dalda {j['active_open']}, dört ana dalda "
           f"{m['ana','ek38']['wrong_single']} uyuşmazlık var. "
           f"{j['wrong_again']} konumda seçim başka bir yanlış yola geçti.",
           "",f"İkinci incelemeye ayrılan 152 adreste {j['flagged']}, diğer 158 adreste "
           f"{j['other_fixed']} kazanım görüldü. Şüpheli kayıtlar sayılara dahil. "
           f"310 adres dışında {j['outside_changed']} değişiklik var.",
           "", "[Kayıplar](kayiplar.tsv) · [Kazanımlar](kazanimlar.tsv) · [310 yol](aday_denetimi_310.tsv) · "
           "[Kaynak incelemesi](kaynak_incelemesi.tsv) · [Odak dışındaki değişimler](odak_disi_degisimler.tsv)"]
    def row(*cells):
        lines.append("| "+" | ".join(fmt(c) if isinstance(c,int) else str(c) for c in cells)+" |")
    def header(*cells):
        lines.append("")
        row(*cells)
        row("---",*(["---:"]*(len(cells)-1)))
    lines.extend(["","## Dört gruptaki 310 konum","",
                  "Gruplar kaynak yolunun P536 öncesindeki öneri geçmişine göre ayrıldı. "
                  "Tek dal koşulları kendi adaylarını tüm etkin konumlarda sınar. "
                  "Bu tablodaki satırlar ise dört adres grubunda birleşik koşulları karşılaştırır."])
    header("Grup","Konum","Şüpheli","Dar","Ortak","Geniş","Ortakta açık","Başka yanlış")
    for z in data["review"]["stages"]:
        row(z["group"],z["n"],z["question"],z["tight"],z["selected"],z["broad"],z["remaining"],z["wrong_again"])
    lines.extend(["",f"Kaynağı belirtme olan 88 adreste {j['case_fixed']} eşleşme var. "
                  f"Bunların içinde üçüncü tekil iyelikle yarışan 87 adreste {j['paired_fixed']} eşleşme var. "
                  f"Ortak koşulda tüm etkin adreslerde {data['review']['tied']} eşitlikte önceki seçim korundu.",
                  "","## Koşulların 6.937 kaynak eşleşmesine etkisi"])
    header("Koşul","Korunan","Kayıp","Kazanım","Net","Toplam","Şüpheli kazanım","Puan dışı değişim","Odak dışı değişim")
    for k in MODES:
        z=panel[k]
        row(NAMES[k],z["retained"],z["lost"],z["fixed"],z["net"],z["total"],z["flagged"],
            z["unscored_change"],z["outside_changed"])
    lines.extend(["",f"P537’nin 19 yeni eşleşmesinden {j['previous']}, bunların içindeki 16 ek eşleşmeden "
                  f"{j['extra']} tanesi korundu. P537’den taşınan altı kaynak kontrolünde "
                  f"{j['controls_changed']} değişim var.",
                  "","## Olası kaynak hataları","",
                  "Bu ayrım ajanın koşu öncesi bağlam yorumudur. Etiketler değiştirilmedi. "
                  "Bir kaynak eşleşmesi, yorumun dilbilimsel olarak doğrulandığını göstermez. "
                  "Her adres tek gerekçede sayıldı. “Diğer odak” satırı işaretsiz adresleri gösterir."])
    header("İnceleme gerekçesi","Konum","Dar","Ortak","Geniş","Ortakta açık")
    for z in data["review"]["by_source"]:
        row(z["group"],z["n"],z["tight"],z["selected"],z["broad"],z["remaining"])
    lines.extend(["","## Tam tarama ve kontroller","",
           f"{fmt(t['sentences'])} cümle, {fmt(t['tokens'])} birim ve {fmt(t['eligible'])} uygun TRAIN konumu. "
           "Yeni kural 5.828 adreste çalışır. Tüm uygun konumlar P537 izleriyle yeniden karşılaştırılır."])
    header("Kapsam","Konum","P537 eşleşme","P538 eşleşme","Tek yanlış","Değişim","Kayıp","Çelişki","Sessiz")
    for name in ("tümü","ana","K02.2","K04.2","K16.2","K15.3","diğer","etkin","etkin koruma",
                 "sabit koruma","aday eksiği","diğer açık","önceki açık","risk","eski kontrol"):
        r=m[name,"ek38"]
        row(name,r["n"],m[name,BASE]["single_hit"],r["single_hit"],r["wrong_single"],
            r["changed"],r["lost"],r["conflict"],r["silent"])
    lines.extend(["","373 eski açık kontrol, diğer iki dalın 385 uyuşmazlığının içindedir. "
                  "18 aday eksiği puan dışıdır. Önceki kontrol kümeleri kesişebilir.",
                  "","## Kişi ve zarf karşılaştırması","",
                  "Kayıp ve riskler her koşulun kendi toplamıdır. Önceden var olanlar da sayılır."])
    header("Koşul","Kişi kaybı / 1.834","Zarf kaybı / 41","Risk / 257","17 içinde eşleşen")
    for k in MODES:
        z=data["protection"][k]
        row(NAMES[k],z["person_loss"],z["adv_loss"],z["panel_risk"],z["union_fixed"])
    lines.extend(["",f"Koşu `{out.name}` içinde {len(data['checks'])} yapay sınama tamamlandı. "
                  f"Tarama {data['scan_seconds']:.1f} saniye, kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü.",
                  "","Bu sonuç, daha önce kullanılan TRAIN örneklerinde geriye dönük karşılaştırmadır. "
                  "Bağımsız değerlendirme veya yeni sözcüklere aktarım ölçümü yapılmadı. "
                  "P21 sabit tutuldu. Eğitim, eşik ayarı ve otomatik aktarım yapılmadı.",
                  "","## Koşu dosyaları",""])
    lines.extend(f"- [{name}]({name})" for name in (*OUTPUTS,"receipt.json") if name!="SONUC.md")
    return "\n".join(lines)+"\n"
