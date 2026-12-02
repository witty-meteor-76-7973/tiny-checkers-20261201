import json,os,sys,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
N=[[-1]*4 for _ in range(32)];J=[[-1]*4 for _ in range(32)];R=[i//4 for i in range(32)];F=[(i%4)*2+i//4%2 for i in range(32)]
for i in range(32):
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r,f=R[i]+a,F[i]+b
  if 0<=r<8 and 0<=f<8:N[i][d]=r*4+f//2
  r,f=R[i]+2*a,F[i]+2*b
  if 0<=r<8 and 0<=f<8:J[i][d]=r*4+f//2
BUD=5000;ND=0
DR=((0,1),(0,1,2,3),(2,3),(0,1,2,3))
def jmp(b,i,p,pa,ca,out):
 f=0
 for d in DR[p-1]:
  j=J[i][d];m=N[i][d]
  if j>=0 and b[m] and (b[m]-1)//2!=(p-1)//2 and not b[j]:
   f=1;q=b[m];b[i]=0;b[m]=0;b[j]=p
   if p==1 and j>=28 or p==3 and j<4:out.append((pa+(j,),ca+(m,)))
   else:jmp(b,j,p,pa+(j,),ca+(m,),out)
   b[i]=p;b[m]=q;b[j]=0
 if not f and len(pa)>1:out.append((pa,ca))
def gen(b,s):
 c=[]
 for i,p in enumerate(b):
  if p and (p-1)//2==s:jmp(b,i,p,(i,),(),c)
 if c:c.sort(key=lambda m:-len(m[1]));return c
 m=[]
 for i,p in enumerate(b):
  if p and (p-1)//2==s:
   for d in DR[p-1]:
    j=N[i][d]
    if j>=0 and not b[j]:m.append(((i,j),()))
 return m
def ev(b):
 s=0;n=0;m=0
 for i,p in enumerate(b):
  if p:
   n+=1;m+=(100 if p in(1,3) else 155)*(1 if p<3 else -1)
  if p==1:s+=100+R[i]*5+(8 if i<4 else 0)
  elif p==2:s+=155+(4 if 13<=i<=18 else 0)
  elif p==3:s-=100+(7-R[i])*5+(8 if i>=28 else 0)
  else:
   if p==4:s-=155+(4 if 13<=i<=18 else 0)
 return s+m*(24-n)//48
def app(b,pa,ca):
 q=b[pa[0]];b[pa[0]]=0
 for m in ca:b[m]=0
 b[pa[-1]]=q
 if q==1 and pa[-1]>=28:b[pa[-1]]=2
 if q==3 and pa[-1]<4:b[pa[-1]]=4
def qse(b,s,a,be,nc):
 global ND
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return -9999
 v=ev(b) if s==0 else -ev(b)
 if v>=be:return be
 if v>a:a=v
 for pa,ca in ms:
  if not ca:break
  ND+=1
  if ND>BUD:raise TimeoutError
  c=b[:];app(c,pa,ca);v=-qse(c,1-s,-be,-a,0)
  if v>=be:return be
  if v>a:a=v
 return a
def sea(b,s,d,a,be,nc):
 global ND
 ND+=1
 if ND>BUD:raise TimeoutError
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return -9999-d
 if d==0:return qse(b,s,a,be,nc)
 if not ms[0][1]:ms.sort(key=lambda m:-(R[m[0][-1]] if s==0 else 7-R[m[0][-1]]))
 for pa,ca in ms:
  c=b[:];app(c,pa,ca);v=-sea(c,1-s,d-1,-be,-a,0 if ca else nc+1)
  if v>=be:return be
  if v>a:a=v
 return a
def parse(t):
 f=t.split();b=[0]*32
 for i,ch in enumerate(f[0]):b[i]={'b':1,'B':2,'w':3,'W':4}.get(ch,0)
 return b,0 if f[1]=='b' else 1,int(f[2])
def sqs(m):return [(int(m[i+1])-1)*4+(ord(m[i])-97)//2 for i in range(0,len(m),2)]
def cap(pa):
 o=[]
 for x,y in zip(pa,pa[1:]):
  if abs(R[x]-R[y])==2:o.append(((R[x]+R[y])//2)*4+((F[x]+F[y])//2)//2)
 return tuple(o)
def choose(pos,legal):
 global ND
 if len(legal)==1:return legal[0]
 b,s,nc=parse(pos);best=legal[0]
 for d in range(1,9):
  ND=0;bv=-10**9;bm=best
  try:
   for m in [best]+[x for x in legal if x!=best]:
    pa=sqs(m);c=b[:];app(c,pa,cap(pa));v=-sea(c,1-s,d-1,-10**9,-bv,0 if cap(pa) else nc+1)
    if v>bv:bv=v;bm=m
  except TimeoutError:break
  best=bm
 return best
def post(p,body):
 r=u.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with u.urlopen(r) as x:return json.load(x)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
