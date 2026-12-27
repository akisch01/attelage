"""Surfing penguin."""
from kit import *
NO=(48,56,84);NOS=(34,40,64);VE=(244,246,250);BE=(255,170,54);EA=(72,164,214);EAC=(140,212,238);EAS=(44,120,178);PL=(255,206,84);PLR=(232,96,82)
def mer(c,i,v=1,haut=68,amp=1.5):
    pts=[(x,haut+math.sin(x/9+i*v*2*math.pi/N)*amp) for x in range(0,W+4,4)]
    c.part(lambda q:q.poly([(0,H)]+pts+[(W,H)],EA),ombre=lambda q:[q.line([((k*31+i*v*W/N)%(W+20)-12,haut+6+k%3*5),((k*31+i*v*W/N)%(W+20)-4,haut+6+k%3*5)],1,EAC) for k in range(7)])
    c.part(lambda q:[q.rect(x,y-1,x+2,y,BLANC) for x,y in pts[::2]],contour=False)
def planche_(c,x,y,a,l=25):
    co,si=math.cos(math.radians(a)),math.sin(math.radians(a));R=lambda u,v:(x+u*co-v*si,y+u*si+v*co)
    c.part(lambda q:q.poly([R(-l,-3),R(-l+6,1),R(l-3,2),R(l,-1),R(l-4,-2),R(-l+7,-2)],PL),ombre=lambda q:q.poly([R(-3,-6),R(3,-6),R(3,6),R(-3,6)],PLR));return R
def manchot(c,x,y,yeux="o",g=(-13,6),d=(13,6),inc=0,face=True,bec=0,pieds=True):
    if pieds:c.part(lambda q:(q.ell(x-5,y+17,5,2,BE),q.ell(x+5,y+17,5,2,BE)))
    c.part(lambda q:q.line([(x+8,y-3),(x+d[0],y+d[1])],5,NO))
    c.part(lambda q:(q.ell(x,y+2,12,14,NO),q.ell(x+inc,y-12,10.5,10,NO)),ombre=lambda q:(q.ell(x-(0 if face else 4),y+6,8.5,11,VE)))
    fx=x+inc-(0 if face else 3)
    c.part(lambda q:(q.ell(fx-4,y-11,4.4,5,VE),q.ell(fx+4,y-11,4.4,5,VE),q.ell(fx,y-8,6,4,VE)),contour=False)
    def f(q):
        for s in(-4,4):
            e=fx+s-(0 if face else 1)
            if yeux=="o":q.rect(e-1,y-13,e,y-10,K);q.px(e-1,y-13,BLANC)
            elif yeux=="-":q.line([(e-2,y-11),(e+1,y-11)],1,K)
            elif yeux=="^":q.line([(e-2,y-11),(e,y-13),(e+2,y-11)],1,K)
            q.px(fx+s*1.7,y-8,(250,160,160))
    c.part(f,contour=False)
    c.part(lambda q:q.poly([(fx-3,y-9),(fx+3,y-9),(fx-(0 if face else 5),y-5)],BE))
    if bec:c.part(lambda q:q.ell(fx,y-4,2.4,bec,(150,60,70)),contour=False)
    c.part(lambda q:q.line([(x-8,y-3),(x+g[0],y+g[1])],5,NO));c.part(lambda q:q.line([(x-7+inc*.3,y-3),(x+7+inc*.3,y-3)],3,PLR))
def travail(i):
    c=C();b=T(i)*2
    pts=[(134,H),(134,8),(126,3),(112,3),(101,9),(97,18),(103,14),(110,15),(113,24),(108,40),(92,54),(60,64),(0,70+b*.5),(0,H)]
    c.part(lambda q:q.poly(pts,EA),ombre=lambda q:([q.line([(126-k*7,8+k*4),(122-k*8,34+k*7),(98-k*12,60+k*5)],1,EAC) for k in range(4)],q.poly([(134,H),(134,40),(118,64),(80,78),(0,84),(0,H)],EAS)))
    for k in range(9):
        p=((i*1+k*8/9)%8)/8;c.part(lambda q:q.ell(97+k*3.4+math.sin(p*6+k)*2,17-abs(4-k)*1.9+p*5,2.6,2.2,BLANC),contour=False)
    a=-9+T(i,1,1)*4;y=54+b;R=planche_(c,58,y+11,a)
    manchot(c,57,y-9,g=(-15,-3+T(i,1)*4),d=(15,-5-T(i,1)*4),inc=-2,face=False)
    for k in range(7):
        p=((i*2+k*8/7)%8)/8;c.part(lambda q:q.ell(84+p*24,66-math.sin(p*3)*14+k%3*3,1.8-p,1.8-p,BLANC if k%2 else EAC),contour=False)
    return c.im
