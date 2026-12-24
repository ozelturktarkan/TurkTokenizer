# P429 · Sağ baş ve rakip görevler

18 Aralık 2026 · Yerel CPU · Ana TRAIN · Ajan taslağı

[Başlatıcı](BASLAT.cmd) · [Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Durum](status.json) · [Sonuç](SONUC.md)

Kullanıcının gece talebiyle bu kısa inceleme otomatik yürütülür. Başlatıcı P145’in mevcut Python ortamını kullanır. P428 tekrarlanmaz. Tamamlanmış paket aynı makbuza sahipse yalnız dosyalar doğrulanır. Koşu ilerlemesi status.json içinde, günlük runs altında run.log dosyasında tutulur. LATEST_COMPLETE.txt son tamamlanan koşuyu belirtir.

Her koşuda 29 satırlık inceleme.tsv, kanonik izleri taşıyan baglar.jsonl, sabit kontroller, karşılaştırma, sonuç ve makbuz üretilir. kosu_denetimi.py kayıtları karşılaştırır. --seal seçeneği inceleme yazıldıktan sonra denetim makbuzunu oluşturur.

Eğitim için kullanıcının açık onayı bekleniyor. Bu paket eğitim başlatamaz.
