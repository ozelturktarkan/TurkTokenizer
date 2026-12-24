# P538 · Dört grupta aday seçimi ve kaynak denetimi

[BASLAT.cmd](BASLAT.cmd) ile tek koşu başlatılır. Yerel CPU ve proje içindeki Python ortamı kullanılır. Yeni paket kalıcı P21 seçimini değiştirmez. Eğitim, kalibrasyon, ağ isteği ve kapalı TEST değerlendirmesi yoktur.

## Koşu

1. P21 kilidi, [P537 incelemesi](../p537_kok_siniri_ve_ek_fiil/KOSU-INCELEMESI.md), önceki makbuzlar ve paket dosyaları doğrulanır. 89 yapay sınama çalışır.
2. 27.512 TRAIN cümlesindeki 295.907 uygun konum yeniden taranır. Önce P537 yeniden üretilir. Eski izle fark varsa karşılaştırma durur. P538 aynı izinli adaylar üzerinde 5.828 etkin konuma uygulanır.
3. Karar izi kapatıldıktan sonra kaynak karşılaştırması yapılır. 310 konumun her biri ve 6.937 koruma adresi ayrı denetlenir. Her değişim kaydedilir. Kayıp olması durumunda da sonuç raporlanır.
4. Sonuç tabloları, dosya özetleri ve izler karşılaştırılır. Başarıyla tamamlanınca [durum](status.json) `COMPLETE` olur. Sonuç `SONUC.md` dosyasına ve koşu dizinine yazılır.

İlerleme için `status.json`, koşu adı için `LATEST_RUN.txt`, günlük için `runs/<koşu>/run.log` kullanılır. İlk tarama tamamlanıp `tarama.json` oluştuysa değişmemiş paketi tekrar açmak kayıtlı izden devam eder. Tamamlanmış sonuç yeniden üretilmez.

## Hangi dosyaya bakmalı?

| Dosya | İçerik |
|---|---|
| `hedefler.tsv` | P537 ortak seçimine göre korunan, kazanılan, kaybedilen ve değişen adres sayıları |
| `kayiplar.tsv`, `kazanimlar.tsv`, `farkli_yanlis.tsv` | P538 ortak koşulunun değişimleri |
| `aday_denetimi_310.tsv` | Her konumda kaynak yolunun puanı, seçim aşaması ve bağlam kanıtı |
| `kaynak_incelemesi.tsv`, `kaynak_ozeti.tsv` | 152 ön inceleme notu ve ayrı sayım |
| `odak_disi_degisimler.tsv`, `tum_degisimler.tsv` | Ortak koşulun 310 dışındaki etkileri ve herhangi bir koşulda değişenler |
| `koruma_6937.tsv`, `eski_kazanim_19.tsv`, `kaynak_kontrol_6.tsv` | Önceki eşleşmeler, son kazanımlar ve altı eski kontrol |
| `kosullar.tsv`, `dallar.tsv` | Tüm koşulların gruplara ve dallara göre karşılaştırması |

[Ölçüm yöntemi](YONTEM.md) · Önceden belirlenen gruplar (yerel kayıt) · Ajanın kaynak notları (yerel kayıt) · [Hazırlık kaydı](preparation.json)