def attente(i):
    c=C();y=58+T(i)*1.5;planche_(c,72,y+9,T(i,1,1)*2,30);c.part(lambda q:(q.line([(68,y+6),(60,y+13)],4,BE)),contour=True)
    manchot(c,72,y-8,yeux="-" if i==6 else "o",g=(-14,-6+T(i,2)*4),d=(12,7),pieds=False);mer(c,i,0,69+T(i)*.8);bulle(c,46,24+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();confetti(c,i,21,avant=0);h=math.sin(math.pi*((i+.5)/8))*18;y=58-h
    planche_(c,68,y+10,T(i)*8);manchot(c,68,y-9 if y-9>24 else 24,yeux="^",g=(-15,-9),d=(15,-9),bec=2.4);X,Y=54,max(8,y-24)
    mer(c,i,1,70);
    for k in range(8):
        a=math.pi*(1.1+k*.8/7);d=8+((i+k)%4)*4;c.part(lambda q:q.ell(68+math.cos(a)*d*1.8,71+math.sin(a)*d*.7,1.8,1.8,BLANC if k%2 else EAC),contour=False)
    def f(q):q.ell(110,34+T(i,2)*3,8,4,(250,140,110));q.poly([(117,34+T(i,2)*3),(124,29+T(i,2)*3),(124,39+T(i,2)*3)],(250,140,110));q.rect(105,33+T(i,2)*3,105,33+T(i,2)*3,K)
    c.part(f);confetti(c,i,21,avant=1);return c.im
def erreur(i):
    c=C();y=58+T(i)*1.2;w=T(i,2)*3
    c.part(lambda q:q.ell(66,y+14,13,14,NO),ombre=lambda q:q.ell(63,y+14,8,13,VE))
    for s in(-1,1):c.part(lambda q:q.line([(66+s*6,y+3),(66+s*8+w*s,y-10)],4,BE));c.part(lambda q:q.ell(66+s*8+w*s-1,y-13,5.5,3,BE))
    c.part(lambda q:q.poly([(100,y+14),(94,y-12),(99,y-18),(104,y-10),(108,y-13),(112,y+14)],PL),ombre=lambda q:q.rect(90,y-2,114,y+3,PLR))
    c.part(lambda q:q.poly([(18,y+10),(14,y+2),(22,y+5),(38,y+3),(42,y+9),(30,y+12)],PL));mer(c,i,0,70)
    for k in range(5):
        p=((i+k*8/5)%8)/8;c.part(lambda q:q.ell(50+k*8,68-p*12,1+p*2.4,1+p*2.4,EAC))
    bulle(c,90,24+(i%4<2),"!");return c.im
def repos(i):
    c=C();y=64+T(i)*1.3;b=1 if i in(2,3,4,5) else 0
    c.part(lambda q:q.ell(110,16,9,9,JAUNE));c.part(lambda q:q.ell(68,y+5,40,7,PLR),ombre=lambda q:[q.rect(28+k*16,y-4,35+k*16,y+14,VE) for k in range(6)])
    c.part(lambda q:(q.ell(99,y-3,3,5,BE),q.ell(94,y-1,3,5,BE)));c.part(lambda q:q.ell(72,y-3-b*.6,20,9+b*.6,NO),ombre=lambda q:q.ell(74,y-7,16,8,VE))
    c.part(lambda q:q.ell(46,y-6,10.5,9.5,NO),ombre=lambda q:q.ell(43,y-4,6.5,7,VE));c.part(lambda q:(q.rect(34,y-10,41,y-6,K),q.rect(43,y-10,50,y-6,K),q.line([(41,y-9),(43,y-9)],1,K)),contour=False)
    c.part(lambda q:(q.line([(36,y-9),(38,y-9)],1,EAC),q.line([(45,y-9),(47,y-9)],1,EAC)),contour=False);c.part(lambda q:q.poly([(38,y-3),(44,y-3),(39,y+1)],BE));c.part(lambda q:q.line([(60,y-6),(72,y-1),(80,y-4)],4,NO))
    mer(c,i,0,74+T(i)*.6,1.2);zzz(c,i,56,34);return c.im
ETATS=[travail,attente,fete,erreur,repos]
