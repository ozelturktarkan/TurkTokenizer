# P530 · Sağ ad öbeği ve fiilimsi sınırı

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU üzerinde aynı taramada P529 ek temelini, iki kapatma karşılaştırmasını, P530 dar ve ek koşullarını ölçer.

| P529’da karar değiştiren kural | Eski kayıp | Kazanım | Toplam |
|---|---:|---:|---:|
| Tamlayan ve sonraki yüklem veya fiilimsi | 4 | 20 | 24 |
| Birinci kişi ve ayrı öbek | 1 | 13 | 14 |
| Tamlayan ve ilgeç veya belirtmeli fiilimsi | 1 | 0 | 1 |
| İkinci çoğul kişi ve çoğul baş | 1 | 0 | 1 |
| **Toplam** | **7** | **33** | **40** |

33 kazanım toplam 6.746 eşleşmeye dahildir. Diğer 6.713 eşleşmede P529 kararı yeniden hesaplanır ve korunur. Tam tarama 27.512 cümle ve 295.907 uygun TRAIN konumudur. Bunlar başlangıç değerleridir.

- [Durum](status.json) başlatılmadan önce READY, çalışma sırasında RUNNING, başarılı doğrulamadan sonra COMPLETE gösterir.
- Günlük `runs/<koşu>/run.log` içindedir. Koşu adını `LATEST_RUN.txt` gösterir. Bittiğinde `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır.
- Ayrıntılar `etkin_40.tsv`, `kayip_7.tsv`, `kazanim_33.tsv`, `koruma_6746.tsv` ve `dort_kural.tsv` dosyalarında karşılaştırılabilir.
- FAILED durumunda günlükte son hata saklanır. Aynı hazırlıkla tekrar açıldığında tamamlanmış tarama varsa dosyalar doğrulanıp ölçümden devam edilir. Tamamlanmış koşu yeniden açılırsa yalnız kayıtlar doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json) · [P529 incelemesi](../p529_gelecek_obek_bagi/KOSU-INCELEMESI.md)

Üretim, P21 ve kaynak etiketleri korunur. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz.
