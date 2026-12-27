"""Frog chef at the stove."""
from kit import *
G1=(122,196,88);G2=(82,148,68);VE=(232,244,190);TO=(250,250,252);TOS=(212,218,230);INOX=(156,166,184);INOXS=(110,120,142);NO=(56,60,78);SO=(240,140,60)
def cuisiniere(c,i,feu=True):
    c.part(lambda q:q.rect(14,62,66,SOL,NO),ombre=lambda q:(q.rect(14,62,66,64,INOXS),q.rect(20,69,60,79,(80,86,108)),q.rect(24,72,56,77,(255,150,60) if feu else (44,46,60))))
    if feu:
        for k in range(5):c.part(lambda q:q.poly([(26+k*7,61),(28+k*7,56+((i+k)%3)),(31+k*7,61)],(90,170,255)),contour=False)
def marmite(c,i,col=SO,dy=0,noir=False):
    a=NO if noir else INOX
    c.part(lambda q:(q.rect(12,46+dy,17,48+dy,INOXS),q.rect(63,46+dy,68,48+dy,INOXS)));c.part(lambda q:(q.rect(18,42+dy,62,57+dy,a),q.rect(20,58+dy,60,59+dy,a)),ombre=lambda q:(q.rect(56,40+dy,64,60+dy,INOXS if not noir else (36,38,50)),q.rect(22,45+dy,23,54+dy,(214,220,232))))
    c.part(lambda q:q.ell(40,42+dy,22,3.4,col))
def corps(c,x,y):
    c.part(lambda q:(q.ell(x-8,SOL-1,8,2.5,G2),q.ell(x+9,SOL-1,8,2.5,G2)));c.part(lambda q:q.ell(x,y,15,15,G1),ombre=lambda q:(q.poly([(x-9,y-14),(x+9,y-14),(x+11,y+16),(x-11,y+16)],TO),q.rect(x-5,y+2,x+5,y+3,TOS),q.rect(x-5,y+3,x-5,y+8,TOS),q.rect(x+5,y+3,x+5,y+8,TOS),q.rect(x-5,y+8,x+5,y+8,TOS)))
def tete(c,x,y,yeux="o",bouche="-",reg=0,toque=(0,0),joue=False):
    tx,ty=x+toque[0],y-10+toque[1]
    c.part(lambda q:(q.ell(tx-6,ty-10,6,5,TO),q.ell(tx+6,ty-10,6,5,TO),q.ell(tx,ty-13,7,6,TO),q.rect(tx-7,ty-9,tx+7,ty,TO)),ombre=lambda q:q.rect(tx-8,ty-3,tx+8,ty+1,TOS))
    for s in(-1,1):c.part(lambda q:q.ell(x+s*9,y-7,6.4,6.4,G1))
    c.part(lambda q:q.ell(x,y+2,17,10,G1),ombre=lambda q:q.ell(x,y+10,13,6,VE))
    def g(q):
        for s in(-1,1):
            e=x+s*9
            if yeux=="o":q.ell(e,y-7,4,4,BLANC);q.rect(e-1+reg,y-9,e+1+reg,y-5,K);q.px(e-1+reg,y-9,BLANC)
            elif yeux=="-":q.line([(e-4,y-6),(e+4,y-6)],1,K)
            elif yeux=="^":q.line([(e-3,y-5),(e,y-9),(e+3,y-5)],1,K)
            elif yeux=="x":q.line([(e-2,y-9),(e+2,y-5)],1,K);q.line([(e+2,y-9),(e-2,y-5)],1,K)
            q.rect(x+s*13-1,y+2,x+s*13+1,y+3,(250,160,150))
        if bouche=="-":q.line([(x-8,y+4),(x-5,y+6),(x+5,y+6),(x+8,y+4)],1,CR)
        elif bouche=="D":q.ell(x,y+6,7,3.5,(150,60,70));q.ell(x,y+8,4,1.5,(240,130,130))
        else:q.line([(x-7,y+8),(x-4,y+5),(x+4,y+5),(x+7,y+8)],1,CR)
        q.px(x-2,y-1,G2);q.px(x+2,y-1,G2)
    c.part(g,contour=False)
