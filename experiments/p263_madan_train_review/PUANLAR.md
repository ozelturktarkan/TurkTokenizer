# P263 · Adlaşma ve zarf-fiil arasındaki puan farkı

[Sonuç](SONUC.md) · Cümleler (yerel kayıt) · Tam değerler (yerel kayıt) · P21 iç karar arşivi (yerel kayıt)

Her sayı **adlaşma ve ayrılma (A) puanı eksi zarf-fiil (Z) puanı**. Artı A’yı, eksi Z’yi destekliyor. Yerel sütunda sözcük, kök, ek dizisi, büyük harf bilgisi ve paylaşılan yol özellikleri birlikte yer alıyor. Bağlam sütunu çevredeki sözcüklerin özelliklerini kapsıyor. Bunlar P21 iç A3 puanları. Olasılık, doğruluk ve A2 kabul kararı bu tablonun kapsamı dışında.

P262’nin 49 konumundan beşi yalnız ad çekimi. Kalan 44’ünde, seçilen adayın kökü ve kök türüyle eşleşen tek bir başka yol var. Bu iki yolun önceki ekleri de aynı. Bu nedenle üç veya dört adaylı konumlarda bile arşivdeki aynı kök farkı doğrudan A ve Z’yi karşılaştırıyor. “Toplam” aynı kökün iki yolu arasındaki farkı gösterir. Tüm adaylar arasındaki birinci ve ikinci yolun farkı başka olabilir.

[P21 puanlayıcısı](../early/P021/path_ranker_p21.py) yerel ve bağlamsal özellikleri ayrı dizinlerde tutuyor. [Kanıt kodu](../early/P018/context_evidence_p18.py) her sütunda seçilen yolun puanından aynı kökteki en güçlü rakibin puanını çıkarıyor. Arşivdeki ev_same_root_local_margin, ev_same_root_context_margin ve ev_same_root_total_margin alanları alındı. Seçim Z ise üç işaret de ters çevrildi. Hiçbir değer ±20 kırpma sınırında değildi. Yuvarlamadan önce bileşenlerin toplamı arşivdeki toplamla 0,00005 puan içinde tutarlı. Tabloda üç ondalık gösteriliyor.

## 18 odak konumu

On yazılış TRAIN’de görüldü. Sekizinde aynı yazılışın eğitimde izi yok. P262 numarası karşılaştırma defterindeki (yerel kayıt) sıra ile aynıdır.

| P262 | Sözcük | TRAIN’de görüldü | Aday | Yerel | Bağlam | Toplam | İç A3 |
|---:|---|---|---:|---:|---:|---:|---|
| 2 | uğramadan | Evet | 2 | +3,502 | −0,578 | +2,924 | A |
| 3 | açmadan | Evet | 3 | +3,389 | +0,468 | +3,857 | A |
| 4 | uğraşmadan | Hayır | 2 | +1,997 | +2,017 | +4,014 | A |
| 5 | yapmadan | Evet | 2 | +3,692 | +2,437 | +6,130 | A |
| 6 | duraksamadan | Hayır | 2 | +2,834 | +0,567 | +3,401 | A |
| 8 | yaşamadan | Evet | 4 | +3,278 | +3,149 | +6,428 | A |
| 11 | atmadan | Evet | 2 | +2,834 | +0,815 | +3,648 | A |
| 12 | almadan | Evet | 2 | +4,369 | +1,979 | +6,348 | A |
| 14 | savrulmadan | Hayır | 4 | +2,982 | +2,403 | +5,385 | A |
| 17 | gecikmeden | Evet | 2 | +1,568 | +1,427 | +2,995 | A |
| 26 | etmeden | Evet | 2 | +3,690 | −0,004 | +3,686 | A |
| 27 | inanmadan | Hayır | 2 | +2,471 | +0,801 | +3,272 | A |
| 28 | kanmadan | Hayır | 2 | +1,530 | +2,585 | +4,115 | A |
| 39 | gitmeden | Evet | 2 | +2,838 | −0,648 | +2,190 | A |
| 44 | gösterilmeden | Evet | 2 | +2,080 | −0,514 | +1,566 | A |
| 45 | temizlemeden | Hayır | 4 | +1,719 | +1,851 | +3,569 | A |
| 48 | soymadan | Hayır | 2 | +2,836 | +1,334 | +4,170 | A |
| 49 | yıkamadan | Hayır | 2 | +3,029 | +1,024 | +4,052 | A |

