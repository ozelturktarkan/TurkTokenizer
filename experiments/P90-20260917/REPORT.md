# P90 — Tamamlanan sıcak yol tanısı

Üretim motoru değiştirilmedi. Aynı derleyiciyle P88 yeniden derlendi. Eski/yeni P88 sıcak RPC ortancaları 89,10 / 87,78 ms; P89 113,58 ms.

İlk + 20 tekrar ve üç süreç denetiminin son altısında P88 83,42 ms / P89 84,31 ms ölçüldü. Native süreçler aynı mantıksal CPU'ya sabitlenince 110,71 / 110,20 ms oldu. Kısa pencere farkı uzun tekrarda ve ortak CPU'da kayboluyor. Kesin güç/scheduler/allocator nedeni ölçülmedi. Önceki kısa pencere sonucu korunur. Genel sistem ayarları değiştirilmedi.

Son sıcak tanı geçişi: JSON ayrıştırma 20,49 ms; Candidate hazırlama 25,73 ms (codec uygunluğu bunun içinde 8,42); ranking 35,19 ms (bağlam hazırlama 12,46, özellik çıkarma 16,25 dahil). Descriptor 5,05, yerel CRC 1,73, bağlam CRC 4,07 ms. İç içe süreler toplanmaz; tanı yürütücüsü ek maliyet taşır. 56 wire çıktısı sabit girdilerle aynı. Bunlar geliştirme ölçümleridir; bağımsız kalite iddiası değildir.

## Bekleyen kapsam onayı

Sonraki P91 önbellek önerisine ilerleme otomatik onay denetimince iki kez reddedildi. Gerekçe: AGENTS.md'deki A1 döngüsünün kapalı oluşu ve bu özel istisna için açık kullanıcı onayının eksik sayılması. Genel sürekli deney izni yeterli bulunmadı. Kullanıcıya açık kapsam onayı sorusu bırakıldı; yanıt gelmeden bu deney başlatılmayacak. Heartbeat t-rktokenizer-bpe-deney-d-ng-s PAUSED durumuna alındı. Önceden hazırlanmış plan notları bir yürütme yetkisi değildir.

Bu kapanış yalnız tamamlanmış P90 ölçümlerini kaydeder. Yeni deney veya mimari değişiklik başlatmaz. P88/P89 dosyaları makbuzlarına karşı yeniden doğrulandı. Genel BPE üstünlüğü yok, hedef tamamlanmadı; kapalı TEST açılmadı. Ret kararı başka yöntemle aşılmayacak.
