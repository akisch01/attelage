"""Factory robot on a conveyor belt."""
from kit import *
B1=(236,240,244);B2=(176,190,206);TQ=(64,184,176);TQS=(38,136,136);NO=(40,46,66);CART=(214,166,106);CARTS=(178,130,78)
def tapis(c,d):
    c.part(lambda q:(q.rect(6,70,86,77,NO)),ombre=lambda q:[q.rect((k*10+d)%90+2,70,(k*10+d)%90+5,71,(110,118,140)) for k in range(9)])
    for x in(13,33,59,79):c.part(lambda q:q.ell(x,74,2,2,B2),contour=False)
    c.part(lambda q:(q.rect(12,78,16,SOL,B2),q.rect(76,78,80,SOL,B2)))
def caisse(c,x,y,ok=False):
    c.part(lambda q:q.rect(x,y-14,x+16,y,CART),ombre=lambda q:(q.rect(x+7,y-14,x+9,y,CARTS),q.rect(x,y-1,x+17,y,CARTS)))
    if ok:c.part(lambda q:(q.ell(x+4,y-6,3.4,3.4,VERT),q.line([(x+2,y-6),(x+4,y-5),(x+6,y-8)],1,BLANC)),contour=False)
def corps(c,x,y,ang=0):
    c.part(lambda q:(q.ell(x,SOL-5,7,6,NO),));c.part(lambda q:q.ell(x,SOL-5,2.5,2.5,B2),contour=False)
    c.part(lambda q:q.poly([(x-11,y-10),(x+11,y-10),(x+8,y+11),(x-8,y+11)],B1),ombre=lambda q:(q.rect(x+6,y-12,x+14,y+14,B2),q.rect(x-5,y-4,x+3,y+2,TQ),q.rect(x-5,y+1,x+3,y+2,TQS)))
def visage(c,x,y,m,i=0,ant=0,incl=0):
    c.part(lambda q:q.line([(x,y-10),(x+ant,y-17)],2,B2));c.part(lambda q:q.ell(x+ant,y-18,2.4,2.4,ROUGE if m=="x" and i%2 else JAUNE))
    for s in(-1,1):c.part(lambda q:q.rect(x+s*14-1,y-3,x+s*14+1,y+3,TQ))
    c.part(lambda q:(q.rect(x-13,y-8,x+13,y+8,B1),q.rect(x-11,y-10,x+11,y+10,B1)),ombre=lambda q:q.rect(x-14,y+7,x+14,y+11,B2))
    def f(q):
        q.rect(x-10,y-6,x+10,y+6,NO);L=(110,240,220)
        if m=="o":q.rect(x-6+incl,y-3,x-4+incl,y+1,L);q.rect(x+4+incl,y-3,x+6+incl,y+1,L);q.line([(x-2+incl,y+4),(x+2+incl,y+4)],1,L)
        elif m=="-":q.line([(x-7,y-1),(x-3,y-1)],1,L);q.line([(x+3,y-1),(x+7,y-1)],1,L)
        elif m=="^":
            for s in(-5,5):q.line([(x+s-2,y),(x+s,y-3),(x+s+2,y)],1,L)
            q.line([(x-3,y+2),(x-1,y+4),(x+1,y+4),(x+3,y+2)],1,L)
        elif m=="x":
            for s in(-5,5):q.line([(x+s-2,y-4),(x+s+2,y)],1,(255,110,110));q.line([(x+s+2,y-4),(x+s-2,y)],1,(255,110,110))
            q.line([(x-4,y+4),(x-2,y+3),(x,y+4),(x+2,y+3),(x+4,y+4)],1,(255,110,110))
        elif m=="bat":q.rect(x-7,y-3,x+6,y+3,L);q.rect(x-6,y-2,x+5,y+2,NO);q.rect(x+7,y-1,x+7,y+1,L);q.rect(x-5,y-1,x-5+min(9,i*1.3),y+1,(110,220,120))
    c.part(f,contour=False)