## 26 karşılaştırma konumu

13 ve 22’de iki yerli aday arasındaki puan farkı görülebiliyor. Tam kaynak yolunun eksikliği sürüyor. Bu ikisi seçici hatası olarak sayılmadı.

| P262 | Sözcük | TRAIN’de görüldü | Aday | Yerel | Bağlam | Toplam | İç A3 |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | vermeden | Evet | 2 | −4,107 | +4,261 | +0,154 | A |
| 7 | vermeden | Evet | 2 | −4,107 | +1,150 | −2,957 | Z |
| 9 | içirmeden | Hayır | 4 | +1,311 | +0,835 | +2,147 | A |
| 10 | içirmeden | Hayır | 4 | +1,311 | +0,640 | +1,952 | A |
| 13 | yarışmadan | Hayır | 2 | +3,722 | +1,334 | +5,055 | A |
| 16 | karışmadan | Hayır | 2 | +1,872 | +1,353 | +3,225 | A |
| 18 | yapmadan | Evet | 2 | +3,692 | +0,127 | +3,819 | A |
| 19 | başlamadan | Evet | 4 | +4,382 | +1,069 | +5,451 | A |
| 20 | başlamadan | Evet | 4 | +4,382 | −0,090 | +4,293 | A |
| 21 | büyümeden | Hayır | 2 | +1,645 | +3,187 | +4,832 | A |
| 22 | yatırmadan | Hayır | 2 | +2,785 | +2,393 | +5,177 | A |
| 23 | düşünmeden | Evet | 2 | +2,911 | +1,754 | +4,665 | A |
| 29 | olmadan | Evet | 2 | −5,647 | +2,787 | −2,860 | Z |
| 30 | sözleşmeden | Hayır | 5 | +1,498 | +1,379 | +2,877 | A |
| 31 | olmadan | Evet | 2 | −5,647 | +2,901 | −2,746 | Z |
| 33 | başlamadan | Evet | 4 | +4,382 | +0,219 | +4,602 | A |
| 34 | başlamadan | Evet | 4 | +4,382 | −0,183 | +4,200 | A |
| 35 | edilmeden | Evet | 2 | +3,019 | +1,171 | +4,190 | A |
| 36 | başlamadan | Evet | 4 | +4,382 | +2,424 | +6,806 | A |
| 37 | doğmadan | Evet | 4 | +3,512 | +1,298 | +4,810 | A |
| 38 | bilmeden | Evet | 2 | −2,973 | −0,335 | −3,308 | Z |
| 41 | Öldürmeden | Evet | 4 | +2,154 | −1,642 | +0,511 | A |
| 42 | öldürmeden | Evet | 4 | −0,321 | +2,767 | +2,446 | A |
| 43 | yakalanmadan | Hayır | 6 | +3,566 | −0,238 | +3,328 | A |
| 46 | olmadan | Evet | 2 | −5,647 | −0,703 | −6,350 | Z |
| 47 | girmeden | Evet | 2 | −2,161 | +2,657 | +0,495 | A |

## Aynı biçimde farklı bağlamlar

“Haber vermeden” geçen 1 ve 7’de sözcük ve iki aday aynı. Yerel fark her iki konumda Z lehine 4,107. İlkinde bağlam A lehine 4,261 ile seçimi çeviriyor. İkincisinde A lehine 1,150 ile aynı etkiyi yapamıyor. Bu sayılar tek tek hangi komşuların etkili olduğunu göstermiyor.

“Gürültü patırtı yapmadan” ve “alışverişinizi yapmadan önce” için yerel fark aynı. Bağlam ilkinde A lehine 2,437, ikincisinde A lehine 0,127. Bağlama duyarlılık, istenen anlam ayrımının öğrenildiğini tek başına göstermez.