def bras(c,a,b):c.part(lambda q:q.line([a,((a[0]+b[0])/2,(a[1]+b[1])/2+4),b],5,G1))
def cuillere(c,a,b):c.part(lambda q:q.line([a,b],3,BOIS))
def vapeur(c,i,x,y,n=4,l=20):fumee(c,i,x,y,n,0,l,(226,226,232),3)
def travail(i):
    c=C();sol(c);cuisiniere(c,i);vapeur(c,i,30,38);a=2*math.pi*i/N;X=40+math.cos(a)*13;corps(c,100,66);marmite(c,i,dy=(i%4==0)*-1)
    for k in range(4):
        p=(i+k*3)%8;c.part(lambda q:q.ell(26+k*9,42-(p<3),1.6,1.2,(255,196,110)),contour=False)
    cuillere(c,(X,42+math.sin(a)*2),(X+18,20));tete(c,98,42+(i%4<2),reg=-1,toque=(T(i),0));bras(c,(90,60),(X+17,24));bras(c,(110,62),(116,72))
    # ingredients tossed into the pot
    for k,col in enumerate(((240,130,50),(214,66,60),(92,160,80))):
        p=((i+k*8/3)%8)/8;x=66-p*30;y=30-math.sin(p*math.pi)*22+p*8;c.part(lambda q:q.ell(x,y,2.6,2.6,col))
    return c.im
def attente(i):
    c=C();sol(c);cuisiniere(c,i);vapeur(c,i,32,38,3,14);marmite(c,i);corps(c,100,66);tete(c,98,42,yeux="-" if i==6 else "o",toque=(2,0));y=48+T(i)*2
    cuillere(c,(84,y+8),(70,y));c.part(lambda q:q.ell(68,y-1,5,3,BOIS),ombre=lambda q:q.ell(68,y-2,3.4,1.6,SO));bras(c,(90,62),(83,y+8));bras(c,(110,62),(114,72));bulle(c,70,22+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();sol(c);confetti(c,i,41,avant=0);cuisiniere(c,i,False);h=r(abs(T(i))*9)
    c.part(lambda q:q.ell(40,59,24,3,TO),ombre=lambda q:q.ell(40,61,24,2,TOS));c.part(lambda q:(q.ell(40,52,13,6,(226,150,80)),q.ell(40,48,10,4,(250,226,160))),ombre=lambda q:q.line([(30,53),(50,53)],2,(178,104,52)));c.part(lambda q:q.ell(40,44,2.4,2.4,ROUGE))
    y=24-abs(T(i,1))*5;c.part(lambda q:q.poly([(18,y+10),(22,y),(32,y-6),(48,y-6),(58,y),(62,y+10)],INOX),ombre=lambda q:(q.line([(26,y+2),(33,y-2)],2,BLANC),q.rect(16,y+8,64,y+11,INOXS)));c.part(lambda q:q.ell(40,y-8,2.4,2,JAUNE))
    corps(c,100,66-h);tete(c,98,42-h,yeux="^",bouche="D",toque=(0,-abs(T(i,1))*3-0));bras(c,(90,60-h),(62,y+4));bras(c,(110,60-h),(124,42-h+T(i,2)*3));confetti(c,i,41,avant=1);return c.im
def erreur(i):
    c=C();sol(c);cuisiniere(c,i,False);fumee(c,i,40,38,6,6,34,(60,60,70),8);marmite(c,i,(40,36,44),noir=True)
    for k in range(4):
        h=8+((i*3+k*5)%7);x=26+k*9
        c.part(lambda q:q.poly([(x-4,42),(x,41-h),(x+4,42)],(255,120,40)));c.part(lambda q:q.poly([(x-2,42),(x,42-h*.5),(x+2,42)],JAUNE),contour=False)
    corps(c,102,66);tete(c,100,43,yeux="x",bouche="n",toque=(4,1));c.part(lambda q:(q.ell(92,46,4,2,(80,76,84)),q.ell(108,38,3,2,(80,76,84))),contour=False);bras(c,(92,60),(84,44+(i%4<2)*2));bras(c,(113,60),(119,44+(i%4<2)*2));bulle(c,80,20+(i%4<2),"!");return c.im
def repos(i):
    c=C();sol(c);cuisiniere(c,i,False);b=1 if i in(2,3,4,5) else 0;marmite(c,i);c.part(lambda q:q.ell(40,41,23,4,INOX),ombre=lambda q:q.ell(38,40,14,1,(214,220,232)));c.part(lambda q:q.ell(40,36,3,2,NO))
    c.part(lambda q:(q.rect(88,74,114,76,BOIS),q.rect(90,77,92,SOL,BOISS),q.rect(110,77,112,SOL,BOISS)));corps(c,101,66);tete(c,99,46+b,yeux="-",toque=(-4,5));bras(c,(91,64),(97,72));bras(c,(111,64),(104,72));zzz(c,i,74,30);return c.im
ETATS=[travail,attente,fete,erreur,repos]
