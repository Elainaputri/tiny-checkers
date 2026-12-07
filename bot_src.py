import json
import os
import urllib.request as U

import os
i=(1<<64)-1
d=0x0101010101010101
f=0x8080808080808080
e=0x0303030303030303
g=0xC0C0C0C0C0C0C0C0
v=0x00000000000000FF
w=0xFF00000000000000
C="bbbbbbbbbbbb........wwwwwwwwwwww b 0"
h="abcdefgh"
def bn(bR):
 bN,bL,bx=bR.split()
 V=T=cj=ci=0
 for aC,aa in enumerate(bN):
  bz=aC>>2
  ap=(aC&3)*2+(bz&1)
  N=1<<(bz*8+ap)
  if aa=="b":
   V|=N
  elif aa=="B":
   T|=N
  elif aa=="w":
   cj|=N
  elif aa=="W":
   ci|=N
 return(V,T,cj,ci,0 if bL=="b" else 1)
def S(aW):
 while aW:
  N=aW&-aW
  yield N
  aW^=N
def bg(bN):
 return h[bN&7]+str((bN>>3)+1)
def bK(aW,aN,bL):
 if aN:
  return(((aW&~d)<<7)|((aW&~f)<<9)|((aW&~f)>>7)|((aW&~d)>>9))&i
 if bL==0:
  return(((aW&~d)<<7)|((aW&~f)<<9))&i
 return(((aW&~f)>>7)|((aW&~d)>>9))&i
def aG(aW,aN,bL):
 if aN:
  return(((aW&~e)<<14)|((aW&~g)<<18)|((aW&~g)>>14)|((aW&~e)>>18))&i
 if bL==0:
  return(((aW&~e)<<14)|((aW&~g)<<18))&i
 return(((aW&~g)>>14)|((aW&~e)>>18))&i
k=tuple(aG(1<<bG,0,0)for bG in range(64))
l=tuple(aG(1<<bG,0,1)for bG in range(64))
m=tuple(aG(1<<bG,1,0)for bG in range(64))
y=tuple(bK(1<<bG,0,0)for bG in range(64))
z=tuple(bK(1<<bG,0,1)for bG in range(64))
B=tuple(bK(1<<bG,1,0)for bG in range(64))
def bp(bo):
 Y=0
 for E,N in zip(bo,bo[1:]):
  Y|=1<<((E+N)>>1)
 return Y
def aH(bL,bO,bN,aN,bj,bS,Z,bl):

 aR=(m[bN]if aN else k[bN]if bL==0 else l[bN])&~bj
 J=False
 while aR:
  N=aR&-aR
  aR^=N
  aS=N.bit_length()-1
  bb=(bN+aS)>>1
  if(bS>>bb)&1:
   J=True
   Y=Z|(1<<bb)
   if not aN and(((N&w)and bL==0)or((N&v)and bL==1)):
    bl.append(bO|(aS<<6)|(Y<<12))
   else:
    aH(bL,bO,aS,aN,bj^(1<<bb),bS^(1<<bb),Y,bl)
 if not J and Z:
  bl.append(bO|(bN<<6)|(Z<<12))
def av(bs):
 V,T,cj,ci,bG=bs
 bZ=(cj|ci)if bG else(V|T)
 bS=(V|T)if bG else(cj|ci)
 bj=V|T|cj|ci
 bl=[]
 bV=bZ
 aK=T|ci
 while bV:
  N=bV&-bV
  bV^=N
  bN=N.bit_length()-1
  aH(bG,bN,bN,aK&N,bj^N,bS,0,bl)
 return bl
def aw(bs):
 bl=av(bs)
 if len(bl)>1:
  bH=set()
  bF=[]
  for aW in bl:
   if aW not in bH:
    bH.add(aW)
    bF.append(aW)
  return bF
 return bl
def ax(bs):
 V,T,cj,ci,bG=bs
 bZ=(cj|ci)if bG else(V|T)
 bj=V|T|cj|ci
 aK=T|ci
 bl=[]
 bV=bZ
 while bV:
  N=bV&-bV
  bV^=N
  bN=N.bit_length()-1
  aR=(B[bN]if aK&N else y[bN]if bG==0 else z[bN])&~bj
  while aR:
   aP=aR&-aR
   aR^=aP
   bl.append(bN|((aP.bit_length()-1)<<6))
 return bl
def at(bs):
 Y=aw(bs)
 return Y if Y else ax(bs)
def aY(bs,aW):
 V,T,cj,ci,bG=bs
 ao=aW&63
 bP=(aW>>6)&63
 Y=aW>>12
 N=1<<ao
 bQ=1<<bP
 if bG==0:
  if T&N:
   T^=N
   T|=bQ
  else:
   V^=N
   if bP>=56:
    T|=bQ
   else:
    V|=bQ
  cj&=~Y
  ci&=~Y
 else:
  if ci&N:
   ci^=N
   ci|=bQ
  else:
   cj^=N
   if bP<8:
    ci|=bQ
   else:
    cj|=bQ
  V&=~Y
  T&=~Y
 return(V,T,cj,ci,1-bG)
