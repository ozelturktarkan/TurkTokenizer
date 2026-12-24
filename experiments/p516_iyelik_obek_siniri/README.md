# P516 · İyelik ve öbek sınırı

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Ana inceleme ve koruma denetimleri yerel CPU’da tek koşuda çalışır. TDK sorgusu ve eğitim yok.

[P515’te](../p515_iyelik_uzak_bag/KOSU-INCELEMESI.md) yalnız “senin” yazımına bakan yöntem 10 ek uyuşmazlık üretiyordu. P515 bu 10 konumda karar vermedi. Öte yandan sekiz eski konumda kaynak ikinci tekil olduğu hâlde öneri üçüncü tekil kaldı.

| Grup | Konum | İnceleme |
|---|---:|---|
| Engellenen uzak bağ | 10 | Zamir hangi başa bağlanabilir? İki ad aynı sahibi paylaşabilir mi? |
| Eski uyuşmazlık | 8 | Önceki sözcüğün iç iyeliği ile dış ilgi eki hangi başı destekliyor? |
| İkinci tekil koruma | 10 | Dokuz bitişik “senin” ve bir uzak fiilimsi bağı korunuyor mu? |
| Üçüncü tekil koruma | 1.775 | Yeni yorum eski kararlarla nerede çelişiyor? |

## Sonucu okuma

`status.json` aşamayı, `runs/<koşu>/run.log` günlüğü gösterir. Tarama kaydedildikten sonra aynı başlatıcı `tarama.json` kaydını doğrulayıp rapordan devam eder. Tamamlanmış koşu tekrar açıldığında yalnız kayıtlar doğrulanır.

- `SONUC.md` ve `ana_18.tsv` ilk bakılacak dosyalardır. `uzak_10.tsv` ile `uyusmazlik_8.tsv` aynı 18 adresin alt gruplarıdır.
- `raw_hint` olası kişiyi, `rival` rakip okumayı, `signal` ek koşulları geçen işareti, `person` ise P515 ile birleşik öneriyi gösterir. `target_keys` yalnız olasılığı destekleyen özgün adayları listeler.
- `koruma_1785.tsv` eski uyumları içerir. `degisimler.tsv` yeni öneriler ile önceki kişiyle çelişen ham işaretleri listeler. Hiç kayıt yoksa başlık satırı kalır.
- `kalan_125.tsv`, `ana_disi_140.tsv` ve `dur_7.tsv` önceki ertelemeleri, dış kontrolleri ve “Dur/dur” bağlamlarını ayrı gösterir.

[Yöntem](YONTEM.md) · Önceki uzak bağlar (yerel kayıt) · Sekiz eski uyuşmazlık (yerel kayıt) · [P21](../early/P021/README-STABLE.md) · Eğitim kararı (yerel kayıt)
