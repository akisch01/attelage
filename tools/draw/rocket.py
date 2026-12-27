"""Astronaut and rocket."""
from kit import *
BL=(238,240,246);BS=(184,192,210);RO=(222,74,66);ROS=(168,50,52);VI=(120,208,236);LU=(206,206,216);LUS=(166,166,182);FEU=(255,130,46)
def etoiles(c,i,v=0,seed=4):
    g=random.Random(seed)
    for k in range(16):
        x,y=g.uniform(0,W),g.uniform(2,70);n=(i*v*W/N/2) if v else 0;X=(x+n*(1 if k%2 else 2))%W
        if v:c.part(lambda q:q.line([(X,y),(X+4+k%4,y)],1,BLANC if k%3 else JAUNE),contour=False)
        elif (i+k)%8<6:c.part(lambda q:q.px(X,y,BLANC if k%3 else JAUNE),contour=False)
def lune(c):
    c.part(lambda q:q.ell(68,SOL+22,76,26,LU),ombre=lambda q:(q.ell(26,80,7,2,LUS),q.ell(112,79,8,2,LUS),q.ell(74,84,10,2,LUS)))
def rot(cx,cy,a):
    co,si=math.cos(math.radians(a)),math.sin(math.radians(a));return lambda x,y:(cx+x*co-y*si,cy+x*si+y*co)
def fusee(c,x,y,a,i=0,flamme=0,tete=True,yeux="o",face=False):
    R=rot(x,y,a)   # nose toward -x when a = 0
    if flamme:
        for col,k in((FEU,1),(JAUNE,.6)):
            l=(flamme+(i%2)*5)*k;c.part(lambda q:q.poly([R(26,-6*k),R(28+l*.6,-7*k),R(26+l,T(i,2)*2),R(28+l*.6,7*k),R(26,6*k)],col),contour=k==1)
    c.part(lambda q:q.poly([R(10,-10),R(27,-20),R(30,-18),R(26,-7)],RO));c.part(lambda q:q.poly([R(10,10),R(27,20),R(30,18),R(26,7)],ROS))
    c.part(lambda q:q.poly([R(23,-7),R(28,-6),R(28,6),R(23,7)],(90,98,120)))
    pts=[R(-32,0),R(-24,-6),R(-12,-11),R(4,-13),R(18,-11),R(25,-7),R(25,7),R(18,11),R(4,13),R(-12,11),R(-24,6)]
    c.part(lambda q:q.poly(pts,BL),ombre=lambda q:(q.poly([R(-32,1),R(30,4),R(30,16),R(-32,16)],BS),q.poly([R(-34,-9),R(-19,-12),R(-19,12),R(-34,9)],RO),q.poly([R(14,-14),R(18,-14),R(18,14),R(14,14)],RO)))
    X,Y=R(-2,-1);c.part(lambda q:q.ell(X,Y,8,8,(90,98,120)));c.part(lambda q:q.ell(X,Y,6,6,VI),contour=False)
    if tete:visage(c,X,Y,yeux)
    else:c.part(lambda q:q.line([(X-3,Y+1),(X+1,Y-3)],1,BLANC),contour=False)
def visage(c,x,y,yeux="o"):
    def f(q):
        q.ell(x,y+1,4.6,4.6,PEAU);q.rect(x-4,y-4,x+4,y-2,(112,66,42))
        for s in(-2,2):
            if yeux=="o":q.rect(x+s,y,x+s,y+1,K)
            elif yeux=="-":q.line([(x+s-1,y+1),(x+s,y+1)],1,K)
            elif yeux=="^":q.px(x+s-1,y+1,K);q.px(x+s,y,K);q.px(x+s+1,y+1,K)
        q.line([(x-1,y+4),(x+1,y+4)],1,(150,60,70))
    c.part(f,contour=False)
