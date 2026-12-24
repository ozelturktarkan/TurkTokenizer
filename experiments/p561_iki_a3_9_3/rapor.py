"""A3 seçim sonuçları. Kabul oranı ve BPE ölçümü bu aşamanın dışında."""
from experiments.p543_kontrollu_a3.dosya import table
from .hazirla import OUTPUTS,ARMS


def n(value):
    return f"{value:,}".replace(",",".")


def prob(hits,count):
    return f"%{100*hits/count:.3f}".replace(".",",") if count else "—"


def report(out,result):
    e=result["evaluation"]
    p=e["groups"][0]
    lines=["# P561 · İki A3 kolu ve 9/3 erken durdurma","",
           f"Koruma dışında {n(p['n'])} iç değerlendirme örneğinde A {n(p['A'])}, B {n(p['B'])} eşleşme verdi. "
           f"B için {p['gain']} kazanım, {p['loss']} kayıp ve {p['net']:+d} net değişim kaydedildi.",
           "A2 uyarlaması ve eşik seçimi yapılmadı. Kararlı sürüm sabit. Otomatik seçim yapılmadı.","",
           "## Öğrenme ve geri yüklenen en iyi kayıt","",
           "| Kol | Yineleme | Ölçüm | En iyi yineleme | Belge kaybı | Örnek kaybı | Son sabır | Son joker | Duruş | Saniye |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|"]
    for k in ARMS:
        arm=result["arms"][k]
        end=result["counters"][k]
        lines.append(f"| {k} | {arm['iterations']} | {arm['validations']} | {arm['best_iteration']} | "
            f"{arm['best_macro']:.6f} | {arm['best_micro']:.6f} | {end['normal']}/9 | {end['joker']}/3 | "
            f"{arm['stop_reason']} | {arm['seconds']:.1f} |")
    lines+=["", "Her kolda 174.247 doğal ve 576 yardımcı örnek kullanıldı. Durdurma için ayrı 17 belgede 10.247 örnek var. "
            "Ağırlıklar en iyi belge kaybından geri yüklendi ve doğrulama ölçüleri yeniden kontrol edildi.",
            "","## İlk seçim ve negatif log olasılığı","",
            "| Kesit | Örnek | A | B | A oranı | B oranı | Kazanım | Kayıp | Net | A NLL | B NLL |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for v in e["groups"]:
        size=v["n"]
        na,nb=(f"{v['nll_'+k]:.6f}" if size else "—" for k in ARMS)
        lines.append(f"| {v['group']} | {n(size)} | {n(v['A'])} | {n(v['B'])} | "
            f"{prob(v['A'],size)} | {prob(v['B'],size)} | {v['gain']} | {v['loss']} | {v['net']:+d} | {na} | {nb} |")
    q=e["paired"]
    lo,hi=q["accuracy_pp"]
    nl,nh=q["nll"]
    lines+=["",f"Ana kesitte B eksi A için belge bazlı %95 aralık doğrulukta [{lo:+.3f}, {hi:+.3f}] yüzde puan, "
            f"NLL farkında [{nl:+.6f}, {nh:+.6f}]. 2.000 eşlenmiş örneklemede aynı 17 belge kullanıldı. "
            f"Net artan belge {q['positive']}, azalan {q['negative']}, eşit {q['equal']}.",
            "", "Yeni yüzey doğal öğrenme ve yardımcı metinlerin sözcük dizilerinde görülmeyen yazımdır. "
            "Yeni kök ve yüzey kesiti ayrıca kökü hem öğrenme hedeflerinde hem öğrenme adaylarında arar. "
            "Sözlük türü eşleşen alt grup ayrı verildi. Kesitler örtüşebilir. Adayı bulunmayanlar bu A3 matrisinde yok.",
            "", "## Üç eski çoğul örneği","",
            "| Biçim | Tüm adaylar | A doğru | B doğru | Üç adayda A doğru | Üç adayda B doğru |",
            "|---|---:|---|---|---|---|"]
    for r in table(out/"cogul_3.tsv"):
        cells=["evet" if r[k]=="1" else "hayır" for k in ("hit_A","hit_B","restricted_hit_A","restricted_hit_B")]
        lines.append(f"| {r['raw']} | {r['candidates']} | "+" | ".join(cells)+" |")
    lines+=["","Bu üç adres her iki kolun öğrenmesinden ve erken durdurmasından çıkarıldı. Önceki P559 üç adayla sınırlıydı. "
            "Bu örnekleri genel sonuçlara eklemedik. A2 verileri değerlendirmeye katılmadı. DEV, web, eski panel ve BPE yeniden ölçülmedi. "
            "İç geliştirme verisi daha önce görüldü. Bağımsız başarı iddiası yok.",
            "","## Kayıtlar",""]
    lines.extend(f"- [{f}]({f})" for f in (*OUTPUTS,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
