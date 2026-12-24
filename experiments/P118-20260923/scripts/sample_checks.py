from common import *
import numpy as np
def mix(z):
 mask=(1<<64)-1;z=(z+0x9e3779b97f4a7c15)&mask
 z=((z^(z>>30))*0xbf58476d1ce4e5b9)&mask
 z=((z^(z>>27))*0x94d049bb133111eb)&mask
 return z^(z>>31)
def selection(seed,count):
 total=0;xor=0
 with np.errstate(over='ignore'):
  for start in range(0,count,1000000):
   z=np.arange(start,min(start+1000000,count),dtype=np.uint64)^np.uint64(mix(seed))
   z+=np.uint64(0x9e3779b97f4a7c15)
   z=(z^(z>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
   z=(z^(z>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
   z^=z>>np.uint64(31);chosen=z[(z&np.uint64(127))==0]
   total+=len(chosen)
   if len(chosen):xor^=int(np.bitwise_xor.reduce(chosen))
 return total,f'{xor:016x}'
def check_sample(s,attempts=None,seed=None):
 c=s['stage_calls'];t=s['terminals'];e=s['error_stages'];n=s['samples']
 assert len(c)==10 and len(t)==9 and len(e)==11
 assert sum(t)==n and sum(e)==t[7] and t[8]==e[10]==0,s
 assert sum(s['stage_ns'])+s['residual_ns']==s['root_ns']
 assert c[0]==n
 assert c[1]==n-t[0]-t[1]-e[0]
 assert c[2]==c[1]-e[1]
 assert c[3]==c[2]-e[2]
 assert c[4]==c[3]-e[3]
 assert c[5]==c[4]-t[2]-e[4]
 assert c[6]==c[5]-t[3]-e[5]
 assert c[7]==c[6]-t[4]-e[6]
 assert c[8]==c[7]-e[7]
 assert c[9]==c[8]-t[5]-e[8]
 assert t[6]==c[9]-e[9]
 assert s['actual_licensed_calls']<=c[6]
 if attempts is not None:assert s['attempts']==attempts,(s['attempts'],attempts)
 if seed is not None:assert s['seed']==seed
 assert selection(s['seed'],s['attempts'])==(n,s['selection_xor_hex'])
 return True
