from common import *
native=Native('profile.exe');native.call('init');rows=read(P80/'data/task-eval.json')[:14];out=[];cache=prepared()
for repeat in range(3):
 native.call('reset_profile');t=time.perf_counter()
 for r in rows:
  v=native.call('encode',text=r['text']);assert v['wire']==wire(fuse(cache[r['id']]['space'])).hex()
 elapsed=time.perf_counter()-t;s=native.call('stats');out.append(dict(repeat=repeat,seconds=elapsed,stats=s));print(json.dumps(out[-1]),flush=True)
native.close();write(BASE/'results/detailed-profile.json',dict(status='PASS',runs=out,detail_names=['candidate_materialization_and_codec_checks','rank_scores_and_evidence','selected_metadata','final_decode_roundtrip'],note='Nested timers add small overhead; final benchmark uses uninstrumented kernels.'))