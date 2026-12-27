"""Hacker cat on a laptop."""
from kit import *
P1=(240,164,84);P2=(206,122,56);CL=(255,238,214);MET=(176,184,198);METS=(128,136,154);ECR=(38,52,78)
def bureau(c):
    c.part(lambda q:(q.rect(12,70,84,73,BOIS),q.rect(18,74,21,SOL,BOISS),q.rect(76,74,79,SOL,BOISS)),ombre=lambda q:q.rect(0,73,100,73,BOISS))
def portable(c,i,mode="code"):
    c.part(lambda q:q.poly([(36,67),(62,67),(64,69),(34,69)],MET))
    c.part(lambda q:q.poly([(18,40),(40,44),(37,67),(20,65)],METS))
    def ecran(q):
        q.poly([(21,43),(37,46),(35,64),(22,62)],(120,30,40) if mode=="err" else ECR)
        if mode=="code":
            for k in range(5):
                l=(6,10,4,8,11,5,9,7)[(k+i)%8];x=24+(k+i)%3*1.5;q.line([(x,46+k*3.4),(x+l*.8,46.6+k*3.4)],1,[VERT,JAUNE,(130,200,240),(236,120,180)][(k+i)%4])
        elif mode=="err":q.line([(25,48),(33,59)],2,BLANC);q.line([(33,49),(25,58)],2,BLANC)
        elif mode=="ok":q.line([(24,54),(28,59),(34,48)],2,(120,230,130))
    c.part(ecran,contour=False)
def queue(c,x,y,b):
    c.part(lambda q:q.line([(x,y),(x+10,y-2),(x+14,y-10-b),(x+11+b*.6,y-18-b)],4,P1),ombre=lambda q:q.ell(x+11+b*.6,y-18-b,4,4,P2))
def corps(c,x,y,h=0):
    c.part(lambda q:(q.ell(x,y,13,14+h,P1),q.ell(x+5,y+7,13,9,P1)),ombre=lambda q:(q.ell(x-9,y+2,6,11,CL),q.line([(x+8,y-9),(x+12,y-4)],2,P2),q.line([(x+11,y-5),(x+15,y)],2,P2)))
def tete(c,x,y,yeux="o",bouche="w",oi=0,reg=0,plat=False):
    for s in(-1,1):
        e=(oi if s<0 else 0)
        if plat:c.part(lambda q:q.poly([(x+s*5,y-8),(x+s*17,y-7),(x+s*11,y-1)],P1))
        else:
            c.part(lambda q:q.poly([(x+s*3,y-9),(x+s*(10+e),y-19+e*.5),(x+s*12,y-4)],P1))
            c.part(lambda q:q.poly([(x+s*6,y-9),(x+s*(9.5+e),y-15+e*.5),(x+s*10,y-7)],ROSE),contour=False)
    c.part(lambda q:(q.ell(x,y,13,11,P1)),ombre=lambda q:(q.ell(x,y+7,8,5,CL),q.line([(x,y-12),(x,y-7)],2,P2),q.line([(x-4,y-11),(x-3,y-8)],1,P2),q.line([(x+4,y-11),(x+3,y-8)],1,P2)))
    def g(q):
        for s in(-1,1):
            e=x+s*6
            if yeux=="o":q.ell(e,y-1,2.6,3,BLANC);q.rect(e-1+reg,y-3,e+reg,y+1,K);q.px(e-1+reg,y-3,(150,220,150))
            elif yeux=="-":q.line([(e-3,y),(e+2,y)],1,K)
            elif yeux=="^":q.line([(e-3,y+1),(e,y-2),(e+3,y+1)],1,K)
            elif yeux=="x":q.line([(e-2,y-3),(e+2,y+1)],1,K);q.line([(e+2,y-3),(e-2,y+1)],1,K)
            q.line([(x+s*10,y+4),(x+s*16,y+3)],1,CL);q.line([(x+s*10,y+6),(x+s*15,y+7)],1,CL)
        q.rect(x-1,y+4,x+1,y+4,(220,110,120))
        if bouche=="w":q.line([(x-3,y+7),(x-1,y+8),(x,y+6),(x+1,y+8),(x+3,y+7)],1,CR)
        elif bouche=="D":q.ell(x,y+8,3.4,2.4,(150,60,70))
        else:q.line([(x-3,y+9),(x,y+7),(x+3,y+9)],1,CR)
    c.part(g,contour=False)
