"""Little dragon blacksmith."""
from kit import *
D1=(108,178,96);D2=(70,134,78);VE=(250,226,150);CO=(246,240,220);FER=(110,118,138);FERS=(74,80,100);AI=(232,132,78);FEU=(255,120,40)
def enclume(c,rouge=True):
    c.part(lambda q:(q.rect(24,72,46,SOL,BOISS),),ombre=lambda q:q.rect(24,76,47,77,BOIS))
    c.part(lambda q:(q.poly([(12,58),(54,58),(54,63),(42,65),(44,71),(28,71),(30,65),(20,64)],FER)),ombre=lambda q:(q.rect(10,58,56,59,(158,166,184)),q.rect(28,69,46,72,FERS)))
    if rouge:c.part(lambda q:q.rect(22,54,48,57,(255,140,60)),ombre=lambda q:q.rect(22,54,34,55,(255,220,130)))
def queue(c,x,y,b):
    c.part(lambda q:q.poly([(x-4,y-6),(x+10,y+2),(x+20,y-2-b),(x+22,y-8-b),(x+24,y+1-b),(x+14,y+9),(x-4,y+9)],D1));c.part(lambda q:q.poly([(x+19,y-6-b),(x+28,y-14-b),(x+27,y-3-b)],AI))
def aile(c,x,y,a):c.part(lambda q:q.poly([(x,y),(x+12,y-18-a),(x+22,y-14-a),(x+19,y-7-a*.5),(x+22,y-1),(x+13,y+1),(x+5,y+6)],AI),ombre=lambda q:(q.line([(x,y),(x+20,y-13-a)],1,(190,92,54)),q.line([(x,y),(x+20,y-2)],1,(190,92,54))))
def corps(c,x,y):
    for s in(-6,7):c.part(lambda q:q.ell(x+s-1,SOL-2-max(0,68-y),6,3.5,D2))
    c.part(lambda q:q.ell(x,y,14,14,D1),ombre=lambda q:(q.ell(x-7,y+2,9,12,VE),q.line([(x-16,y-3),(x,y-3)],1,(222,190,112)),q.line([(x-16,y+2),(x+1,y+2)],1,(222,190,112)),q.line([(x-16,y+7),(x,y+7)],1,(222,190,112))))
def tete(c,x,y,yeux="o",gueule=0,face=False,joue=False):
    for k in range(3):c.part(lambda q:q.poly([(x+8+k*2,y-7+k*6),(x+17+k,y-7+k*6),(x+10+k*2,y-1+k*6)],AI))
    for s in(1,7):c.part(lambda q:q.poly([(x+s-2,y-9),(x+s+4,y-19),(x+s+4,y-8)],CO))
    if face:
        c.part(lambda q:(q.ell(x,y,13,11,D1),q.ell(x,y+6,11,7,D1)),ombre=lambda q:q.ell(x,y+9,9,5,VE))
        X=x;ec=5
    else:
        c.part(lambda q:(q.ell(x+2,y,12,11,D1),q.ell(x-9,y+4,9,6,D1)),ombre=lambda q:q.ell(x-8,y+10,10,4,VE));X=x-2;ec=4
        if gueule:c.part(lambda q:q.poly([(x-18,y+5),(x-4,y+6),(x-14,y+7+gueule)],(150,60,70)))
    def g(q):
        for s in(-1,1):
            e=X+s*ec
            if yeux=="o":q.ell(e,y-2,2.4,3.2,BLANC);q.rect(e-1-(not face),y-3,e-(not face),y,K)
            elif yeux=="-":q.line([(e-2,y-1),(e+2,y-1)],1,K)
            elif yeux=="^":q.line([(e-2,y),(e,y-3),(e+2,y)],1,K)
            elif yeux==">":q.line([(e-s*2,y-3),(e+s*1,y-1),(e-s*2,y+1)],1,K)
        if face:q.rect(x-3,y+5,x-2,y+5,D2);q.rect(x+2,y+5,x+3,y+5,D2);q.line([(x-4,y+9),(x+4,y+9)],1,CR);q.rect(x-3,y+10,x-3,y+11,BLANC)
        else:
            q.px(x-16,y+2,D2);q.px(x-13,y+1,D2)
            if not gueule:q.line([(x-16,y+7),(x-5,y+7)],1,CR);q.px(x-13,y+8,BLANC)
    c.part(g,contour=False)
def bras(c,a,b):c.part(lambda q:q.line([a,b],5,D1))
def marteau(c,m,a):
    e=(m[0]-math.cos(math.radians(a))*16,m[1]-math.sin(math.radians(a))*16);n=(math.sin(math.radians(a))*6,-math.cos(math.radians(a))*6)
    c.part(lambda q:q.line([m,e],2,BOIS));c.part(lambda q:q.line([(e[0]-n[0],e[1]-n[1]),(e[0]+n[0],e[1]+n[1])],7,FER))
    return e
