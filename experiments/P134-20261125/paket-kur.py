import json,shutil
from pathlib import Path
B=Path(__file__).resolve().parent; E=B.parent; R=E/'P133-R1-20261125'; P=E/'P134-PLAN-20261125'
for d in ['scripts','data/public','data/inputs','data/reference','controls','tests','results','logs','tmp']: (B/d).mkdir(parents=True,exist_ok=True)
def put(name,text):(B/name).write_text(text,encoding='utf-8')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for name in ['matcher.py','evidence_legacy.py','contracts.py','views.py','view_contracts.py','readout.py','model_adapter.py']:
 shutil.copyfile(R/'scripts'/name,B/'scripts'/name)
s=(R/'scripts/common.py').read_text(encoding='utf-8')
s=s.replace('PLAN=EXP/"P133-PLAN-20261125"','PLAN=EXP/"P134-PLAN-20261125";R1=EXP/"P133-R1-20261125"')
s=s.replace('BASE/"BASLAT.cmd",BASE/"DURDUR.cmd",','*sorted(BASE.glob("*.cmd")),')
s=s.replace('"transformers","peft","model_adapter","native"','"transformers","peft","model_adapter"')
put('scripts/common.py',s)
s=(R/'scripts/shape.py').read_text(encoding='utf-8').replace('ARMS=("N","T","F","S","SF")','ARMS=("SF","K","U")');put('scripts/shape.py',s)
s=(R/'scripts/authorization.py').read_text(encoding='utf-8').replace('P133_INFERENCE_NONCE','P134_INFERENCE_NONCE');put('scripts/authorization.py',s)
p=read(P/'protocol.json');p.update(id='P134-SF-ROLE-SCOPE-LEXICAL-CONTRAST-PACKAGE',status='PREPARATION',plan_source=str(P/'protocol.json'))
p['authorization_current']={'plan':True,'working_dataset':True,'runner':True,'native_preparation':True,'agent_model_inference':False,'user_launcher_inference':True,'training':False}
p['implementation']={'tokenizers_version':'0.22.2','launcher_default':'EXPLICIT_INFER_BY_USER_DOUBLE_CLICK','no_auto_resume':True,'training_command':False}
p['executed_now']={'status':'See preparation-receipt.json for completed checks; runtime STATUS.json for later user execution.'}
save(B/'protocol.json',p)
put('README.txt','''P134 — KULLANICI BASLATMALI PILOT

1. BASLAT.cmd dosyasina cift tikla. Yonetici olarak acman gerekmez.
2. Baslangic kontrollerinden sonra mevcut N modeli yuklenir; SF/K/U sirayla calisir.
3. Konsolda TAMAMLANDI gorunene kadar pencereyi acik tut. Cikis kodu 0 olmalidir.
4. Bittiginde bana haber ver. results/SONUC.txt, results/summary.json ve tum cevaplar incelemeye hazir olur.

128 tani + eski 288 regresyon = 416 soru; SF/K/U ve kontrol tekrarlariyla 1.344 model cagrisi. Egitim yapilmaz.
P21, model agirliklari ve eski deneyler degismez. Sahip belirtilmemis bilgisi korunur.

DURUM.cmd: durumu gosterir; model baslatmaz.
KONTROL.cmd: CPU veri/kod kontrolleri; model baslatmaz.
DURDUR.cmd: sonraki model cagrisindan once durdurma istegi. Kismi sonuclar korunur.
BASLAT.cmd --start-check: donanim/kaynak baslangic kontrolu; model yuklemez.
BASLAT.cmd --status: yalniz durum. --train desteklenmez.

Hata halinde pencere acik kalir; gorunen hatayi bana ilet. logs/console.log ve controls/last-error.json saklanir.
Ikinci tiklama calisan isi kopyalamaz. Sonuc/kismi sonuc veya STOP varsa uzerine yazmaz; otomatik yeniden baslatmaz.
Pencereyi zorla kapatmak yerine DURDUR.cmd kullan; konsolda Ctrl+C de durdurma istegidir.
Arka planda gizli egitim/izleyici/acik terminal disinda bir devam islemi yoktur.

Yeni tani verisi bilinen hatadan turetilmis ajan taslagidir; bagimsiz basari kumesi veya insan gold degildir.
SF donmus referans; K kisa sahiplik-sorusu kurali; U ayni token uzunlugunda genel hatirlatma kontrolu.
U anlamsiz plasebo degildir. Girdi degisimi ile sozcuk karsitlari ayri raporlanir.
''')
launcher='''@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "P134_PY=V:\\TurkTokenizer\\Deneyler\\hf-runtime-v1\\venv\\Scripts\\python.exe"
if not exist "%P134_PY%" (
  echo HATA: Python bulunamadi: "%P134_PY%"
  pause
  exit /b 1
)
echo P134 - SF / K / U - 416 soru - 1344 model cagrisi - EGITIM YOK
if "%~1"=="" (
  "%P134_PY%" -B -u -X utf8 "%~dp0scripts\\run.py" --infer
) else (
  "%P134_PY%" -B -u -X utf8 "%~dp0scripts\\run.py" %*
)
set "P134_EXIT=%ERRORLEVEL%"
echo.
echo P134 cikis kodu: %P134_EXIT%
echo Pencere acik tutuluyor. Hata varsa yukaridaki mesaji ve logs\\console.log dosyasini ilet.
pause
exit /b %P134_EXIT%
'''
(B/'BASLAT.cmd').write_bytes(launcher.replace('\n','\r\n').encode('ascii'))
for name,flag in [('DURUM','status'),('KONTROL','check'),('DURDUR','stop')]:
 (B/(name+'.cmd')).write_bytes(('@echo off\r\ncall "%~dp0BASLAT.cmd" --'+flag+'\r\nexit /b %ERRORLEVEL%\r\n').encode('ascii'))
save(B/'STATUS.json',{'phase':'PREPARING','model_predictions':0,'optimizer_steps':0})
print('P134 package skeleton created; model not invoked.')