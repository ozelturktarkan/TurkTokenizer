from common import *
import datetime
# Safe alternative after review rejection: record completed measurements only.
# No new experiment is created, authorized, built or started by this script.
control=read(BASE/'results/control-summary.json');steady=read(BASE/'results/steady-summary.json');profile=read(BASE/'results/warm-profile.json');assert control['status']==steady['status']==profile['status']=='PASS'
for version in [P88,P89]:
 old=read(version/'release-receipt.json')
 for rel,wanted in old['files_sha256'].items():assert sha(version/rel)==wanted,(version,rel)
 for path,wanted in old['external_files_sha256'].items():assert sha(Path(path))==wanted,path
summary=dict(stage='P90',status='COMPLETE',engineering='DIAGNOSTIC_PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),control=control,steady=steady,profile_last_warm=profile['runs'][-1]['stats']['deep_profile'],public_default_changed=False,production_binary_changed=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False,next_experiment_status='WAITING_FOR_EXPLICIT_USER_SCOPE_APPROVAL',review_rejections=2,automation_status='PAUSED',interpretation='P88 rebuild matches original. P89 early warm gap disappears with sustained repeats and on same fixed CPU. Exact scheduler/power/allocator cause not identified. Original P89 short-window result retained.')
write(BASE/'summary.json',summary)
report='''# P90 — Tamamlanan sıcak yol tanısı

Üretim motoru değiştirilmedi. Aynı derleyiciyle P88 yeniden derlendi. Eski/yeni P88 sıcak RPC ortancaları 89,10 / 87,78 ms; P89 113,58 ms.

İlk + 20 tekrar ve üç süreç denetiminin son altısında P88 83,42 ms / P89 84,31 ms ölçüldü. Native süreçler aynı mantıksal CPU'ya sabitlenince 110,71 / 110,20 ms oldu. Kısa pencere farkı uzun tekrarda ve ortak CPU'da kayboluyor. Kesin güç/scheduler/allocator nedeni ölçülmedi. Önceki kısa pencere sonucu korunur. Genel sistem ayarları değiştirilmedi.

Son sıcak tanı geçişi: JSON ayrıştırma 20,49 ms; Candidate hazırlama 25,73 ms (codec uygunluğu bunun içinde 8,42); ranking 35,19 ms (bağlam hazırlama 12,46, özellik çıkarma 16,25 dahil). Descriptor 5,05, yerel CRC 1,73, bağlam CRC 4,07 ms. İç içe süreler toplanmaz; tanı yürütücüsü ek maliyet taşır. 56 wire çıktısı sabit girdilerle aynı. Bunlar geliştirme ölçümleridir; bağımsız kalite iddiası değildir.

## Bekleyen kapsam onayı

Sonraki P91 önbellek önerisine ilerleme otomatik onay denetimince iki kez reddedildi. Gerekçe: AGENTS.md'deki A1 döngüsünün kapalı oluşu ve bu özel istisna için açık kullanıcı onayının eksik sayılması. Genel sürekli deney izni yeterli bulunmadı. Kullanıcıya açık kapsam onayı sorusu bırakıldı; yanıt gelmeden bu deney başlatılmayacak. Heartbeat t-rktokenizer-bpe-deney-d-ng-s PAUSED durumuna alındı. Önceden hazırlanmış plan notları bir yürütme yetkisi değildir.

Bu kapanış yalnız tamamlanmış P90 ölçümlerini kaydeder. Yeni deney veya mimari değişiklik başlatmaz. P88/P89 dosyaları makbuzlarına karşı yeniden doğrulandı. Genel BPE üstünlüğü yok, hedef tamamlanmadı; kapalı TEST açılmadı. Ret kararı başka yöntemle aşılmayacak.
'''
with (BASE/'REPORT.md').open('x',encoding='utf8') as f:f.write(report)
note=f'''# P90 — Tanı bitti, sonraki deney için kapsam onayı bekleniyor

Deney `{BASE}`. Önce V diskindeki autonomous-state.json oku. Kullanıcı sürekli deney istemişti; ancak P91'e ilerleme otomatik onay denetimince iki kez reddedildi. Gerekçe AGENTS.md A1 kapalı kuralına bu özel istisna için açık onay gerekliliğiydi. Kullanıcıya request_user_input_async ile açık soru bırakıldı. Yanıt gelmeden P91'i veya aynı engellenen işlemi başka yolla başlatma. Heartbeat t-rktokenizer-bpe-deney-d-ng-s PAUSED. Etkin deney süreci yok. Aktif genel hedef tamamlanmadı.

P90 üretim kodunu değiştirmedi. P88 yeniden derlemesi eski P88'e yakın. P89 kısa sıcak pencere farkı uzun tekrar/aynı CPU denetiminde kayboldu: son altı tekrar 83,42/84,31 ms; aynı CPU 110,71/110,20 ms. Kesin güç/scheduler nedeni ölçülmedi; önceki sonuçlar korunur.

Profil JSON 20,49 ms, Candidate hazırlama 25,73 ms, ranking 35,19 ms (iç içe süreler toplanmaz). Tam tanı kayıtları REPORT.md, summary.json ve results içinde. BPE'ye genel üstünlük ve yeni bağımsız kalite yok. P88/P89 bütünlük doğrulaması geçti. Eski dosyalar korunur, yeni deneyler için V diski tercihidir. Bu devam notu yeni deney izni vermez.
'''
with (ROOT/'DEVAM-NOKTASI-P90.md').open('x',encoding='utf8') as f:f.write(note)
external={str(p):sha(p) for p in [P88/'release-receipt.json',P89/'release-receipt.json',ROOT/'DEVAM-NOKTASI-P90.md']}
files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
write(BASE/'release-receipt.json',dict(stage='P90',status='COMPLETE',engineering='DIAGNOSTIC_PASS',files_sha256=files,external_files_sha256=external,production_binary_changed=False,bpe_overall_superiority_demonstrated=False,next_experiment_status='WAITING_FOR_EXPLICIT_USER_SCOPE_APPROVAL'))
state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(status='WAITING_USER_SCOPE_APPROVAL',last_completed=BASE.name,current_experiment=str(BASE),current_phase='P90 diagnostics sealed; automatic review scope approval pending',active_process=None,automation_status='PAUSED',next_action='Wait for explicit answer to pending scope approval. Do not execute the rejected experiment or bypass review.',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,indent=2),encoding='utf8');os.replace(temp,state_path)
print('P90 DIAGNOSTICS SEALED; NEXT EXPERIMENT PAUSED',sha(BASE/'release-receipt.json'),flush=True)
