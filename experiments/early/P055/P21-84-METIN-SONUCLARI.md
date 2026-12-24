# P21 — 84 gerçek metinde AI referanslı ön değerlendirme

84/84 doğal belge işlendi. **Bütün belgelerin ham UTF-8 metni birebir geri döndü.**
Model, A1, A3 seçimi, A2 eşikleri, 345.127 ID ve BPE değiştirilmedi; eğitim yapılmadı.

**Bu çalışma insan tarafından doğrulanmış doğruluk ölçümü değildir.** Referans
Codex tarafından bütün ham belgeler okunarak, P21 tahminleri görülmeden hazırlandı.
P53'ün sekiz belgesi korunarak 76 belgenin okuması tamamlandı. İki insanın morfolojik
inceleme kaydı henüz yoktur. Aynı biçimin okumaları belge bağlamında yeniden
kullanıldı; tam kök/gövde derinliği ve bağlamsal tür/iyelik seçimlerinde AI hataları
olabilir. Kaynakların önceki örtüşme denetimleri korunur; bu durum AI etiketlerini
bağımsız insan gold'a dönüştürmez.

## Ölçülen durum

- Kaynakta 8062 sözcük birimi; 7769 dilsel çözüm önerisi,
  256 yabancı/opak kullanım, 37 belirsiz okuma.
- 6153 sözcük tam MORPH kabulü: **%76,32**.
  Bu yalnız yönlendirme/kapsamdır; doğru bölümleme oranı değildir.
- 4869 sözcükte kanonik kök–ek işlevleri **ve bütün sıralı ID yolu**
  referansla aynı: bütün sözcüklerde **%60,39**.
  MORPH dokunan sözcükler içindeki temkinli uyuşma payı %79,13.
- 846 tam kabul, ID'ye eşlenmiş AI referansıyla uyuşmuyor.
- 398 tam kabulde referansın ID eşlemesi açık.
  Bunlar otomatik olarak model hatası veya A1 aday yokluğu sayılmadı.
- 31 opak ve 9 belirsiz kullanım MORPH kabul edildi;
  0 sözcükte kısmi MORPH var.
- 1909 sözcüğün tamamı BPE'ye gitti. Bunların 1656 tanesine
  referansta Türkçe morfolojik okuma önerilmişti.

| Alan | Sözcük | Tam MORPH kabulü | Tam ID yolu uyuşması |
|---|---:|---:|---:|
| Sıradan Türkçe | 1097 | %77,58 | %61,80 |
| Sohbet | 1061 | %72,10 | %54,29 |
| Teknik metin | 1087 | %78,10 | %61,45 |
| Özel ad / marka | 1285 | %71,36 | %57,12 |
| Yabancı sözcük | 1304 | %75,00 | %60,20 |
| Kod / URL | 1042 | %80,71 | %63,15 |
| Bileşik sözcük | 1186 | %80,27 | %64,92 |

Bu oranlar dengeli seçilmiş yedi alanı betimler; gerçek trafik sıklığına göre
ağırlıklandırılmadı. Belge bootstrap aralığı tam MORPH kabulü için
%74,07–%78,41,
tam ID yolu uyuşma kapsamı için %58,13–%62,49.
Bu aralıklar etiket yanlışlarını veya kaynak seçimi yanlılığını kapsamaz.

846 kabul uyuşmazlığının inceleme ayrımı: 389 farklı kök/gövde,
205 aynı kökte farklı tür,
198 aynı kök/türde farklı işlev yolu,
54 yalnız sıfır 3. kişi olayının varlığı/sırası farkı.
Örneğin `hesap + la + ma` ile `hesapla + ma` farklı derinlikte temsillerdir;
bunların hepsini bağlam hatası saymak doğru değildir. Ayrımlar inceleme kuyruğudur;
hiçbir uyuşmazlık bu sınıflandırma yoluyla doğru sayısına eklenmedi.

## Kod, BPE ve bileşikler

142 bağımsız işaretlenmiş kod/URL/teknik aralığın
23 tanesinin içine en az bir MORPH parçası yayımlandı.
Metin yine kayıpsızdır; kayıpsızlık ile kod aralığının tamamen BPE'de tutulması ayrı
kontrollerdir. Referansın kod blokları içindeki yorum ve çıktı metnini de korunan
aralığa dahil ettiği yerler vardır; aralık kapsamları inceleme sayfasında gösterilir.

109 AI bileşik/çok sözcüklü ad/eylem grubu ayrıca kaydedildi;
28 grubun bütün üyeleri tam referansla uyuştu.
Bu, modelin birleşik yapıların anlamını veya üyeler arasındaki ilişkiyi çözdüğü
iddiası değildir. Grup üyeleri ana paydaya yeniden katılmadı.

## Güven kapısı tanısı ve eşleme açığı

Kaydedilen tahminlerde 697 sözcük için A3'ün
önerdiği yol AI referansının kanonik anahtarı ve ID'leriyle aynı olduğu halde son
çıktı BPE olmuştu. Bunlar güven kapısı/sınır politikasını incelemek için adaydır;
eşik değiştirilmedi ve bu sayı yeni bir eşiğin güvenli olduğunu kanıtlamaz.

Sözlük eşlemesi: 6718 sözcük eşlendi;
1051 dilsel çözüm önerisi henüz tam ID yoluna bağlanamadı.
Kök/gövde derinliği, tür etiketi, yazım, literal yüzey ve desteklenmeyen işlevler
bu açıkları etkiler. Eşlemeyi tamamlamadan katı uyuşma kapsamını tek başına modelin
kesin doğruluğu diye okumak doğru olmaz. Sonuç **%90+ doğru morfolojik kapsam
iddiasını doğrulamıyor**; önce uyuşmazlık ve eşleme örneklerinin dilsel incelemesi gerekir.

## Teknik sapma ve korunmuş kayıt

İlk altı tahmin kaydedildikten sonra toplayıcı, tek başına UTF-8 karakteri olmayan
bir BPE baytını yazdırırken durdu. Kaydedilmiş altı tahmin korundu; kalan 78 belge
bir kez çalıştırıldı. MORPH yolundaki kesme işaretinin LAYOUT olarak BPE ile
kodlanması hem gösterimde hem referans ID serileştirmesinde düzeltildi.
Dilsel referans ve kanonik anahtarlar değişmedi; yeni eşleme ayrı dosyada saklandı.
İlk eşlemeyle tam yol uyuşması 4815 / 8062
(%59,72); mekanik düzeltmeyle
4869 / 8062 (%60,39).
Bu sapma `collector-revision-freeze.json` içinde açıklanır.

## Dosyalar

- Belge/sözcük inceleme ekranı (yerel kayıt)
- 84 belgenin AI kök–ek referansı (yerel kayıt)
- [Sayısal değerlendirme](results_architecture_p55/evaluation.json)
- Uyuşmazlıklar ve güven kapısı örnekleri (yerel kayıt)
- Sözcük bazında karşılaştırma (yerel kayıt)

Bu küme sonuçları görüldükten sonra model/eşik seçimi için kullanılırsa geliştirme
verisi olarak işaretlenmelidir. Bu tur yeni model, yeniden eğitim, A1 optimizasyonu,
eşik değişikliği veya dış yayın yapılmadı.
