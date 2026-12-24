# P537 · Kök sınırı ve ek fiil

**P537 ortak koşulu (`ek37`) 6.918 eski eşleşmenin tümünü korudu ve 19 kazanımla 6.937’ye ulaştı.** P536 geniş koşulundaki 16 ek eşleşme de bu sonuca dahil. Birleşim hedefinin üzerine çıkan üç konum “Kuran’ı” ve iki “görevi” örneği. Dört ana dalda kayıtlı kaynakla en fazla eşleşmeyi veren bu koşulu sonraki karşılaştırmaya temel almayı öneriyorum.

[Sonuç raporu](SONUC.md) · [Koşu makbuzu](runs/20261222T223052083341Z/receipt.json) · 19 kazanım (yerel kayıt) · 28 karar (yerel kayıt) · 6.937 eşleşme (yerel kayıt)

## Kapsam ve koruma

Kullanıcının 20261222T223052083341Z koşusunda 79 yapay sınama geçti. Kayıtlı izlerin, 46 çıktının ve 17 paket dosyasının özetleri doğrulandı. P536 ile ortak kararlar adres düzeyinde karşılaştırıldı. Yeni tarama veya eğitim yapılmadı.

| Ölçüm | P536 dar | P536 geniş | P537 dar | P537 ortak |
|---|---:|---:|---:|---:|
| Eski 6.918 içinde korunan | 6.918 | 6.913 | 6.918 | 6.918 |
| Geniş koşulun 16 ek kazanımından alınan | 0 | 16 | 14 | 16 |
| İki önceki kümenin dışındaki kazanım | 0 | 0 | 3 | 3 |
| Dört ana dalda toplam kaynak eşleşmesi | 6.918 | 6.929 | 6.935 | 6.937 |
| Dört ana dalda açık | 714 | 703 | 697 | 695 |
| K02.2 ve K04.2’de açık | 329 | 318 | 312 | 310 |
| 27 puanlanabilir odak konumunda eşleşme | 6 | 17 | 23 | 25 |

P536 geniş koşulu daha önce beş eşleşmeyi kaybetmişti. “Devam’ı”, “Son’u”, iki “olasılıkla” ve “hastalığınız” konumlarında P537 ortak seçimi, P536 dar koşulunun eşleşmelerini korudu. P536 dar koşulunun önceki 34 kazanımı da korundu.

27.512 cümledeki 295.907 uygun TRAIN konumunda P536 dar seçimine göre **20 değişim** var. Tamamı 28 odak konumunda. 19’u kaynakla eşleşti. “Kitabın özelliği” örneğinde kök değişti ve hâl uyuşmazlığı sürdü. 18 aday eksiğinde, 100 çelişkide ve önceki 373 açık kontrolde değişim yok. Kişi, zarf ve risk sayaçları başlangıçla aynı.

Dört ana dalın 7.632 puanlanabilir tek önerisinde kaynak uyumu %90,64’ten %90,89’a çıktı. Tüm taramada tek önerisi puanlanabilen 8.817 konumun 7.776’sı eşleşti. Bu oranların paydası tüm TRAIN konumlarını kapsamaz. 19 kazanım 15 farklı yazıma ve 18 farklı yakın bağlama karşılık geliyor. Aynı veriler kural tasarımında kullanıldı. Bağımsız başarı veya görülmemiş sözcüklere aktarım ölçülmedi.

## Dört grup

| Grup | Adres | Puanlanan | Başlangıçta eşleşen | P537 ortak | Kazanım |
|---|---:|---:|---:|---:|---:|
| Ad ve türetim | 10 | 9 | 3 | 7 | 4 |
| Kesme ve iyelik | 5 | 5 | 2 | 5 | 3 |
| Diğer kazanımlar | 10 | 10 | 0 | 10 | 10 |
| Bağlam kontrolü | 3 | 3 | 1 | 3 | 2 |
| Toplam | 28 | 27 | 6 | 25 | 19 |