o=int(os.environ.get("KV","160"))
t=int(os.environ.get("MV","0"))
p=int(os.environ.get("LMR","0"))
a=int(os.environ.get("ASP","0"))
A=int(os.environ.get("SEXT","0"))
u=int(os.environ.get("QORD","0"))
c=int(os.environ.get("EXT","0"))
r=tuple(bz*2+(3 if 2<=bz<=5 and 2<=ap<=5 else 0)+(8 if bz==0 and ap in(2,6)else 4 if bz==0 and ap==4 else 0)for bz in range(8)for ap in range(8))
n=tuple(3*(min(ao,7-ao)+min(by,7-by))-6 for by in range(8)for ao in range(8))
def al(bs):
 V,T,cj,ci,bG=bs
 aZ=100*(V.bit_count()-cj.bit_count())+self.aO*(T.bit_count()-ci.bit_count())
 bm=0
 for N in S(V):
  bm+=r[N.bit_length()-1]
 for N in S(cj):
  bm-=r[(N.bit_length()-1)^56]
 for N in S(T):
  bm+=n[N.bit_length()-1]
 for N in S(ci):
  bm-=n[(N.bit_length()-1)^56]
 bq=(V|T|cj|ci).bit_count()
 ch=aZ+bm+aZ*(24-bq)//96
 if self.be:
  bj=V|T|cj|ci
  ch+=self.be*(((bK(V,0,0)|bK(T,1,0))&~bj).bit_count()-((bK(cj,0,1)|bK(ci,1,1))&~bj).bit_count())
 return ch if bG==0 else-ch

s=100000
j=1000000
def K(bs):
 V,T,cj,ci,bG=bs
 bZ=(cj|ci)if bG else(V|T)
 bj=V|T|cj|ci
 aK=T|ci
 bV=bZ
 while bV:
  N=bV&-bV
  bV^=N
  bN=N.bit_length()-1
  if(B[bN]if aK&N else y[bN]if bG==0 else z[bN])&~bj:
   return True
 return False
def aI(bL,bO,bN,aN,bj,bS,bo,bl):
 aW=1<<bN
 aR=aG(aW,aN,bL)&~bj
 J=False
 for aQ in S(aR):
  aS=aQ.bit_length()-1
  bb=(bN+aS)>>1
  if(bS>>bb)&1:
   J=True
   bm=bo+(aS,)
   if not aN and(((aQ&w)and bL==0)or((aQ&v)and bL==1)):
    bl.append((bO,bm,bp(bm)))
   else:
    aI(bL,bO,aS,aN,bj^(1<<bb),bS^(1<<bb),bm,bl)
 if not J and len(bo)>1:
  bl.append((bO,bo,bp(bo)))
def au(bs):

 V,T,cj,ci,bG=bs
 bZ=(cj|ci)if bG else(V|T)
 bS=(V|T)if bG else(cj|ci)
 bj=V|T|cj|ci
 bA=[]
 for N in S(bZ):
  bN=N.bit_length()-1
  aI(bG,bN,bN,(T|ci)&N,bj^N,bS,(bN,),bA)
 bF=[]
 if bA:
  bH=set()
  for ao,bm,Y in bA:
   aJ=(ao,bm[-1],Y)
   if aJ not in bH:
    bH.add(aJ)
    bF.append((ao|(bm[-1]<<6)|(Y<<12),"".join(bg(ck)for ck in bm)))
  return bF
 for N in S(bZ):
  bN=N.bit_length()-1
  aR=bK(N,(T|ci)&N,bG)&~bj
  for aQ in S(aR):
   aS=aQ.bit_length()-1
   bF.append((bN|(aS<<6),bg(bN)+bg(aS)))
 return bF
class b(Exception):
 pass
