# P529 · Gelecek biçimlerinde öbek ve yargı bağı

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU üzerinde tek taramada P528 ek temelini ve dört karşılaştırma koşulunu ölçer.

| Kaynakta beklenen yol | Uyuşmazlık |
|---|---:|
| Çekimli gelecek | 285 |
| Adlaşmış gelecek | 151 |
| Farklı kök | 18 |
| Sıfat-fiil | 1 |
| **Toplam** | **455** |

Aynı kurallar 455 hedef, 557 eski eşleşme ve iki kök eksiği içeren 1.014 konumu değerlendirir. Diğer 6.127 eski eşleşme sabittir. Koruma hedefi 6.684’tür. “Depolanacağı” geri kazanımı ile “olacağı” eşleşmesinin korunması her koşulda ayrı gösterilir. 295.907 uygun TRAIN konumu yeniden taranır.

- [Durum dosyası](status.json) başlatılmadan önce READY, çalışma sırasında RUNNING, başarılı doğrulama sonrasında COMPLETE gösterir.
- Koşu adı `LATEST_RUN.txt`, günlük `runs/<koşu>/run.log` içindedir. Başarıyla bitince `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır.
- FAILED görünürse hata günlükte kalır. Aynı hazırlıkla tekrar açıldığında tamamlanmış taramanın kayıtları doğrulanıp ölçümden devam edilir. Tamamlanmış bir koşu yeniden açılırsa yalnız kayıtlar doğrulanır.

[Yöntem ve sayım](YONTEM.md) · [Hazırlık makbuzu](preparation.json) · [P528 incelemesi](../p528_gelecek_yol_denetimi/KOSU-INCELEMESI.md)

Çalışma mevcut TRAIN üzerindeki gerileme denetimidir. Ağ bağlantısı, eğitim, kalibrasyon, DEV ve kapalı TEST kullanımı yoktur. Üretim, P21 ve etiketler korunur.