def astro(c,x,y,yeux="o",g=(-9,4),d=(9,4),assis=False,drapeau=False):
    c.part(lambda q:q.rect(x-7,y-1,x+7,y+10,BS))
    if assis:c.part(lambda q:(q.line([(x-3,y+12),(x-12,y+12)],5,BL),q.line([(x+2,y+13),(x-8,y+14)],5,BL)))
    else:c.part(lambda q:(q.line([(x-3,y+10),(x-4,y+17)],5,BL),q.line([(x+3,y+10),(x+4,y+17)],5,BL)))
    c.part(lambda q:q.line([(x+4,y+2),(x+d[0],y+d[1])],4,BL));c.part(lambda q:q.rect(x-5,y,x+5,y+11,BL),ombre=lambda q:(q.rect(x-2,y+4,x+2,y+7,RO),q.rect(x+4,y,x+6,y+12,BS)))
    c.part(lambda q:q.line([(x-4,y+2),(x+g[0],y+g[1])],4,BL));c.part(lambda q:q.ell(x,y-7,8.5,8,BL));c.part(lambda q:q.ell(x,y-7,6.4,6,VI),contour=False);visage(c,x,y-7,yeux)
def travail(i):
    c=C();etoiles(c,i,1);fusee(c,58,42+T(i)*3,T(i,1,1)*4,i,34)
    for k in range(4):
        p=((i+k*2)%8)/8;c.part(lambda q:q.ell(96+p*34,42+math.sin(k*2+p*4)*5,2+p*4,2+p*3.4,(236,226,214)))
    return c.im
def attente(i):
    c=C();etoiles(c,i);fusee(c,96,44+T(i)*2,78,i,7,tete=False);y=46+T(i,1,1)*2
    c.part(lambda q:q.line([(88,48),(74,58+T(i)*2),(58,54),(48,y+8)],1,(214,214,226)))
    astro(c,40,y,yeux="-" if i==6 else "o",g=(-11,-4+T(i,2)*4),d=(9,6));bulle(c,62,24+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();etoiles(c,i);lune(c);confetti(c,i,14,avant=0);fusee(c,102,42,90,0,0,tete=False);h=r(abs(T(i))*13)
    c.part(lambda q:q.line([(22,80),(22,38)],2,(214,214,226)));c.part(lambda q:q.poly([(23,38),(43,39+T(i,1)*1.5),(43,51+T(i,1)*1.5),(23,50)],(64,184,176)),ombre=lambda q:coche(q,32,45))
    astro(c,60,58-h,yeux="^",g=(-11,-7),d=(11,-7));confetti(c,i,14,avant=1);return c.im
def coche(q,x,y):q.line([(x-4,y),(x-1,y+3),(x+5,y-4)],2,BLANC)
def erreur(i):
    c=C();etoiles(c,i);fusee(c,96,52,-62,0,0,tete=False);lune(c);fumee(c,i,112,26,5,6,24,taille=6)
    c.part(lambda q:(q.poly([(68,82),(74,74),(80,80),(86,72),(92,80),(100,76),(104,83)],LUS)));astro(c,46,66,yeux="-",g=(-6,9),d=(7,-5+(i%4<2)),assis=True);bulle(c,64,34+(i%4<2),"!");return c.im
def repos(i):
    c=C();etoiles(c,i);lune(c);fusee(c,104,42,90,0,0,tete=False);b=1 if i in(2,3,4,5) else 0
    c.part(lambda q:(q.line([(52,72),(66,72),(74,77)],5,BL),q.line([(50,74),(62,75),(70,80)],5,BS)));c.part(lambda q:q.ell(44,70-b*.5,11,6+b*.5,BL),ombre=lambda q:q.ell(46,76,12,3,BS))
    c.part(lambda q:q.ell(29,66,8.5,8,BL));c.part(lambda q:q.ell(29,66,6.4,6,VI),contour=False);visage(c,29,66,"-");c.part(lambda q:q.line([(44,68),(36,74)],4,BL));zzz(c,i,38,50);return c.im
ETATS=[travail,attente,fete,erreur,repos]
