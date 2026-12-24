# P468 · Zaman, eylem zinciri ve ad öbeği

**73/152 konumda dal ve bağ birlikte uyumlu.** Dal uyumu 110/152. Tekrarsız bağlantı 70/149. 37 uyuşmazlık, 42 erteleme.

## Dal sonuçları

| Dal | Görev | Görev ve bağ | Uyumlu yol ve bağ | Tercih ve bağ | Tek yol ve bağ | Uyuşmazlık | Erteleme |
|---|---:|---:|---:|---:|---:|---:|---:|
| K12.1 Geniş zamanlı zarf-fiil | 96/138 | 59/138 | 59/138 | 59/138 | 59 | 37 | 42 |
| K12.2 Ad veya sıfatla durum | 5/5 | 5/5 | 5/5 | — | 0 | 0 | 0 |
| K14.1 Eylem zinciri | 6/6 | 6/6 | 6/6 | 6/6 | 6 | 0 | 0 |
| K14.2 Ad öbeği başı | 3/3 | 3/3 | 3/3 | 3/3 | 3 | 0 | 0 |

Tercih paydası yalnız önceden belirlenen fiziksel tercih anahtarı mevcut olan konumları içerir. Durum örneklerinde kaynak CONV_KEN, P416 ise COP_WHILE ister. Önerilerde aynı taban ve önceki eklerle COP_WHILE desteği 5/5. Bunlar fiziksel olarak ayrı yollardır.

## Kontroller

“Kayıptır” için dal önerisi yok. “Sorunları giderken” yazım grubunda ayrıldı. Hedefler dışında 26 öneri var. Kullanıcı koşusunda 35 yapay sınama geçti.

P467’de ertelenen iki kararda görev ve tercih uyumu 2/2. Aynı kalan eski başarılar 28/28. Korunan kontroller 6/6. Toplam uyum 30/30. Diğer birimlerde 0 değişiklik var.

Önceden görülen TRAIN ve ajan beklentileri kullanıldı. Anlam, ortak özne veya kök seçimi için bağımsız doğrulama yok. Üretim ve P21 korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

Ana tablo (yerel kayıt) · Kontrol (yerel kayıt) · Dallar (yerel kayıt) · P467 (yerel kayıt) · Karşılaştırma (yerel kayıt) · Denetimler (yerel kayıt) · [Sonuç](runs/20261220T151237586602Z/result.json) · Birimler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261220T151237586602Z/receipt.json)
