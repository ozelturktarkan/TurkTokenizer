from panel_common import *
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:
  order=[['4','8'] if i%2==0 else ['8','4'] for i in range(6)]
  for i in [0,2,4]:order[i].insert((i//2)%3,'bpe')
  write(BASE/'results/timing-order.json',order)
  for i,arms in enumerate(order):
   for arm in arms:
    subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW);print('TIMING',i,arm,'PASS',flush=True)