- “Kuran’ı” (3.238.22/18) için kesmeden önceki kökü koruyan `kuran + CASE_ACC` seçildi. İkinci kişi iyeliği ekleyen `kura` yolu elendi.
- İki “tetikleyicinin görevi çalıştırmasıdır” örneğinde (2.1.361/16 ve 2.1.365/18) sağda tek yol üzerinde `çalış + VOICE_CAUS + VN_MA + POSS_3_SING + COP_GENERAL + AGR_3_SING` görüldü. İkisinde de “görevi” için belirtme seçildi. Bu iki yakın bağlam başka fiillere aktarımı tek başına kanıtlamıyor.
- “Sorumluluğu” (3.154.13/10) için kaynak türü adaylarda eksik. `pos_gap` olarak ayrı tutuldu. Kazanım veya kayıp sayılmadı.

## Kaynak ve bağlamın ayrıldığı örnekler

Ayrı kontrol tablosu (yerel kayıt) dört tartışmalı adres ve iki ek kontrol içeriyor. Aşağıdaki yorumlar ajan taslağıdır. Kaynak etiketleri ve ölçüm sayıları değiştirilmedi.

| Bağlam | Kayıtlı durum | Dilbilimsel inceleme |
|---|---|---|
| “toprak bir kaptan yiyor” | Ortak seçim eksiz “kaptan” ile eşleşti. | Yemek yenilen kabı gösteren “kap + tan” daha olası. Ayrılma okumasını deneyen koşul ayrıca iki “bir neden” örneğini “ne + den”e çevirdi. Bu yüzden genel bir ayrılma kuralı önermiyorum. |
| “Onun Venüs’ü ile sizin Mars’ınız” | Ortak seçim belirtme ile eşleşti. | Paralel tamlayanlar iyeliği destekliyor. Dar koşul iyeliği seçti. Kaynakla eşleşen kazanım dilbilimsel açıdan tartışmalı. |
| “iki restoranın özelliği” | Ortak seçim özel + A_NESS + iyelik, kaynak özellik + belirtme. | Hem kök sınırı hem dış ek incelenmeli. Açık tamlayan iyeliği destekliyor. |
| “Kitabın özelliği” | Ortak seçim özellik + iyelik, kaynak özellik + belirtme. | Kök eşleşti. Açık tamlayan iyeliği destekliyor. |

Kaynak yorumu koşulundaki iki odak dışı değişim “bir neden” örneklerindedir. Ortak koşul her iki eşleşmeyi de korudu. Ortak ile dar arasındaki iki ek eşleşme “boşluğu” ve “Venüs’ü” konumlarındadır.

## P538 için öneri

Kalan 310 konum (yerel kayıt) 198 ayrı yazımdan oluşuyor. K02.2’de 134, K04.2’de 176 konum var. Her birinde kaynak adayı P21’de mevcut ve izinli. Kalan iki “özelliği” bu listeye dahil. 18 aday eksiği ayrı. Diğer iki ana dalda 385 uyuşmazlık daha bulunuyor.

| P536’daki öneri geçmişi | Kalan | Önerilen denetim |
|---|---:|---|
| Önceki seçenekler | 16 | Ad kökü, türetim ve değişmeyen dış ek zinciri |
| İnceleme önerileri | 91 | Tamlayan, nesne bağı ve yüklem. 88 kaynak belirtme yolunun 87’si üçüncü tekil iyelikle yarışıyor. |
| K02.2 önerileri dışında | 124 | Eksiz sıfat, ad ve zarfı çekimli adlardan bağlamla ayırma |
| K04.2 önerileri dışında | 79 | İyelikli baş, tür ve kesmeli özel adlarda kök sınırı |

Bu dört grup P536 öncesindeki öneri durumuna dayanır. P536’da 310 yolun 243’ü yalnız incelemeye girmiş, 67’si öneri dışında kalmıştı. P537’nin kararları bu grupların tümüne yeni bir öneri üretmeyi amaçlamıyordu.

P538’de dört grubu tek deneyde incelemeyi, 6.937 eşleşmeyi adres düzeyinde izlemeyi ve 295.907 uygun konumun tamamında yan etkileri ölçmeyi öneriyorum. Tamlayanlı öbeklerde yeterli nesne kanıtı olmadan yalnız kaynak etiketine uymak için belirtmeye geçilmemeli. İki “neden” kontrolü ayrıca izlenmeli. Üretime otomatik aktarım yapılmadı.
