from panel_common import *
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]),True)
 else:
  order=[['4','8'],['8','4'],['4','8']];write(BASE/'results/diagnostic-order.json',order)
  for i,arms in enumerate(order):
   for arm in arms:
    subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW);print('DIAGNOSTIC',i,arm,'PASS',flush=True)
