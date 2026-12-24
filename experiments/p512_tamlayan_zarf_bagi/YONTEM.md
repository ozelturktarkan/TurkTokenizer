# P512 · Yöntem

## Tek koşuda üç ölçüm

1. P511’in dondurulmuş otomatik kişi ipucu başlangıç değeridir.
2. Yakınlık karşılaştırmasında soldaki sözcüğün son olayı ilgi olan bir ad, özel ad veya zamir okuması varsa ve hedefte kişi çifti bulunuyorsa üçüncü tekil önerilir. Yakın kişi zamiri ile “kendi” için eski ipucu esas alınır. İlgi yoksa da önceki ipucu korunur.
3. [P512 kuralı](bag.py) dış ilgi, hedefin türü, rakip hâller ve sağdaki fiilimsi kanıtını birlikte inceler. Kural, 231 konumun tümünde aynı biçimde uygulanır. Diğer 576 adres yalnız eski seçimlerin korunması ve kapsam denetimi içindir.

[Tarama](izler.py) P511’in otomatik izini ve kişi çiftlerini, solda beş ve sağda iki sözcüğe kadar ham TRAIN bağlamını, P508’in tam aday listelerini kullanır. Hedef sözcüğe özel bir zarf kuralı yoktur. Eksik komşu için aday uydurulmaz. Hedef adaylarının P510 ile eşitliği aranır. Konum adresi cümleyi bulmak içindir. Alt grup bilgisi, kaynak, eski seçici kararı ve ajan notları yeni kişi kuralına verilmez. [Ölçüm](olcum.py) ancak tarama izi ve girdilerin özetleri kaydedildikten sonra bunları eşler.

## Bağ kararı

- “Dosyanın” gibi bir sözcüğün ad okumaları farklı iç iyelikler taşısa da dışta ilgi eki ortak olabilir. “Satırın” gibi yalın iyelikle ilginin yarıştığı durumda yakındaki belirleyici veya izleyen eylem gibi ek kanıt aranır. Yalın ad, ilgeç ve başka hâl rakipleri ayrıca kaydedilir.
- Hedefte eksiz zarf adayı ve solda olası ilgi varsa bitişiklikten kişi çıkarılmaz. Sağda uyumlu fiilimsi varsa bağ o konuma aday gösterilebilir. Zarf adayı tek başına kesin tür kararı sağlamaz.
- Sağda eylem adı veya sıfat-fiil olayından sonra isteğe bağlı adlaşma, iyelik ve varsa dış hâl aranır. Son tür ad olmalıdır. Üçüncü tekile rakip kişi veya çekimli fiil okuması varsa sağ baş belirsiz kalır. Arada en çok bir zarf, sıfat veya yönelme hâlinde ad geçilebilir. Noktalama, bağlaç, eksik aday, başka tamlayan ve çekimli eylem üzerinden atlanmaz.
- Hedef adın kendisi ilgi eki taşıyorsa “klasörün sahipliğinin alınmasını” gibi zincirler mümkündür. Dış ilgi yoksa ve sağ baş da mümkünse yeni kişi önerisi ertelenir. Eski olumlu ipuçları zarf denetimi dışında korunur. Önceki kişi zamirinin kapsamı belirsizken yeni bir ad bağı kurulmaz.
- Yeni yakın ad önerisi için iki kişide de aynı hâlle biten özgün ad yolu ve tek bir iyelik-hâl dizisi aranır. Önceki kişi çiftlerinde ek sırası, ara türler ve son tür P511’de sabitlendi. [P420](../p420_tamlayan_turu_kisi/uyum.py) ve [P444](../p444_rakip_tamlayan/bag.py) çalışmalarındaki tür, kişi ve kapsam ayrımı bu deneye uyarlandı.

## Paydalar ve sınırlar

P511’de ana grupta doğrudan dayanağı olmayan bir öneri ve 45 çekimserlik vardı. 185 karşılaştırmada 10 uyum, 10 uyuşmazlık ve 165 çekimserlik vardı. Geçişler aynı adreslerde sayılır. Eski uyum kaybı ve yeni uyuşmazlık ayrı ölçülür. Koruma grubu diğer gruplarla kesişir. 69 eski doğru anahtar ve 89 dolu seçim sabit kalır. Çelişki ve doğrudan dayanağı olmayan ipuçları bu seçimlerden ayrı raporlanır.

Kişi uyuşması yalnız bağlı ad görünümüyle karşılaştırmadır. 37 belirsizliğin 34’ünde bağlı kaynak üçüncü tekil, üçünde doğrudan karşılaştırma yoktur. Böyle bir grupta üçüncü kişiye sık yönelmek yanıltıcı olabilir. On zarf kaydı ayrıca izlenir. İlerideki fiilimsi için bağımsız bağ etiketi bulunmuyor. Ajan notları (yerel kayıt) insan etiketi veya başarı ölçüsü sayılmaz.

P21 ve 345.127 kimlik sabittir. P503 eğitim kararı (yerel kayıt) sürüyor. Deney TRAIN üzerinde iç geliştirme incelemesidir. Model puanlama, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yoktur.
