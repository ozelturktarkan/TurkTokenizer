"""Hedef sayısı, adaya erişim ve bağlantı uyumu."""
def report(s):
    t = s["totals"]
    m,p,d = t["main"],t["previous"],t["distinct"]
    lines = ["# P468 · Zaman, eylem zinciri ve ad öbeği","",
        f"**{m['match']}/{m['total']} konumda dal ve bağ birlikte uyumlu.** "
        f"Dal uyumu {m['role']}/{m['total']}. Tekrarsız bağlantı {d['match']}/{d['total']}. "
        f"{m['conflict']} uyuşmazlık, {m['deferred']} erteleme.","",
        "## Dal sonuçları","",
        "| Dal | Görev | Görev ve bağ | Uyumlu yol ve bağ | Tercih ve bağ | Tek yol ve bağ | Uyuşmazlık | Erteleme |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for (b,v),name in zip(t["branches"].items(),("Geniş zamanlı zarf-fiil","Ad veya sıfatla durum","Eylem zinciri","Ad öbeği başı")):
        pair = f"{v['preferred_pair']}/{v['eligible']}" if v["eligible"] else "—"
        lines.append(f"| {b} {name} | {v['role']}/{v['total']} | {v['match']}/{v['total']} | "
                     f"{v['supported']}/{v['total']} | {pair} | {v['unique']} | {v['conflict']} | {v['deferred']} |")
    state = t["branches"]["K12.2"]
    lines += ["","Tercih paydası yalnız önceden belirlenen fiziksel tercih anahtarı mevcut olan konumları içerir. "
              "Durum örneklerinde kaynak CONV_KEN, P416 ise COP_WHILE ister. "
              f"Önerilerde aynı taban ve önceki eklerle COP_WHILE desteği {state['cop_same_base']}/5. "
              "Bunlar fiziksel olarak ayrı yollardır.","",
              "## Kontroller","",
              f"“Kayıptır” için dal önerisi {'var' if t['control_proposed'] else 'yok'}. "
              "“Sorunları giderken” yazım grubunda ayrıldı. "
              f"Hedefler dışında {t['extra']} öneri var. Kullanıcı koşusunda {len(s['checks'])} yapay sınama geçti.","",
              f"P467’de ertelenen iki kararda görev ve tercih uyumu {p['fixed']}/2. "
              f"Aynı kalan eski başarılar {p['kept']}/28. Korunan kontroller {p['controls_same']}/6. "
              f"Toplam uyum {p['matched']}/30. Diğer birimlerde {len(p['extra_changed'])} değişiklik var.","",
              "Önceden görülen TRAIN ve ajan beklentileri kullanıldı. Anlam, ortak özne veya kök seçimi için bağımsız doğrulama yok. "
              "Üretim ve P21 korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
              "[Ana tablo](inceleme.tsv) · [Kontrol](kontroller.tsv) · [Dallar](dallar.tsv) · [P467](p467.tsv) · "
              "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
              "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)"]
    return "\n".join(lines)+"\n"
