# P451 · “-ma / -me” hangi eyleme ait?

## 33 ayrı TRAIN konumu

| Kod | Beklenen görev | Örnek sayısı | Beklenen dayanak |
|---|---|---:|---|
| T02, T03 | K08.1 · işlem adı | 2 | Sonraki paralel görev veya önceki açıklama |
| T01, T04, T05 | K08.2 · ad tamlamasında eylem adı | 3 | becerisi, bilgileriniz, bilgilerini |
| T07–T32 | K08.3 · olumsuz emir | 26 | Aynı fiilde olumsuzluk, emir ve çoğul hitap |
| T33 | K08.4 · olumsuz eylem adı | 1 | kimsenin görmemesi için |
| T06 | Destek fiilinin nesnesi | 1 | bir tanımlama yapıyor |

[P405’teki altı örneğin](../p405_tanimlama_desen_kontrolu_archive/SONUC.md) ikisi [P415’te tekrar incelendi](../p415_tanimlama_ikinci_inceleme_archive/SONUC.md). Bu iki adres birer kez sayıldı. Altısında da eski kaynak anahtarı olumsuz emir, arşivdeki ajan tercihi eylem adıdır. T06’da nesne okuması yerel bağ olarak ölçülür. Bir destek fiilinin varlığı K08.1’in ek açıklama koşulunu tek başına sağlamaz. T06’nın adayları nesne kararında elenmez. Böylece 33 konumun tamamında ortak algoritma uygulanır ve dört dala doğrudan karşılık gelen 32 hedefin sonucu ayrıca görülür.

P415’in belge içi 26 kontrolünün tümü çoğul olumsuz emirdir. T33, [P450 M10](../p450_maksizin_eylem/KOSU-INCELEMESI.md) ile aynı cümledeki başka bir sözcüktür. Başlangıç adresi, yazım ve kaynak anahtarı P342 ve P435 üzerinden denetlenir. Doğal verinin tamamı daha önce görülmüş geliştirme verisidir. Tek olumsuz eylem adı ve tek belgeye ait çoğul emir grubundan genelleme başarımı çıkarılamaz.

## Kararın nasıl oluşturulduğu

[Tarama](izler.py), cümle metni, belge grubu, sıra, P21 sınırları ve adaylarını kullanır. Veri dosyasındaki kodlar iz adresidir. Beklenen dal, kaynak anahtarı ve hedef sözcük adı kararı yönlendirmez. P415’ten seçilmiş sekiz tam bağlam kaydı, hedefler için ek kanıt sağlayabilir. Ayrı kontroldeki 2.1.1936/3 adresinin bulunduğu kayıt havuza katılmadı. Eski üç yazım önerisi ve 52 aday eksikliği hedeflerden ayrı tutuldu.

[Ortak algoritma](bag.py) eylem adı ve emir adaylarını bütün metinde arar. Olumsuzluk ve ilgili ek aynı tam anahtarda aranır. Ayrı adayların ekleri birleştirilmez. P416 dalları yalnız kendi işaretleri ile çağrılır. Birbiriyle yarışan dayanaklar olduğunda karar ertelenir. Her aşamada yeni aday oluşturmadan mevcut anahtarların uyumu ölçülür.

1. **Cümle sonu varsayımı.** Olumsuz emir adayı sonda bulunuyorsa yasak varsayılır. Bu koşul, noktanın yanıltıcı etkisini ölçmek için kullanılır.
2. **Yerel öbek.** Çoğul hitap veya “sakın” uyarısı, sonraki iyelikli ad, belirleyici ve destek fiili, ilgi hâlli tamlayan ile ilgeç ayrı kanıtlardır. T33 için olumsuzluk, eylem adı ve üçüncü tekil iyelik hedefte aranır. Tekil emir ile işlem adı arasında yalnız nokta varsa karar ertelenir.
3. **Paralel görev.** Önceki sözcüğü belirtme hâli alabilen bir eylem adı ile aynı belgedeki hemen sonraki kaydın sonunda yer alan eylem adı karşılaştırılır. İki öbekte ortak ad kökü aranır. Aradaki kayıtlar atlanmaz.
4. **Açıklama.** Önceki bir cümlede aynı kökten edilgen geniş zaman yüklemi, ortak ad ve aynı olumsuz fiilin sıfat-fiil yolu aranır. “Kimin üye olmadığını tanımlama” cümlesinde yan cümledeki “olmadığını” ile hedefin olumsuzluğu ayrı tutulur. Belge bağlamı önceden seçilmiş sınırlı bir havuzdur. Belgenin tamamı üzerinde otomatik arama başarısı ölçülmez.

## Ölçüm

[İkinci geçiş](olcum.py) izler kapandıktan sonra hedef adreslerini açar. Görevin tutması, dayanak adresi, o adreste beklenen anahtar ve hedef anahtarının öneriyi desteklemesi ayrı ölçülür. T03 için olumsuz yan cümle anahtarı ve T33 için tamlayan anahtarı da tam uyuma dahildir. Emirde dayanak aynı sözcüğün kendisidir. İz bulunamazsa hedef paydada kalır.

Varsayımsal süzmede P416 ile uyumlu tüm anahtarlar kalır. Açıkça desteklenen anahtarlar ayrıca kaydedilir. Altı örnekte “tanımla + ma”, “tanım + la + ma” ve eski olumsuz emir yolu ayrı izlenir. Birden fazla destekleyici yol varsa tekil kök seçimi yapılmış sayılmaz. Kaynak yolunun elenmesi ayrıca raporlanır ve etiketlere uygulanmaz.

16 tasarım ana sayılara dahil edilmez. Her tasarımın belge bağlamı ayrıdır. Örneğin T03 ile aynı cümlenin açıklamasız tekrarı D08’de bulunur. D13 ve D14 aynı başlık için ilgili ve ilgisiz devamı karşılaştırır. D12 olumlu emirde yanlış dal açılmasını denetler. Beklenen erteleme ancak hedef için gerçek bir iz varsa uyum sayılır.
