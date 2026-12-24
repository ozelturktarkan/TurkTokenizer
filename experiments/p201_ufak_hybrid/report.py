def render(r):
    news = r["summary"]["news"]
    verdict = {"hybrid":"P185 bilgisi eklenen Ufak Zeka daha düşük kayıp verdi.",
               "plain":"Yalın girdili Ufak Zeka daha düşük kayıp verdi.",
               None:"Bu pilot haberlerde iki kol arasında güvenilir üstünlük ayıramadı."}
    lines = ["# P201 · Ufak Zeka ve P185 girdi katmanı", "", verdict[news["winner"]], "",
             f"512 haberde hibrit kolun göreli kayıp azalması %{news['relative_gain']:+.3f}. "
             f"Hibrit − yalın farkı {news['delta']:+.5f} bit/bayt. "
             f"Eşlenmiş %95 belge aralığı [{news['ci'][0]:+.5f}, {news['ci'][1]:+.5f}].",
             "", "| Panel | Tohum | Yalın | Hibrit | Fark | Aynı hibrit, P185 kapalı |",
             "|---|---:|---:|---:|---:|---:|"]
    for panel in ("news","dev"):
        for p in r["summary"][panel]["rows"]:
            lines.append(f"| {panel} | {p['seed']} | {p['plain']:.5f} | {p['hybrid']:.5f} | "
                         f"{p['delta']:+.5f} | {p['off']:.5f} |")
    lines += ["", "Birim hedef UTF-8 baytı başına bittir. Düşük kayıp daha iyidir. Kapatma sütunu aynı eğitilmiş "
              "hibritin yalnız P185 katkısı kaldırılınca verdiği kayıptır. Birincil ölçüt üç tohumda aynı yön "
              "ve sıfırı dışlayan %95 belge aralığıdır. İki panel de önceki araştırmalarda kullanılmıştır.",
              "", f"Uyarlama öncesi Ufak Zeka haberlerde {r['original']['news']['bpb']:.5f}, "
              f"DEV'de {r['original']['dev']['bpb']:.5f} bit/bayt verdi.",
              "", "| Tohum | Kol | Eğitilebilir parametre | Adım | Hedef bayt | Hedef token | Dolgulu konum | Eğitim sn | Tepe MiB |",
              "|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for t in r["training"].values():
        lines.append(f"| {t['seed']} | {t['arm']} | {t['parameters']} | {t['steps']} | {t['train_bytes']} | "
                     f"{t['target_tokens']} | {t['padded_slots']} | {t['train_seconds']:.1f} | {t['peak_mib']:.0f} |")
    lines += ["", "Başlangıç ve devam ayrı ayrı yerel BPE ile kodlandı. İlk hedef tokenının tahmini yalnız görünen başlangıca dayanır. "
              "P200'de iki model de bayt tahmin ediyordu. P201'de iki model de Ufak Zeka'nın özgün çıkış sözlüğünü kullanır."]
    return "\n".join(lines)+"\n"
