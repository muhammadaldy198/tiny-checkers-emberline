# Emberline checkers: fixed-node negamax + TT.
import os,json,random,urllib.request as U
Q=[(r,2*k+(r&1)) for r in range(8)for k in range(4)]
I={q:i for i,q in enumerate(Q)}
ST=[];JU=[]
for r,f in Q:
 s=[];j=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  m=I.get((r+dr,f+df));s.append(m);j.append(I.get((r+2*dr,f+2*df))if m is not None else None)
 ST.append(s);JU.append(j)
NM=["abcdefgh"[f]+str(r+1)for r,f in Q]
AV=[0,3,6,10,15,22,32,0]
PS=[AV[r]+(5 if r==0 else 0)+(4 if 2<=f<=5 and 2<=r<=5 else 0)for r,f in Q]
KS=[(3-abs(3.5-f))*2+(3-abs(3.5-r))for r,f in Q]
V=[[0]*32 for _ in range(5)]
for i in range(32):
 V[3][i]=100+PS[i];V[4][i]=140+KS[i];V[1][i]=-(100+PS[31-i]);V[0][i]=-(140+KS[i])
G=random.Random(12345)
ZB=[[G.getrandbits(64)for _ in range(32)]for _ in range(5)];ZS=G.getrandbits(64)
TT={};ND=0;BD=20000
def dfs(b,s,p,kg,ds,pos,path,taken,out):
 ex=0
 for d in ds:
  mid,land=ST[pos][d],JU[pos][d]
  if mid is None or land is None:continue
  if b[mid]*s<0 and b[land]==0:
   ex=1;vic=b[mid];b[mid]=0;b[pos]=0
   cr=(not kg)and Q[land][0]==(7 if s==1 else 0)
   b[land]=2*s if cr else p
   if cr:out.append((tuple(path+[land]),tuple(taken+[mid])))
   else:dfs(b,s,p,kg,ds,land,path+[land],taken+[mid],out)
   b[land]=0;b[pos]=p;b[mid]=vic
 if not ex and taken:out.append((tuple(path),tuple(taken)))
def gen(b,s):
 caps=[]
 for i in range(32):
  p=b[i]
  if p*s>0:dfs(b,s,p,abs(p)==2,(0,1,2,3)if abs(p)==2 else(0,1)if s==1 else(2,3),i,[i],[],caps)
 if caps:return caps,1
 mv=[]
 for i in range(32):
  p=b[i]
  if p*s>0:
   for d in((0,1,2,3)if abs(p)==2 else(0,1)if s==1 else(2,3)):
    j=ST[i][d]
    if j is not None and b[j]==0:mv.append(((i,j),()))
 return mv,0
def app(b,s,mv,h):
 path,caps=mv;p=b[path[0]];h^=ZB[p+2][path[0]];b[path[0]]=0;taken=[]
 for c in caps:
  v=b[c];taken.append(v);h^=ZB[v+2][c];b[c]=0
 np=2*s if abs(p)==1 and Q[path[-1]][0]==(7 if s==1 else 0)else p
 b[path[-1]]=np;h^=ZB[np+2][path[-1]]^ZS
 return(p,taken),h
def und(b,mv,sv):
 path,caps=mv;p,taken=sv;b[path[-1]]=0;b[path[0]]=p
 for c,v in zip(caps,taken):b[c]=v
def ev(b):
 sc=n=0
 for i in range(32):
  p=b[i]
  if p:sc+=V[p+2][i];n+=1
 return sc+sc//8 if n<14 else sc
class Ab(Exception):pass
def sr(b,s,dep,al,be,ply,h):
 global ND;ND+=1
 if ND>BD:raise Ab
 moves,isc=gen(b,s)
 if not moves:return-100000+ply,None
 if dep<=0 and not isc:return s*ev(b),None
 ent=TT.get(h);tm=None
 if ent:
  tm=ent[3]
  if ent[0]>=dep:
   val,fl=ent[1],ent[2]
   if fl==0:return val,tm
   if fl==1 and val>al:al=val
   elif fl==2 and val<be:be=val
   if al>=be:return val,tm
 def sco(mv):
  v=100000 if mv==tm else 0
  for c in mv[1]:v+=1000+abs(b[c])*100
  if abs(b[mv[0][0]])==1 and Q[mv[0][-1]][0]in(0,7):v+=500
  return-v
 moves.sort(key=sco)
 best,bmv,a0=-10**9,moves[0],al
 for ix,mv in enumerate(moves):
  sv,h2=app(b,s,mv,h)
  try:
   if ix==0:val=-sr(b,-s,dep-1,-be,-al,ply+1,h2)[0]
   else:
    val=-sr(b,-s,dep-1,-al-1,-al,ply+1,h2)[0]
    if al<val<be:val=-sr(b,-s,dep-1,-be,-al,ply+1,h2)[0]
  except Ab:
   und(b,mv,sv);raise
  und(b,mv,sv)
  if val>best:best,bmv=val,mv
  if val>al:al=val
  if al>=be:break
 TT[h]=(dep,best,2 if best<=a0 else 1 if best>=be else 0,bmv)
 return best,bmv
def choose(b,s):
 global ND
 moves,_=gen(b,s)
 if len(moves)==1:return moves[0]
 ND=0
 if len(TT)>120000:TT.clear()
 h=ZS if s<0 else 0
 for i in range(32):
  if b[i]:h^=ZB[b[i]+2][i]
 bmv=moves[0];dep=1
 while dep<40:
  try:val,mv=sr(b,s,dep,-10**9,10**9,0,h)
  except Ab:break
  if mv:bmv=mv
  dep+=1
 return bmv
URL=os.environ["MAKEFUN_ENV_URL"].rstrip("/")
def post(path,obj):
 req=U.Request(URL+path,data=json.dumps(obj).encode(),headers={"Content-Type":"application/json"})
 with U.urlopen(req)as r:return json.load(r)
while True:
 g=post("/game",{})
 if g.get("status")=="done":break
 while g.get("status")=="your_move":
  pos=g["position"].split()
  mp={".":0,"b":1,"B":2,"w":-1,"W":-2}
  b=[mp[c]for c in pos[0]]
  s=1 if pos[1]=="b"else-1
  mv=choose(b,s)
  name="".join(NM[i]for i in mv[0])
  if name not in g["legal_moves"]:name=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":name})
