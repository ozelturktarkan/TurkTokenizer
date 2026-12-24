from memory import *
import ctypes as ct,statistics as st,datetime
k=ct.WinDLL('kernel32',use_last_error=True)
k.OpenProcess.argtypes=[ct.c_uint32,ct.c_int,ct.c_uint32];k.OpenProcess.restype=ct.c_void_p
k.GetProcessAffinityMask.argtypes=[ct.c_void_p,ct.POINTER(ct.c_size_t),ct.POINTER(ct.c_size_t)];k.GetProcessAffinityMask.restype=ct.c_int
k.SetProcessAffinityMask.argtypes=[ct.c_void_p,ct.c_size_t];k.SetProcessAffinityMask.restype=ct.c_int
k.CloseHandle.argtypes=[ct.c_void_p]
def affinity(pid,fixed):
 h=k.OpenProcess(0x0600,False,pid)
 if not h:raise ct.WinError(ct.get_last_error())
 try:
  process=ct.c_size_t();system=ct.c_size_t()
  if not k.GetProcessAffinityMask(h,ct.byref(process),ct.byref(system)):raise ct.WinError(ct.get_last_error())
  chosen=process.value&-process.value
  if fixed and not k.SetProcessAffinityMask(h,chosen):raise ct.WinError(ct.get_last_error())
  return dict(allowed_mask=process.value,system_mask=system.value,fixed_mask=chosen if fixed else None)
 finally:k.CloseHandle(h)
def worker(arm,mode,run):
 exe=P88/'bin/fast.exe' if arm=='p88' else P89/'bin/fast.exe';rows=read(P80/'data/task-eval.json')[:14];cache=prepared();expected={r['id']:wire(fuse(cache[r['id']]['space'])).hex() for r in rows};n=Native(str(exe));pin=affinity(n.p.pid,mode=='fixed');n.call('init');runs=[]
 for repeat in range(21):
  n.call('reset_profile');t=time.perf_counter()
  for row in rows:
   out=n.call('encode',text=row['text']);assert out['wire']==expected[row['id']]
  runs.append(dict(repeat=repeat,rpc_seconds=time.perf_counter()-t,stats=n.call('stats')))
 n.close();write(BASE/'results'/f'steady-{arm}-{mode}-{run}.json',dict(arm=arm,mode=mode,run=run,affinity=pin,runs=runs))
def run():
 state_path=BASE.parent/'autonomous-state.json';state=read(state_path);state.update(current_phase='P90 warm steady/affinity diagnosis',active_process=dict(driver_pid=os.getpid(),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));temp=state_path.with_suffix('.new');temp.write_text(json.dumps(state,indent=2),encoding='utf8');os.replace(temp,state_path)
 arms=[('p88','default'),('p89','default'),('p88','fixed'),('p89','fixed')]
 for i in range(3):
  for arm,mode in arms[i:]+arms[:i]:subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,mode,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 result={}
 for arm,mode in arms:
  rr=[read(BASE/'results'/f'steady-{arm}-{mode}-{i}.json') for i in range(3)];first=[x for r in rr for x in r['runs'][1:4]];last=[x for r in rr for x in r['runs'][-6:]]
  result[arm+'_'+mode]=dict(early_warm=st.median(x['rpc_seconds'] for x in first),steady_warm=st.median(x['rpc_seconds'] for x in last),steady_phases=[st.median(x['stats']['phase_seconds'][i] for x in last) for i in range(5)],affinity=[r['affinity'] for r in rr])
 write(BASE/'results/steady-summary.json',dict(status='PASS',results=result,note='Additional diagnosis for systematic warm difference; native child affinity only. Does not change user-wide power settings or previous benchmark results.'))
 state=read(state_path);state.update(current_phase='P90 warm diagnosis complete; choose optimization from profile',active_process=None,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());temp.write_text(json.dumps(state,indent=2),encoding='utf8');os.replace(temp,state_path)
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],sys.argv[2],int(sys.argv[3]))
 else:run()
