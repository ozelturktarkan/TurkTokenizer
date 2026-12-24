import itertools,random,unicodedata,re
T=chr(96)
def edge_cases():
 yield ""
 for size in range(1,7):
  for xs in itertools.product([T,"a","\n","\r","~"," "],repeat=size):yield "".join(xs)
 for indent in [""," ","  ","   ","    ","\t"," \t","\t\t\t","\t\t\t\t"]:
  for fence in [T,"~"]:
   for width in [2,3,4,5,7]:
    for newline in ["","\n","\r\n","\r"]:
     opening=indent+fence*width+"lang"+newline
     yield opening
     for closing in [fence*2,fence*3,fence*4,fence*7," "+fence*width,"   "+fence*width,"    "+fence*width,fence*width+" x",fence*width+"\t",("~" if fence==T else T)*width]:
      yield "önce\n"+opening+"ev\n"+closing+"\nson"
 for a in range(1,8):
  for b in range(1,8):
   for body in ["a","a b","\n","\r","a\r\nb","\u2028a","http://x",T,""]:
    for tail in ["","a"+T*2," "+T+"b"+T,T*3+"\nz"]:
     yield T*a+body+T*b+tail
 whitespace=[chr(cp) for cp in range(0x110000) if chr(cp).isspace()]
 for prefix in ["http://","https://","HTTP://","HtTp://","httpſ://","HtTpſ://","www.","WWW.","hTtP://","httP://"]:
  for body in ["","x",".","..","a!?","a)","a])","a)]","a))]","(a))","[a]))","{a}}","a/'b","a/\"b","a“b","a”b","a<b","a>b","a@b.c","http://x","a"+T+"x"+T]:
   yield prefix+body
   for gap in [" ","\n","\r\n","\u001c","\u00a0","\u2028"]:yield "("+prefix+body+gap+"son)."
 for space in whitespace:
  for raw in ["(ev)","Dr.","A.B.'nin","1. ev","1."+space+"ev","ev,iş","ev\u0307","a@b.c","http://x",T+"a"+T,"Türkçe-İngilizce"]:
   yield "ev"+space+raw+space+"iş"
 for local in ["a","a.b","a..","+","-",".","_","ç","١","²","Ⅷ","a\u0307"]:
  for host in ["b.c","b.c.d","b..c","b.","b","b.c_","b.c-","b.c@d.e","b.+c","_.-","b.ç","b.١","b.²","b.Ⅷ","b.\u0307"]:
   yield local+"@"+host
 for head in ["0","12","１２","١٢","२३","²","Ⅷ","½","%12","%١٢","%%12","12.34","1,2:3/4","A.B.","A.B.C.","Ç.Ğ.İ.","𝔄.B."]:
  for tail in ["",".",". a",".A",".\tél","'nin","’nin","'²x","'١x","'Ⅷ","'_x","'\u0307","a","_x","\u0307","..ev"]:
   yield head+tail
 for a in ["A","a","İ","ı","ǅ","Ⅰ","Ⓐ","𝔄","_","1","\u0307"]:
  for sep in ["-","‐","‑","'","’","''","_","\u200b",".",":"]:
   for b in ["B","b","Ü","ǅ","Ⅰ","1","\u0307"]:yield a+sep+b
 # Deliberate overlap and exact-adjacency cases; reason ordering is significant.
 for n in [127,128,129,130,255,256,257]:
  long="a"*n
  for text in [long,T+long+T,T*3+long+T*3,T*3+long+T*3+"\nnext",long+"http://x","http://"+long,long+T+"x"+T,T+"a"+T+T+"b"+T]:
   yield text
 for text in [T*3+"a"+T*3+"\n"+T*3,"\r"+T*3+"\nx","\u2028"+T*3+"\nx","http://"+T+"x"+T,T*3+"\nhttp://x\n"+T*3+" trailing",T*3+"\r","\n"+T*3+"\r"]:
  yield text
def property_context_cases(ranges):
 points=set()
 for a,b,_ in ranges:
  for cp in [max(0,a-1),a,b,min(0x10ffff,b+1)]:
   if not 0xD800<=cp<=0xDFFF:points.add(cp)
 for cp in sorted(points):
  c=chr(cp)
  for text in ["a"+c+"b","12"+c+"a","A"+c+"B","A.B.'"+c,"a@b."+c,"http"+c+"://x"]:yield text
def random_cases():
 rng=random.Random(75)
 atoms=["ev","İstanbul","a","A","i","ı","İ","ǅ","١","²","Ⅷ","½","\u0307","_","'","’","-","‐","‑",".",",",":","/","%","@","+","(",")","[","]","{","}","<",">",'"',"“","”"," ","\t","\n","\r","\r\n","\u001c","\u00a0","\u200b","\u2028","🙂",T,T*2,T*3,T*5,"~","~~~","http://","https://","HTTP://","httpſ://","www.","a@b.c","A.B.","12.34","1. "]
 for _ in range(20000):
  yield "".join(rng.choice(atoms) for _ in range(rng.randrange(0,28)))
def stress_cases():
 for n in [127,128,129,130,255,256,257,4096,16384]:
  yield "a"*n
  yield ("🙂"*n)
 yield "a "*8192
 yield ("!,:;? "*2731)[:16384]
 yield T*3+"\n"+("a "*8192)+"\n"+T*3
 yield "\n".join("   "+T*3+("x" if i%3==0 else "") for i in range(1024))
 yield ("a@b.c http://x A.B.'nin 12. ev\n"*400)
