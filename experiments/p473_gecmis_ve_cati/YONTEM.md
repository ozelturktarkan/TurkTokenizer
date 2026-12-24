# P473 · Geçmiş olay, ettirgen, edilgen ve dönüşlü

## Örnekler ve sayım

P472 incelemesiyle sabitlenen 40 ayrı TRAIN cümlesinin her birinde bir hedef var. Bunların 36’sı ranker_fit, ikisi fit ve ikisi assessment grubundan. Tümü geliştirme verisi. P298, P343, P353, P364, P414 ve P435 kayıtlarından yararlanıldı. İlişki beklentileri ajan taslağıdır.

| Dal | Ana konum | Aranan kanıt |
|---|---:|---|
| K09.4 | 6 | Üç “duydun”, “kaldı”, “sevdim”, “düşündüm” için eylem, geçmiş zaman, kişi ve yerel ipucu |
| K17.1 | 8 | Ettirgen eylem, etkilenen öge ve üçüncü kişide açık ettiren |
| K17.2 | 8 | Beş çekimli edilgen ve üç iyelikli yan cümlede etkilenen öge |
| K17.3 | 8 | Dört giyinme, üç hazırlanma ve bir kendi hareketini anlatan zarf-fiil |

Ana payda 30. K09.4 için ayrıca 21 konumda görülen geçmiş zaman yolu aranır. Bu 21 konumun altısı doğrudan geçmiş grubu, 15’i çatı grubundadır. K17.1’de altı, K17.2’de beş, K17.3’te dört örtüşme var. Ortak başarı için aynı tercih yolunun hem geçmiş hem çatı kararını desteklemesi ve ilişkinin uyması gerekir. Kalan dokuz ana konumda beklenmedik geçmiş önerileri ayrıca sayılır.

On karşı örnek beş yalın kıpırda- biçimi, üç koşul, “kalayım” ve “olanaksızdı” kayıtlarıdır. Beklenmeyen çatı veya geçmiş önerisi aynı konum için bir kere sayılır. Diğer sözcüklere yapılan öneriler puanlanmadan saklanır. P416’nın üç yazım ve 52 eski aday eksikliği adresi dışarıda kalır.

## Öneri ve ölçüm

Tarama, girdilerdeki (yerel kayıt) sözcükleri P21’in sabit metin sınırlarıyla hizalar. P453 önbelleği ve gerektiğinde donmuş P21 kullanılır. Karar kodu hedefleri ve kaynak etiketini okumaz. P416 kuralları yalnız öneriyi destekleyen mevcut yolları işaretler. Çekimli eylemde TAM_PAST ile ek-fiilin COP_PAST yolu ayrı tutulur. Üç “duydun” için P298’in fiil tercihi ve arşiv yolu ayrı ölçülür. “Düşürüleceği” örneğinde ettirgenden sonra edilgen eki gelir. Son çatı dış ilişkiyi belirler.

İlk adres dala göre soru parçacığı, komşu dayanak, nesne, etkilenen, özne veya duruş eylemi olabilir. “Pırıl pırıl” tarzı destekler. Açık özne olmayan kişi çekiminde adres boş kalabilir. Üçüncü kişi ettirgeninde ayrıca ettirenin konumu aranır. Yer tamlaması ve virgüller arasındaki zaman öbeği için ayrı yapay kontroller vardır. Kök kümeleri ve sınırlı arama aralıkları bu deneyin varsayımlarıdır.

Tam ilişki uyumu için dal, alt tür, kişi ve beklenen adreslerin tümü aranır. İşaretlenen adreste tamamlanmış en az bir aday bulunması o adresin doğru çözümünü kanıtlamaz. “Mozglyakov” gibi adaysız bir adın adresi bulunsa bile eksik destek ayrıca işaretlenir. Hedefte ekin varlığı, ilişkiyle uyumlu yol, tek yol ve mevcut tercih yoluyla uyum ayrı sayaçlardır. “Kıpırdanmaksızın” için P414’teki bağlamsal yorum izlenir. Dönüşlü tercih atanmadı. Teknik edilgen yol dönüşlü başarıya yazılmaz.

## P472 karşılaştırması

Ayrı 723 birimde kayıtlı kararlar üzerinden 31 eşleşme, üç açık ana konum, dokuz K16.2 ve altı karşı örnek izlenir. Çoğul adın ardından yargı geldiğinde “ortamlar” ve “insanlar” gibi başların atlanması denetlenir. Yalnız türetilmiş geniş zaman sıfat-fiili rakibi olan çoğul adlardaki ek öneriler ayrıca izlenir. Eksik “Euro'nun” ilgi adayı için oran öbeği ve kesmeli yüzey en fazla kısmi adres sağlar. Önceki koşunun kayıtları korunur.

Eğitim, kalibrasyon, üretim uygulaması, etiket değişikliği ve kapalı TEST yok. [Önceki inceleme](../p472_yuklem_niteleme/KOSU-INCELEMESI.md) · Beklentiler (yerel kayıt)
