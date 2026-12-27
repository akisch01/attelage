"""Tiny pixel-art kit shared by every built-in companion (build-time only, needs Pillow)."""
import math, random, sys
from PIL import Image, ImageDraw
W,H,SOL,N=136,88,82,8
K=(43,29,38,255)
GR=(150,146,163);GRS=(118,113,134);GRC=(226,220,222);CR=(74,62,80);ROSE=(232,160,160)
BOIS=(190,122,66);BOISS=(146,86,48);BOISC=(222,160,94);PAILLE=(240,200,84);PAILLES=(208,158,52)
PEAU=(246,196,150);PEAUS=(222,160,118);BLEU=(62,110,178);BLEUS=(44,80,138);ROUGE=(214,66,60);VERT=(92,160,80)
PANT=(110,80,66);BLANC=(255,255,255);JAUNE=(255,222,88)
r=lambda v:int(math.floor(v+.5))
class C:
    def __init__(s): s.im=Image.new("RGBA",(W,H),(0,0,0,0))
    def part(s,f,contour=True,ombre=None):
        l=Image.new("RGBA",(W,H),(0,0,0,0));f(P(l))
        if ombre:
            m=l.copy();o=Image.new("RGBA",(W,H),(0,0,0,0));ombre(P(o))
            a=l.load();b=o.load()
            for y in range(H):
                for x in range(W):
                    if a[x,y][3] and b[x,y][3]:a[x,y]=b[x,y]
        if contour:
            a=l.load();d=s.im.load()
            for y in range(H):
                for x in range(W):
                    if not a[x,y][3] and any(0<=x+i<W and 0<=y+j<H and a[x+i,y+j][3] for i,j in((1,0),(-1,0),(0,1),(0,-1))):d[x,y]=K
        s.im.paste(l,(0,0),l)
class P:
    def __init__(s,im):s.d=ImageDraw.Draw(im)
    def ell(s,x,y,a,b,c):s.d.ellipse([r(x-a),r(y-b),r(x+a),r(y+b)],fill=c)
    def poly(s,p,c):s.d.polygon([(r(x),r(y)) for x,y in p],fill=c)
    def rect(s,x,y,u,v,c):s.d.rectangle([r(x),r(y),r(u),r(v)],fill=c)
    def line(s,p,w,c):
        p=[(r(x),r(y)) for x,y in p];s.d.line(p,fill=c,width=w)
        if w>2:
            for x,y in p:s.d.ellipse([x-w//2,y-w//2,x+(w-1)//2,y+(w-1)//2],fill=c)
    def px(s,x,y,c):s.d.point((r(x),r(y)),fill=c)
def etoile(c,x,y,R,coul=JAUNE):
    p=[]
    for i in range(16):
        a=i*math.pi/8;R2=R if i%2==0 else R*.45;p.append((x+math.cos(a)*R2,y+math.sin(a)*R2))
    c.part(lambda q:q.poly(p,coul))
def sol(c,dec=0):
    def f(q):
        for i in range(10):
            x=(i*17+dec)%170-17;l=(9,4,6,3)[i%4];q.line([(x,SOL+3),(x+l,SOL+3)],1,(150,122,96))
            if i%3==0:q.rect(x+12,SOL+2,x+13,SOL+3,(186,160,130))
    c.part(f,contour=False)
def bulle(c,x,y,ch):
    G={"?":["01110","11011","00011","00110","00000","00110"],"!":["11","11","11","11","00","11"]}[ch]
    c.part(lambda q:(q.ell(x,y,8,8,BLANC),q.poly([(x-6,y+4),(x-9,y+11),(x,y+7)],BLANC)))
    w=len(G[0])
    c.part(lambda q:[q.px(x-w//2+i,y-3+j,ROUGE if ch=="!" else BLEU) for j,L in enumerate(G) for i,b in enumerate(L) if b=="1"],contour=False)
def ztxt(c,x,y,t):
    c.part(lambda q:(q.line([(x,y),(x+t,y)],1,BLANC),q.line([(x+t,y),(x,y+t)],1,BLANC),q.line([(x,y+t),(x+t,y+t)],1,BLANC)))


import functools
T=lambda i,k=1,p=0:math.sin(2*math.pi*k*i/N+p)
def confetti(c,i,seed=5,n=34,avant=None):
    """Falling confetti that loops exactly. avant: 0 = back layer, 1 = front layer."""
    R=random.Random(seed)
    for q in range(n):
        x,y,col,p,f=R.uniform(2,W-3),R.uniform(0,H),R.choice([ROUGE,JAUNE,VERT,BLEU,(236,120,180),BLANC]),R.uniform(0,6),R.randint(0,1)
        if avant is not None and (q%3>0)!=bool(avant):continue
        Y=(y+i*H/N)%H;X=x+math.sin(p+i*math.pi/4)*2
        c.part(lambda d:d.rect(X,Y,X+(1+(i+q)%2),Y+1+f*((i+q+1)%2),col),contour=False)
def fumee(c,i,x,y,n=4,dx=0,haut=26,col=(150,146,156),taille=5):
    """Rising smoke, looping."""
    for q in range(n):
        p=((i+q*N/n)%N)/N
        c.part(lambda d:d.ell(x+dx*p+math.sin(p*6+q)*2.5,y-p*haut,1.5+taille*p*.8,1.2+taille*p*.7,tuple(int(v+(235-v)*p*.6) for v in col)))
def zzz(c,i,x,y):
    for q in range(3):
        p=((i+q*N/3)%N)/N;ztxt(c,x+p*9+math.sin(p*7)*2,y-p*14,2+r(p*3))
def etincelles(c,x,y,i,n=7,R=11,seed=2,col=JAUNE):
    g=random.Random(seed+i)
    for _ in range(n):
        a=g.uniform(math.pi*1.05,math.pi*1.95);d=g.uniform(R*.4,R);c.part(lambda q:q.rect(x+math.cos(a)*d,y+math.sin(a)*d,x+math.cos(a)*d+g.randint(0,1),y+math.sin(a)*d,g.choice([col,BLANC,(255,150,60)])),contour=False)
def ombre_sol(c,x,l):c.part(lambda q:q.line([(x-l,SOL+2),(x+l,SOL+2)],1,(150,122,96)),contour=False)
def planche(etats):
    """Builds the sheet: one row per state (working, waiting, done, error, idle), eight frames each."""
    s=Image.new("RGBA",(W*N,H*5),(0,0,0,0))
    for j,f in enumerate(etats):
        for i in range(N):s.paste(f(i),(i*W,j*H))
    return s
