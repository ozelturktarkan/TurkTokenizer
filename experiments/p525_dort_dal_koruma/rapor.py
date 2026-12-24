"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES
from .hazirla import HERE, read
from .olcum import FOUR

NAMES={"ortak":"P524 temel","genis":"P521 geniş (etkin alan)","dar25":"P525 dar","ek25":"P525 ek"}
BRANCH={"K02.2":"Belirleyici ve ad","K04.2":"Tamlayan ve iyelik","K16.2":"Gelecek sıfat-fiili",
        "K15.3":"-CA nitelemesi"}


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
    lines=["# P525 · Dört dalda uyuşmazlık ve doğru önerilerin korunması","",
           "Mevcut TRAIN üzerinde geliştirme ölçümü. 1.580 uyuşmazlık ve 6.044 doğru öneri aynı taramada karşılaştırıldı.",""]
    for k in MODES[2:]:
        f=m["odak",k]
        p=m["koruma",k]
        net=f["fixed"]-p["lost"]
        lines.append(f"- **{NAMES[k]}** koşulu {fmt(f['fixed'])} uyuşmazlığı düzeltti, "
                     f"{fmt(p['retained'])} doğruyu korudu ve {fmt(p['lost'])} doğruyu kaybetti. "
                     f"Doğru tek öneri sayısındaki net değişim {net:+d}.")
    lines+=["","Hiçbir öneri üretime veya etikete aktarılmadı. P21 kilidi korundu. Eğitim yapılmadı.",
            "","## 1.580 uyuşmazlık ve 6.044 koruma"]
    header("Koşul","Düzeldi","Başka yanlış","Aynı yanlış","Ertelendi","Korundu","Yanlışa döndü","Sessize döndü","Net")
    for k in MODES:
        f,p=m["odak",k],m["koruma",k]
        row(NAMES[k],f["fixed"],f["wrong_again"],f["n"]-f["changed"],f["deferred"],p["retained"],
            p["lost_to_wrong"],p["lost_to_silent"],f["fixed"]-p["lost"])
    lines+=["","Net değişim, düzeltmelerden kayıplar çıkarılarak hesaplandı. Ertelemeler kazanım sayılmadı.",
            "Geniş koşul, P521'in kararlarını yalnızca yeniden değerlendirilen 6.633 konumda kullanır.",
            "","## Dört dalın ayrı sonuçları",
            "","Odak sütununa P524'te ayrılan sekiz olası kaynak uyuşmazlığı girmez. Bu sekiz kayıt kaynak puanında kalır."]
    parts={b["branch"]:b for b in read(HERE/"hedefler.json")["branches"]}
    header("Dal ve koşul","Odak","Koruma","Düzeldi","Kayıp","Ertelendi","Net","Ölçülemeyen değişim")
    for code in FOUR:
        for k in MODES[1:]:
            c=m[code,k]
            row(code+" "+BRANCH[code]+" · "+NAMES[k],parts[code]["focus"],parts[code]["protected"],c["fixed"],
                c["lost"],c["deferred"],c["fixed"]-c["lost"],c["unscored_change"])
    lines+=["","## Koruma ve eski geniş kural",
            "","Yeni kurallar 5.016 doğru öneriyi yeniden değerlendirdi. Önceki dar kuralın değiştirdiği alandaki "
            "1.028 doğru öneri her koşulda P524 yolunda kaldı. Aşağıdaki son üç sütun önceki örneklerin alt kümeleridir."]
    header("Koşul","Etkin koruma / 5.016","Sabit koruma / 1.028","Doğru / 366 kazanım","Korunan / 316 kayıp","Doğru / 224 erteleme")
    for k in MODES:
        row(NAMES[k],*(m[s,k]["single_hit"] for s in ("etkin koruma","sabit koruma","geniş kazanım","geniş kayıp","geniş erteleme")))
    lines+=["","## Tüm uygun konumlar",
            "",f"{fmt(totals['sentences'])} cümlede {fmt(totals['tokens'])} metin konumu, "
            f"{fmt(totals['eligible'])} uygun konum. {fmt(totals['primary'])} ana, {fmt(totals['comparison'])} dış konum.",
            f"Kaynak yolu bulunan {fmt(totals['present'])}, aday eksiği bulunan {fmt(totals['gap'])}, "
            f"diğer {fmt(totals['outside'])} konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir."]
    header("Alan ve koşul","Uygun","Tek doğru","Tek yanlış","Tek ölçülemedi","Tek doğruluk","Çoklu","Çelişki","Sessiz","Değişim")
    for scope in ("ana","diğer","tümü"):
        for k in MODES:
            c=m[scope,k]
            n=c["single_hit"]+c["wrong_single"]
            ratio=("%"+format(100*c["single_hit"]/n,".2f").replace(".",",")) if n else "—"
            row(scope+" · "+NAMES[k],c["n"],c["single_hit"],c["wrong_single"],c["single"]-n,ratio,
                c["multi"],c["conflict"],c["silent"],c["changed"])
    lines+=["","## Ek kontroller",
            "","Önceki zarf ve seçici riskleri temel satırda görülür. Son sütun, seçicinin doğru olduğu konumlarda "
            "P524'e göre yeni yanlış tek önerileri sayar."]
    header("Koşul","Kişi dışı / 1.834","Zarf farkı / 41","Panel riski / 257","Doğru / 17 risk","Doğru / önceki 14","Doğru / etiket 8","Yeni seçici riski")
    for k in MODES:
        p=data["protection"][k]
        row(NAMES[k],p["person_loss"],p["adv_loss"],p["panel_risk"],p["union_fixed"],
            m["önceki odak",k]["single_hit"],m["inceleme",k]["single_hit"],m["tümü",k]["new_harm"])
    lines+=["",f"{len(data['checks'])} yapay sınama geçti. Tarama {data['scan_seconds']:.1f} saniye, "
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. Bağımsız değerlendirme yapılmadı.",
            "","## Dosyalar","",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana grup](ana_11613.tsv)",
            "- [Odak](odak_1580.tsv) · [Koruma](koruma_6044.tsv) · [Yeni değişiklikler](degisimler.tsv) · [Kayıplar](kayiplar.tsv)",
            "- [Geniş kazanımlar](genis_366.tsv) · [Olası etiket farkları](etiket_8.tsv) · [Önceki odak](onceki_14.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Çelişkiler](celiski_100.tsv) · [Kontroller](kontroller.json)",
            "- [Ölçüm](result.json) · [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
