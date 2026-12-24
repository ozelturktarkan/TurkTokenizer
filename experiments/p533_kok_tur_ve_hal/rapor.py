"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES
from .kaynak import REASONS

NAMES={"ek32":"P532","eksiz33":"Eksiz kök","ekli33":"Ekli kök","tur33":"Tür",
       "hal33":"İyelik ve belirtme","dar33":"Dar ortak","ek33":"Ortak"}


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(data,out):
    m={(r["scope"],r["mode"]):r for r in data["groups"]+data["branches"]}
    totals=data["totals"]
    def row(*cells):
        lines.append("| "+" | ".join(fmt(c) if isinstance(c,int) else str(c) for c in cells)+" |")
    def header(*cells):
        lines.append("")
        row(*cells)
        row("---",*(["---:"]*(len(cells)-1)))
    lines=["# P533 · Kök, sözcük türü ve hâl","",
           f"{fmt(totals['eligible'])} uygun TRAIN konumu yeniden tarandı. K02.2 ve K04.2 dallarında "
           "5.828 tek öneri aynı kurallardan geçti. 18 aday eksiği puan dışında.",""]
    for k in ("dar33","ek33"):
        c=m["ana",k]
        lines.append(f"- **{NAMES[k]}** koşulu 481 uyuşmazlığın **{c['fixed']}** tanesini düzeltti. "
                     f"6.766 eşleşmenin **{fmt(c['retained'])}** tanesi korundu. "
                     f"Kayıp **{c['lost']}**, yeni toplam **{fmt(c['single_hit'])}**, "
                     f"net fark **{c['fixed']-c['lost']:+d}**.")
    joint=m["ana","ek33"]
    lines+=["",f"Ortak koşulda {joint['wrong_again']} öneri başka bir yanlış yola geçti. "
            f"İki dalda kayıplar dahil {data['review']['active_open']} uyuşmazlık kaldı. "
            f"{data['review']['tied']} konumda en güçlü kanıtlar eşitti ve önceki seçim korundu.",
            "",f"373 açık gelecek zamanı ve sıfat-fiil konumundaki değişim sayısı "
            f"**{m['önceki açık','ek33']['changed']}**. Bunlar uyuşmazlık sayısına dahil.",
            "","## Dört fark grubu","",
            "Gruplar P532 ile kaynak arasındaki ilk farka göre ayrıldı. Düzeltmeler aynı 481 konumda ölçüldü."]
    header("Fark","K02.2","K04.2","Toplam","Dar düzeldi","Ortak düzeldi","Başka yanlış","Aynı yanlış")
    for g in REASONS:
        c=m[g,"ek33"]
        split=data["group_split"][g]
        row(g,split["K02.2"],split["K04.2"],c["n"],m[g,"dar33"]["fixed"],c["fixed"],c["wrong_again"],c["n"]-c["changed"])
    lines+=["","## Tek tek ve ortak etkiler","",
            "Her koşul aynı P532 seçimiyle başlar. Kural sonuçları örtüşebilir. Birlikte etkileri ortak satırlarda ölçülür."]
    header("Koşul","Düzeldi / 481","Başka yanlış","Korundu / 6.766","Kayıp","Net","Tek doğru","Tek yanlış","Puan dışı değişti")
    for k in MODES:
        c=m["ana",k]
        row(NAMES[k],c["fixed"],c["wrong_again"],c["retained"],c["lost"],c["fixed"]-c["lost"],
            c["single_hit"],c["wrong_single"],c["unscored_change"])
    lines+=["","## Dallar ve ayrı kontroller","",
            "5.329 eşleşme yeni kurallara açıktı. 1.437 eşleşme kapsam dışında sabit tutuldu. "
            "Sekiz eski etiket şüphesi odak içinde kaldı. 373 açık gelecek konumunda 52 eski işaret var. "
            "Aşağıdaki alt kümeler örtüşebilir."]
    header("Küme","Konum","Eski doğru","Yeni doğru","Düzeldi","Kayıp","Yanlış","Değişim")
    for g in ("K02.2","K04.2","K15.3","K16.2","etkin koruma","sabit koruma","aday eksiği",
              "inceleme","kaynak","önceki açık","eski işaret","soru çifti","önceki karar","risk"):
        c=m[g,"ek33"]
        row(g,c["n"],m[g,"ek32"]["single_hit"],c["single_hit"],c["fixed"],c["lost"],c["wrong_single"],c["changed"])
    lines+=["","## Tüm tarama","",
            "Tek doğruluk, kaynak yolu mevcut olan tek öneriler içinde hesaplandı. Çoklu, çelişkili ve sessiz "
            "konumlar ayrı gösterilir. 100 önceki çelişki korunur."]
    header("Alan ve koşul","Uygun","Tek doğru","Tek yanlış","Tek ölçülemedi","Tek doğruluk","Çoklu","Çelişki","Sessiz","Değişim")
    for scope in ("ana","diğer","tümü"):
        for k in MODES:
            c=m[scope,k]
            n=c["single_hit"]+c["wrong_single"]
            ratio=("%"+format(100*c["single_hit"]/n,".2f").replace(".",",")) if n else "—"
            row(scope+" · "+NAMES[k],c["n"],c["single_hit"],c["wrong_single"],c["single"]-n,ratio,
                c["multi"],c["conflict"],c["silent"],c["changed"])
    lines+=["","## Eski kontroller","",
            "Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır."]
    header("Koşul","Kişi dışı / 1.834","Zarf farkı / 41","Panel riski / 257","Doğru / 17 risk","Seçici sayısı","Olası düzeltme","Ters öneri")
    for k in MODES:
        p=data["protection"][k]
        c=m["tümü",k]
        row(NAMES[k],p["person_loss"],p["adv_loss"],p["panel_risk"],p["union_fixed"],
            c["selector"],c["corrected"],c["harmed"])
    lines+=["",f"{len(data['checks'])} yapay sınama geçti. Tarama {data['scan_seconds']:.1f} saniye, "
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. "
            "Mevcut TRAIN üzerindeki bu karşılaştırma bağımsız başarı ölçümü değildir. Eğitim ve üretim değişikliği yok.",
            "","## Dosyalar","",
            "- [481 uyuşmazlık](odak_481.tsv) · [Dört grup](dort_grup.tsv) · [Etkin öneriler](etkin_5828.tsv) · [18 eksik](puan_disi_18.tsv)",
            "- [6.766 koruma](koruma_6766.tsv) · [Etkin koruma](etkin_koruma_5329.tsv) · [373 kontrol](gelecek_373.tsv)",
            "- [Kazanımlar](kazanimlar.tsv) · [Başka yanlışlar](farkli_yanlis.tsv) · [Eşit kanıt](cakisan_yollar.tsv) · [İki dalda kalanlar](acik_kalan.tsv)",
            "- [Tüm değişimler](tum_degisimler.tsv) · [Önceki kararlar](onceki_17.tsv) · [İki soru](baslik_cifti_2.tsv) · [78 eski işaret](eski_isaret_78.tsv)",
            "- [77 kontrol](ayri_77.tsv) · [Önceki 40](onceki_40.tsv) · [Diğer kazanımlar](diger_36.tsv) · [Bulunma](bulunma_2.tsv) · [Kısa bağlam](sekilde_10.tsv)",
            "- [Çoğul başlar](cogul_bas_14.tsv) · [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Kök eksikleri](kok_eksigi_2.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Kaynak](kaynak_9.tsv) · [Etiket farkları](etiket_8.tsv) · [Çelişkiler](celiski_100.tsv)",
            "- [Ortak koşul değişimleri](degisimler.tsv) · [Ortak koşul kayıpları](kayiplar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
