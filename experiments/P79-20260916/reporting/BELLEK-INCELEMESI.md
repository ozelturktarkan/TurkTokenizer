# P79 bellek incelemesi — statik dosya ve eşleme bulgusu

P79 v1 regresyonu sırasında salt okunur kontrol:
- P78 exe 1.075.712 bayt; P79 exe 1.184.256 bayt. Artış 108.544 bayt = 106 KiB.
- P78 PE image size 1.089.536; P79 1.200.128 bayt.
- P79 import listesine eklenen tek DLL: bcryptprimitives.dll.
- Çalışan P79 v1 sürecinde (PID 30004) bu DLL'nin ModuleMemorySize değeri 704.512 bayt = 688 KiB.

Bunlar RSS ayrıştırması değildir. ModuleMemorySize eşlenen sanal imaj boyutudur; fiziksel yerleşik sayfa sayısını göstermez. Exe büyümesini veya DLL boyutunu toplam RSS farkından birebir düşmek doğru değildir.
P79 yeni seen kümesinde standart HashSet kullanır. Ek DLL yüklemesiyle bağlantı olasılığı bir sonraki incelemede araştırılabilir; bu deneyde hash stratejisi değiştirilmedi ve bu not nedenselliği kanıtlamaz.
Arama geçmişleri işlem sonunda serbest kalıyor; bu tek başına allocator'ın bütün sayfaları işletim sistemine döndürdüğü anlamına gelmez.

Ağırlıklar 4 MiB f32 olarak aynı kaldı. Kullanıcının bit paketleme/yeniden kurma yapmama kararı geçerlidir.
Ölçümler: binary-accounting.json; inceleme aracı: binary_accounting.py.