def patte(c,a,b):c.part(lambda q:q.line([a,b],5,P1));c.part(lambda q:q.ell(b[0],b[1],2.6,2,CL),contour=False)
def travail(i):
    c=C();sol(c);queue(c,104,76,T(i,2)*4);corps(c,94,68);bureau(c);portable(c,i)
    a,b=(0,5) if i%2 else (5,0)
    patte(c,(86,61),(60-a*.4,65-a*.8));tete(c,88,46+(i%2),reg=-1);patte(c,(84,64),(50+b*.5,65-b))
    for k in range(3):
        p=((i+k*8/3)%8)/8;x,y=30+k*9+p*4,38-p*30;S=["<>","{}","/*"][k]
        def f(q):
            if S=="<>":q.line([(x,y-2),(x-2,y),(x,y+2)],1,VERT);q.line([(x+3,y-2),(x+5,y),(x+3,y+2)],1,VERT)
            elif S=="{}":q.line([(x,y-2),(x-1,y),(x,y+2)],1,JAUNE);q.line([(x+3,y-2),(x+4,y),(x+3,y+2)],1,JAUNE)
            else:q.line([(x+3,y-2),(x,y+2)],1,(130,200,240))
        c.part(f)
    return c.im
def attente(i):
    c=C();sol(c);queue(c,104,76,T(i)*3);corps(c,94,68);bureau(c);portable(c,2)
    tete(c,88,45,yeux="-" if i==6 else "o",oi=3 if i in(2,3) else 0);patte(c,(86,63),(76,68));patte(c,(92,64),(84,69))
    bulle(c,64,22+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();sol(c);confetti(c,i,3,avant=0);h=r(abs(T(i,1))*11);bureau(c);portable(c,2,"ok")
    queue(c,104,76-h,T(i,2)*5);corps(c,94,67-h);patte(c,(85,60-h),(72,42-h+(i%2)*3));patte(c,(100,60-h),(112,42-h+((i+1)%2)*3))
    c.part(lambda q:(q.line([(88,79-h),(86,83-h)],5,P1),q.line([(100,79-h),(103,83-h)],5,P1)));tete(c,92,44-h,yeux="^",bouche="D");confetti(c,i,3,avant=1);return c.im
def erreur(i):
    c=C();sol(c);queue(c,112,79,-2+T(i)*1.5)
    c.part(lambda q:(q.ell(98,74,18,9,P1)),ombre=lambda q:(q.ell(96,81,16,4,CL),q.line([(100,64),(102,69)],2,P2),q.line([(106,65),(108,70)],2,P2)))
    bureau(c);portable(c,2,"err");fumee(c,i,30,42)
    tete(c,76,63+(i%8 in(2,3)),yeux="x",bouche="n",plat=True);patte(c,(86,74),(91,80));bulle(c,102,42+(i%4<2),"!");return c.im
def repos(i):
    c=C();sol(c);b=1 if i in(2,3,4,5) else 0
    bureau(c);c.part(lambda q:q.rect(24,67,62,69,MET))
    c.part(lambda q:q.ell(48,58-b*.6,22,9+b*.6,P1),ombre=lambda q:(q.line([(50,48),(52,54)],2,P2),q.line([(57,48),(59,55)],2,P2),q.line([(63,51),(65,57)],2,P2)))
    c.part(lambda q:q.line([(68,60),(64,65),(50,66),(40,65)],4,P1),ombre=lambda q:q.ell(40,65,4,3,P2));tete(c,33,55+b,yeux="-");zzz(c,i,50,38)
    c.part(lambda q:(q.rect(98,72,108,SOL,(214,66,60)),q.line([(109,75),(111,75),(111,79),(109,79)],1,(214,66,60))));fumee(c,i,103,68,2,haut=12,col=(220,220,224),taille=2);return c.im
ETATS=[travail,attente,fete,erreur,repos]
