# P573 · GitHub ön sürümü ve 388 yanlış kabul

[v0.2.0-rc.1](https://github.com/ozelturktarkan/TurkTokenizer/releases/tag/v0.2.0-rc.1) yayımlandı. ZIP ve SHA-256 dosyası GitHub özetleriyle eşleşti.
Ana dalın commit kimliği ve ana sayfadaki README aynı kaldı. Yerel hata dökümü paylaşılmadı.

| Grup | DEV | P225 | Toplam | P567'de doğrulanmış doğru alternatif |
|---|---:|---:|---:|---:|
| kök | 22 | 50 | 72 | 2 |
| kök türü | 35 | 81 | 116 | 18 |
| ek zinciri veya son tür | 44 | 58 | 102 | 22 |
| aday eksik | 42 | 56 | 98 | 0 |
| Toplam | 143 | 245 | 388 | 42 |

290 konumda doğru aday P21 havuzunda. 42 konumda P567 daha önce fiziksel kimlikleri de doğrulanmış bir alternatif önermişti. Bunlar kazanım sayılmadı. Geriye kalan 248 konumda seçici için ek kanıt gerekiyor.

98 konumda kaynak yolu adaylarda yok. Bunların 22'si soru parçacığı ve sıfır ek fiil ayrımıyla ilgili. Aynı yapıda 72 doğru kabul olduğu için toplu ret riskli. 76 diğer eksik ayrı tutuldu.

P570 dar öneri kolu 15 kazanımla birlikte bir doğru kaybı üretiyordu. “Derin bir krizi tetiklemesiyle” örneğinde belirtme okuması dilbilgisel açıdan mümkün. Kaynak iyelik gösterdiğinden kayıt ayrıca incelenmeli. Etiket değiştirilmedi.

Bu sayılar mevcut DEV ve P225 karşılaştırmalarından türetildi. Yeni bir eğitim, model çalıştırması veya bağımsız test yapılmadı.