def feu(c,x,y,i,l,dx=-1,dy=0,L=5):
    for k in range(L):
        p=k/(L-1);w=2+p*l*.22+(i+k)%2;q0=(x+dx*l*p,y+dy*l*p+T(i,2,k)*1.5)
        c.part(lambda q:q.ell(q0[0],q0[1],w+1,w,FEU))
    for k in range(L-1):
        p=k/(L-1);w=1+p*l*.12;c.part(lambda q:q.ell(x+dx*l*p,y+dy*l*p+T(i,2,k)*1.5,w+.6,w,JAUNE),contour=False)
def travail(i):
    c=C();sol(c);queue(c,96,70,T(i)*3);aile(c,94,54,T(i,2)*3);corps(c,86,67);enclume(c)
    a,m=[(70,(70,38)),(95,(76,30)),(100,(78,28)),(60,(70,38)),(10,(56,50)),(-8,(54,52)),(8,(56,49)),(38,(64,43))][i]
    b=1 if i in(4,5) else 0;bras(c,(82,64),(52,58));tete(c,82,42+b*2,gueule=0);e=marteau(c,m,a);bras(c,(90,60),m)
    if i in(5,6):etincelles(c,38,55,i,12,20)
    if i==5:etoile(c,38,53,7)
    return c.im
def attente(i):
    c=C();sol(c);queue(c,96,70,T(i)*2);aile(c,94,54,0);corps(c,86,67);enclume(c)
    c.part(lambda q:q.line([(66,58),(66,76)],2,BOIS));c.part(lambda q:q.line([(61,78),(71,78)],7,FER));tete(c,83,41,yeux="-" if i==6 else "o",face=True);bras(c,(80,64),(67,58));bras(c,(94,64),(98,73))
    fumee(c,i,35,52,2,haut=14,col=(230,200,180),taille=2);bulle(c,56,24+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();sol(c);confetti(c,i,11,avant=0);h=r(abs(T(i,1))*7);queue(c,96,70-h,T(i,2)*4);aile(c,94,54-h,5+T(i,2)*6);corps(c,86,67-h);enclume(c,False)
    c.part(lambda q:(q.poly([(35,20),(38,24),(38,46),(32,46),(32,24)],(222,228,238)),q.rect(26,46,44,48,JAUNE),q.rect(33,49,37,56,BOISS)),ombre=lambda q:q.rect(35,20,38,46,(176,186,204)))
    if i%8 in(1,2,3,4,5):feu(c,66,38-h,i,[0,14,26,30,26,14,0,0][i],-.55,-1)
    bras(c,(80,62-h),(68,52-h));bras(c,(94,62-h),(104,50-h));tete(c,82,42-h,yeux="^",gueule=5 if i in(1,2,3,4,5) else 2);confetti(c,i,11,avant=1);return c.im
def erreur(i):
    c=C();sol(c);queue(c,96,72,-3);aile(c,94,58,-9);corps(c,86,68);enclume(c,False)
    c.part(lambda q:(q.line([(20,56),(32,55),(36,57)],3,FERS)));c.part(lambda q:q.line([(40,56),(50,54)],3,FERS))
    c.part(lambda q:q.ell(83,81,24,1.5,(120,180,226)),contour=False)
    bras(c,(80,66),(72,76));bras(c,(94,66),(100,76));tete(c,82,46,yeux=">",gueule=0);fumee(c,i,62,49,3,-10,16,taille=3)
    c.part(lambda q:(q.ell(72,14,10,7,FER),q.ell(84,11,12,8,FER),q.ell(96,14,10,6,FER)),ombre=lambda q:(q.ell(84,20,24,4,FERS),))
    for k in range(9):
        y=21+((k*13+i*7.5)%60);x=62+k*5
        if y<78:c.part(lambda q:q.line([(x,y),(x-1,y+3)],1,(120,190,240)),contour=False)
    bulle(c,40,28+(i%4<2),"!");return c.im
def repos(i):
    c=C();sol(c);b=1 if i in(2,3,4,5) else 0
    def tas(q):q.poly([(26,SOL),(40,70),(64,64),(92,64),(112,72),(122,SOL)],JAUNE)
    c.part(tas,ombre=lambda q:[q.line([(30+k*7,SOL-2-(k*5)%13),(33+k*7,SOL-2-(k*5)%13)],1,(214,160,50)) for k in range(13)])
    queue(c,100,60,-2);c.part(lambda q:q.ell(82,56-b*.6,22,10+b*.6,D1),ombre=lambda q:q.ell(78,65,18,4,VE));aile(c,82,50-b,-8);tete(c,54,54+b,yeux="-")
    if i in(1,5):etoile(c,38 if i==1 else 112,74,4,BLANC)
    fumee(c,i,38,54,2,-5,12,col=(200,200,206),taille=2);zzz(c,i,62,34);return c.im
ETATS=[travail,attente,fete,erreur,repos]
