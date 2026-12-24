"""Tüm TRAIN paydasını ve yalnız karşılaştırılabilir rakiplerin etkisini ayır."""
from .hazirla import RULES,FOCUS,read


def line(name,c):
    cols=("n","present","gap","outside","before","after","gain","loss","other","changed")
    return "| "+name+" | "+" | ".join(str(c[k]) for k in cols)+" |"


def report(result,out):
    tr=result["train"]
    a,e=tr["all"],tr["exposed"]
    p=result["panels"]["all"]
    ok=result["preserves_489"]
    lines=["# P547 · Üç sabit desenin TRAIN denetimi","",
        f"295.907 konumda {e['n']} karşılaştırılabilir rakip konumu. {a['gain']} yeni eşleşme, "
        f"{a['loss']} kayıp, {a['other']} farklı uyuşmazlık. Net değişim {a['gain']-a['loss']:+d}.",
        f"P546’nın 489 eşleşmesinden {p['exact_preserved']} tanesinde hem çözüm hem kimlikler korundu. "
        f"515 konumda son eşleşme {p['after']}.","",
        ("**Panel koruma hedefi sağlandı.**" if ok else "**Panel koruma hedefi sağlanmadı.** Kayıplar tabloda bırakıldı."),
        "TRAIN üzerinde her desenin kazanımı ve kaybı ayrı değerlendirilmelidir.","",
        "## TRAIN · P185 A3 ve üç desen","",
        "| Kapsam | Konum | Erişilebilir | A1 eksik | Diğer | Önce | Sonra | Kazanım | Kayıp | Farklı uyuşmazlık | Değişim |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",line("Hepsi",a),line("Yapısal rakip",e)]
    for k,name in RULES.items():
        g=tr["rules"][k]
        lines.extend((line(name,g["counts"]),line("↳ Panel dışı kök",g["new"])))
    lines+=["","Önce ve sonra yalnız erişilebilir referanslarda kanonik yol eşleşmesini sayar. "
        "Değişim, referanssız konumları da kapsar. Tek adaylı konumda tek mevcut yol kullanıldı. "
        "Küçük gruplarda kayıp görülmemesi tek başına güvenlik kanıtı sağlamaz.",
        "","| Desen | Kök | Belge | Panel dışı kök | Bu köklerin belgeleri | Kazanım belgesi | Kayıp belgesi | Yalnız tür veya yol değişti | Kimlik değişti |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,name in RULES.items():
        g=tr["rules"][k]
        cols=("roots","documents","new_roots","new_documents","gain_documents","loss_documents","same_id_changes","id_changes")
        lines.append("| "+name+" | "+" | ".join(str(g[f])for f in cols)+" |")
    lines+=["",f"Panel dışı kök, P185’in ilk tercihindeki kökün 515 konumun tüm adaylarından çıkarılan "
        f"{tr['root_reference_size']} kök arasında bulunmamasıdır. Modelin eğitim geçmişi hakkında çıkarım sağlamaz.",""]
    for k,name in RULES.items():
        v=tr["rules"][k]
        reasons=v["reasons"]
        lines.append(f"- {name} · tek öneri {reasons.get('unique',0)}, yetersiz kanıt {reasons.get('insufficient',0)}, "
            f"çatışma {reasons.get('conflict',0)}, fiziksel erteleme {reasons.get('physical_defer',0)}, "
            f"aday havuzu farkı {reasons.get('pool_drift',0)}.")
    lines+=["","## P546 karşılaştırması","",
        "| Panel | Konum | P546 | P547 | Anahtar ve kimlik korundu | Kazanım | Kayıp | Yolu değişen | Kimliği değişen |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,label in (("all","Hepsi"),("DEV","DEV"),("P225","Web"),("original","P185 kazanımları"),
                    ("five","P546 kazanımları"),("near","Benzer 25"),("absent","A1 eksikleri")):
        part=result["panels"][k]
        cols=("n","before","after","exact_preserved","gains","losses","changed","id_change")
        lines.append("| "+label+" | "+" | ".join(str(part[c])for c in cols)+" |")
    lines+=["","Alt gruplar kesişir. DEV’de anahtar, webde anahtar ve kayıtlı kimlik dizisi karşılaştırıldı. "
        "489 korumada ayrıca önceki kimliklerle birebir uyum arandı.","",
        "## Üç açık örnek",""]
    for k in FOCUS:
        w=read(out/"uc_ornek.json")[k]
        lines.append("- **"+w["raw"]+"** · "+w["finding"])
    lines+=["","Kişi ve bağlaç kuralları burada tanı içindir. Seçim P185’in önerisinden başlar. "
        "P546’nın bu iki dalda yaptığı değişiklikler otomatik aktarılmadı.",
        "","Bu bir gelişim ve regresyon denetimidir. P185’in eğitimde gördüğü TRAIN verisi ile daha önce "
        "incelenmiş DEV ve web paneli kullanıldı. A2 kabulü, dil modeli başarımı veya bağımsız doğruluk ölçülmedi.",
        "","[TRAIN karşılaştırmaları](train_karsilastirma.tsv) · [Kazanımlar](kazanimlar.tsv) · "
        "[Kayıplar](kayiplar.tsv) · [515 konum](panel_515.tsv) · [Üç örnek](UC-ORNEK.md) · "
        "[Tanı verisi](uc_ornek.json) · [Ölçümler](sonuclar.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