def bras(c,a,k,b,pince=True):
    c.part(lambda q:q.line([a,k,b],4,B2));c.part(lambda q:q.ell(k[0],k[1],2,2,TQ),contour=False)
    if pince:c.part(lambda q:q.ell(b[0],b[1],3,3,TQ))
def travail(i):
    c=C();sol(c);d=-i*3.5;tapis(c,d)
    for k in range(4):
        x=((k*28+d*1.0)%112)-22
        if x<74:caisse(c,x,69,ok=x<42)
    corps(c,110,62);bras(c,(119,56),(126,64),(120,71));visage(c,109,38+(i%2),"o",i,T(i,2)*2,-2)
    h=[0,4,12,20,20,16,8,2][i];X=52
    bras(c,(101,56),(82,34+h*.4),(X+8,38+h),False)
    c.part(lambda q:(q.rect(X+4,32+h,X+12,38+h,TQS),q.rect(X+6,26+h,X+10,33+h,BOISS)));c.part(lambda q:q.rect(X+2,38+h-6+4,X+14,39+h,ROUGE))
    if i in(3,4):etincelles(c,X+8,58,i,8,14)
    return c.im
def attente(i):
    c=C();sol(c);tapis(c,0);caisse(c,14,69,True);caisse(c,46,69)
    corps(c,110,62);bras(c,(119,56),(127,62),(122,70));v=T(i,2)*4;visage(c,109,38,"-" if i==5 else "o",i,0);bras(c,(101,56),(90,48),(86+v,34));bulle(c,72,24+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();sol(c);confetti(c,i,8,avant=0);tapis(c,0);caisse(c,14,69,True);caisse(c,40,69,True);caisse(c,27,54,True)
    c.part(lambda q:(q.poly([(29,26),(41,26),(39,34),(31,34)],JAUNE),q.rect(34,34,36,37,JAUNE),q.rect(31,37,39,39,BOISS)))
    b=T(i,1)*4;h=r(abs(T(i,1))*3);corps(c,108+b*.4,62-h);bras(c,(99,55-h),(88,46-h),(86-b,30-h));bras(c,(117,55-h),(127,46-h),(128+b*.6,30-h));visage(c,108+b,38-h,"^",i,-b);confetti(c,i,8,avant=1);return c.im
def erreur(i):
    c=C();sol(c);tapis(c,0);caisse(c,8,69,True)
    c.part(lambda q:q.poly([(46,58),(60,54),(64,67),(50,70)],CART),ombre=lambda q:q.line([(53,55),(57,70)],2,CARTS))
    corps(c,110,62);w=T(i,1);hx,hy=106+w*4,30+abs(w)*2
    p=[(110,52)]+[(110+(hx-110)*k/7+(3 if k%2 else -3),52-(52-hy-9)*k/7) for k in range(1,7)]+[(hx,hy+9)]
    c.part(lambda q:q.line(p,1,B2));bras(c,(101,56),(94,64),(92,74));bras(c,(119,56),(126,64),(126,74));fumee(c,i,118,48,3,8,22);visage(c,hx,hy,"x",i,w*3);bulle(c,74,26+(i%4<2),"!")
    if i%4==0:etincelles(c,110,52,i,6,9)
    return c.im
def repos(i):
    c=C();sol(c);tapis(c,0);caisse(c,14,69,True);c.part(lambda q:(q.rect(48,48,60,69,TQ),q.rect(51,51,57,56,NO)),ombre=lambda q:q.rect(58,40,62,70,TQS))
    c.part(lambda q:q.poly([(55,51),(52,54),(54,54),(53,57),(57,53),(55,53)],JAUNE),contour=False)
    c.part(lambda q:q.line([(60,64),(72,72),(88,70),(101,64)],1,(70,76,98)),contour=False);b=1 if i in(2,3,4,5) else 0
    corps(c,110,62);bras(c,(101,56),(97,66),(99,74));bras(c,(119,56),(123,66),(121,74));visage(c,110,41+b,"bat",i,-3);zzz(c,i,84,26);return c.im
ETATS=[travail,attente,fete,erreur,repos]