class D:
 def __init__(self,X=20000,bT=True,bk=True,aL=True,bw=True,am=True,bu=True,aA=True,aO=None,be=None,aT=None,an=None,M=None,bJ=None,bv=None):
  self.aO=o if aO is None else aO
  self.be=t if be is None else be
  self.aT=p if aT is None else aT
  self.an=c if an is None else an
  self.M=a if M is None else M
  self.bJ=A if bJ is None else bJ
  self.bv=u if bv is None else bv
  self.X=X
  self.cg=bT
  self.cd=bk
  self.cc=aL
  self.cf=bw
  self.ca=am
  self.ce=bu
  self.cb=aA
  self.bi=0
  self.bT={}
  self.aM={}
  self.aB={}
 def al(self,bs):
  V,T,cj,ci,bG=bs
  aZ=100*(V.bit_count()-cj.bit_count())+160*(T.bit_count()-ci.bit_count())
  bm=0
  if self.ce:
   for N in S(V):
    bm+=r[N.bit_length()-1]
   for N in S(cj):
    bm-=r[(N.bit_length()-1)^56]
   for N in S(T):
    bm+=n[N.bit_length()-1]
   for N in S(ci):
    bm-=n[(N.bit_length()-1)^56]
  ch=aZ+bm
  if self.ca:
   bq=(V|T|cj|ci).bit_count()
   ch+=aZ*(24-bq)//96
  return ch if bG==0 else-ch
 def bk(self,bs,bd,bU,br):
  if not self.cd:
   return bd
  aJ=self.aM.get(br,())
  def key(aW):
   if aW==bU:
    return(0,0)
   Y=aW>>12
   if Y:
    return(1,-(2*(Y&(bs[1]|bs[3])).bit_count()+(Y&~(bs[1]|bs[3])).bit_count()))
   if aW in aJ:
    return(2,aJ.index(aW))
   if self.bv:
    ao=aW&63
    bP=(aW>>6)&63
    if(bs[1]|bs[3])>>ao&1:
     ac=n[bP]-n[ao]
    else:
     ac=r[bP]-r[ao]
    return(3,-ac-self.aB.get(aW&4095,0)//64)
   if self.cb:
    return(3,-self.aB.get(aW&4095,0))
   return(3,0)
  return sorted(bd,key=key)
 def G(self,bs,ad,I,P,br,q=0):
  self.bi+=1
  if self.bi>self.X:
   raise b
  if q>=40:
   return 0
  bU=None
  if self.cg:
   aj=self.bT.get(bs)
   if aj is not None:
    af,ag,al,ah=aj
    bU=ah
    if af>=ad:
     if ag==0:
      return al
     if ag==1 and al<=I:
      return al
     if ag==2 and al>=P:
      return al
  if ad<=0 and self.cf:
   bd=av(bs)
   if not bd:
    return self.al(bs)if K(bs)else-s+br
  else:
   bd=av(bs)or ax(bs)
   if not bd:
    return-s+br
  bd=self.bk(bs,bd,bU,br)
  O=-j
  V=None
  F=I
  for aC,aW in enumerate(bd):
   bB=1 if(self.aT and ad>=3 and aC>=3 and not(aW>>12))else 0
   bh=ad-1-bB
   if self.an and(aW>>12):
    bh+=1
   if self.bJ and len(bd)==1:
    bh+=1
   if aC==0:
    ch=-self.G(aY(bs,aW),bh,-P,-I,br+1,0 if aW>>12 else q+1)
   else:
    ch=-self.G(aY(bs,aW),bh,-I-1,-I,br+1,0 if aW>>12 else q+1)
    if bB and ch>I:
     ch=-self.G(aY(bs,aW),ad-1,-I-1,-I,br+1,0 if aW>>12 else q+1)
    if I<ch<P:
     ch=-self.G(aY(bs,aW),ad-1,-P,-I,br+1,0 if aW>>12 else q+1)
   if ch>O:
    O=ch
    V=aW
   if ch>I:
    I=ch
   if I>=P:
    if self.cc and not(aW>>12):
     aJ=self.aM.setdefault(br,[])
     if aW in aJ:
      aJ.remove(aW)
     aJ.insert(0,aW)
     del aJ[2:]
    if self.cb:
     self.aB[aW&4095]=self.aB.get(aW&4095,0)+ad*ad
    break
  if self.cg:
   ag=0 if F<O<P else(1 if O<=F else 2)
   self.bT[bs]=(ad,ag,O,V)
  return O
 def O(self,bs,ba=64,q=0):
  self.bi=0
  self.bT={}
  self.aM={}
  V=None
  ch=0
  for ac in range(1,ba+1):
   aU,az=(-j,j)
   if self.M and ac>3 and abs(ch)<s-100:
    aU,az=ch-50,ch+50
   try:
    while True:
     ch=self.G(bs,ac,aU,az,0,q)
     if ch<=aU:
      aU-=100
     elif ch>=az:
      az+=100
     else:
      break
   except b:
    break
   V=self.bT.get(bs,(0,0,0,None,None))[3]
   self.ad=ac
   if abs(ch)>s-100:
    break
  if V is None:
   bd=at(bs)
   V=bd[0]if bd else 0
  return V
def bt(bo,W,bW):
 bD=U.Request(bW+bo,data=json.dumps(W).encode(),headers={"content-type":"application/json"})
 with U.urlopen(bD)as bF:
  return json.load(bF)
def bc(bs,aW):
 for ck,bP in au(bs):
  if ck==aW:
   return bP
 return bg(aW&63)+bg((aW>>6)&63)
def aX():
 bW=os.environ["MAKEFUN_ENV_URL"]
 aq=os.environ.get("BOT_BUDGET")
 while True:
  ar=bt("/game",{},bW)
  if ar["status"]=="done":
   break
  while ar["status"]=="your_move":
   bs=bn(ar["position"])
   if aq:
    X=int(aq)
   else:
    bf=32-ar["position"].count(".")
    X=26000 if bf>=16 else 16000 if bf>=9 else 9000
   aW=D(X).O(bs,q=int(ar["position"].split()[2]))
   be=bc(bs,aW)
   if be not in ar["legal_moves"]:
    be=ar["legal_moves"][0]
   ar=bt("/move",{"game":ar["game"],"move":be},bW)
aX()
