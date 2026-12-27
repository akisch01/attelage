"""Owl scribe with quill and candle."""
from kit import *
M1=(150,104,78);M2=(110,74,58);CR1=(240,220,184);BE=(244,170,62);PAP=(250,240,214);PAPS=(222,204,166);ENC=(44,48,86);CIRE=(250,246,232)
def table(c):c.part(lambda q:(q.rect(8,68,100,72,BOIS),q.rect(14,73,18,SOL,BOISS),q.rect(90,73,94,SOL,BOISS)),ombre=lambda q:q.rect(0,72,120,72,BOISS))
def bougie(c,i,x=20,h=16,on=True):
    c.part(lambda q:q.rect(x-5,65,x+5,67,JAUNE));c.part(lambda q:q.rect(x-3,66-h,x+3,64,CIRE),ombre=lambda q:q.rect(x+2,0,x+3,70,PAPS))
    if on:
        c.part(lambda q:q.poly([(x-3,64-h),(x+T(i,2)*1.4,54-h),(x+3,64-h)],(255,140,50)));c.part(lambda q:q.ell(x,62-h,1,2,JAUNE),contour=False)
    else:c.part(lambda q:q.line([(x,64-h),(x+1,62-h)],1,K),contour=False);fumee(c,i,x+1,60-h,3,0,16,taille=2)
def encrier(c,x=78):c.part(lambda q:(q.rect(x-5,60,x+5,67,ENC),q.rect(x-3,57,x+3,60,ENC)),ombre=lambda q:q.rect(x-4,61,x-3,65,(120,128,180)))
def feuille(c,i,lignes=5):
    c.part(lambda q:q.poly([(34,58),(66,58),(70,67),(30,67)],PAP));
    c.part(lambda q:[q.line([(37-k,60+k*2),(37-k+(24 if k<lignes else 0),60+k*2)],1,ENC) for k in range(min(3,lignes))],contour=False)
def corps(c,x,y,b=0):
    c.part(lambda q:(q.ell(x-6,SOL-1,5,2,BE),q.ell(x+6,SOL-1,5,2,BE)));c.part(lambda q:q.ell(x,y,17,18+b,M1),ombre=lambda q:(q.ell(x-3,y+4,11,14,CR1),[q.line([(x-10+k%3*6+(k//3%2)*3,y-3+k//3*5),(x-8+k%3*6+(k//3%2)*3,y-1+k//3*5),(x-6+k%3*6+(k//3%2)*3,y-3+k//3*5)],1,M2) for k in range(9)]))
def tete(c,x,y,yeux="o",reg=(0,0),inc=0,encre=False):
    for s in(-1,1):c.part(lambda q:q.poly([(x+s*5,y-9),(x+s*(17+inc*s),y-19),(x+s*15,y-3)],M2))
    c.part(lambda q:q.ell(x,y,17,13,M1),ombre=lambda q:q.ell(x,y-13,6,5,M2))
    for s in(-1,1):
        c.part(lambda q:q.ell(x+s*7,y,7.4,7.4,CR1),contour=False)
        def f(q):
            e=x+s*7
            if yeux=="o" or (yeux=="1" and s>0):q.ell(e,y,5,5,BE);q.ell(e+reg[0],y+reg[1],2.6,2.6,K);q.px(e+reg[0]-1,y+reg[1]-1,BLANC)
            elif yeux=="-" or yeux=="1":q.line([(e-4,y),(e-2,y+2),(e+2,y+2),(e+4,y)],1,K)
            elif yeux=="^":q.line([(e-4,y+1),(e-2,y-1),(e+2,y-1),(e+4,y+1)],1,K)
            elif yeux=="@":q.ell(e,y,5,5,BE);q.line([(e-3,y-3),(e+3,y+3)],1,K);q.line([(e+3,y-3),(e-3,y+3)],1,K)
        c.part(f,contour=False)
    c.part(lambda q:q.poly([(x-3,y+3),(x+3,y+3),(x,y+9)],BE))
    if encre:c.part(lambda q:(q.ell(x-9,y-8,5,3.5,ENC),q.ell(x+11,y+6,3,3,ENC),q.rect(x-11,y-6,x-10,y+1,ENC)),contour=False)
def aile(c,a,b,w=8):c.part(lambda q:q.line([a,((a[0]+b[0])/2,(a[1]+b[1])/2+2),b],w,M2))
def plume(c,x,y,a):
    e=(x+math.sin(math.radians(a))*24,y-math.cos(math.radians(a))*24);m=((x+e[0])/2,(y+e[1])/2)
    c.part(lambda q:q.poly([(x+(e[0]-x)*.3,y+(e[1]-y)*.3),(m[0]-4,m[1]-1),(e[0]-2,e[1]),(e[0]+2,e[1]+1),(m[0]+4,m[1]+3)],BLANC),ombre=lambda q:q.line([(x,y),e],1,(170,190,214)));c.part(lambda q:q.line([(x,y),(x+(e[0]-x)*.35,y+(e[1]-y)*.35)],1,BE))
def travail(i):
    c=C();sol(c);corps(c,104,64);table(c);bougie(c,i);encrier(c);feuille(c,i,1+i//3);px=40+[0,6,12,18,24,14,4,0][i];py=62+(i%2)*1.5
    aile(c,(94,60),(px+10,56));plume(c,px,py,28+(i%2)*10);tete(c,100,40+(i%2),reg=(-2,1))
    for k in range(3):
        p=((i+k*8/3)%8)/8;x,y=34+k*10-p*6,50-p*34;c.part(lambda q:(q.rect(x,y,x+7,y+8,PAP),),ombre=lambda q:[q.line([(x+1,y+2+m*2),(x+5,y+2+m*2)],1,ENC) for m in range(3)])
    return c.im
def attente(i):
    c=C();sol(c);corps(c,104,64);table(c);bougie(c,i);encrier(c);feuille(c,i,3);plume(c,78,60,18);aile(c,(92,60),(84,70));inc=5 if i in(3,4,5) else 0
    tete(c,100+inc*.3,40,yeux="-" if i==7 else "o",inc=inc*.6);bulle(c,68,26+[0,0,-1,-2,-2,-1,0,0][i],"?");return c.im
def fete(i):
    c=C();sol(c);confetti(c,i,31,avant=0);h=r(abs(T(i))*8);corps(c,104,64-h);table(c);bougie(c,i);encrier(c);plume(c,78,60,18);y=24-h+8
    aile(c,(92,58-h),(74,40-h));aile(c,(116,58-h),(128,44-h+T(i,2)*3));tete(c,102,40-h,yeux="^")
    c.part(lambda q:(q.rect(38,y,72,y+24,PAP)),ombre=lambda q:([q.line([(42,y+4+m*4),(42+(24,20,26,16)[m],y+4+m*4)],1,ENC) for m in range(4)],));c.part(lambda q:(q.rect(35,y-3,75,y,PAPS),q.rect(35,y+24,75,y+27,PAPS)));c.part(lambda q:q.ell(65,y+20,4,4,ROUGE));confetti(c,i,31,avant=1);return c.im
def erreur(i):
    c=C();sol(c);corps(c,104,64);table(c);bougie(c,i,on=False)
    c.part(lambda q:q.poly([(34,58),(66,58),(70,67),(30,67)],PAP),ombre=lambda q:(q.ell(54,63,10,4,ENC),q.ell(40,60,3,1.5,ENC)))
    c.part(lambda q:(q.rect(66,61,74,68,ENC),q.rect(62,62,66,67,ENC)));c.part(lambda q:(q.rect(56,68,60,72+min(i,5)*2,ENC),q.rect(62,68,63,71+i%3,ENC)),contour=False)
    for x,y in((40,79),(52,80),(66,78),(30,80)):c.part(lambda q:q.poly([(x-4,y+1),(x-2,y-4),(x+2,y-3),(x+5,y),(x+2,y+3),(x-2,y+3)],PAP),ombre=lambda q:q.line([(x-2,y),(x+2,y-1)],1,PAPS))
    aile(c,(92,58),(86,40+(i%4<2)*2));aile(c,(116,58),(119,40+(i%4<2)*2));tete(c,102,42,yeux="@",encre=True);bulle(c,70,26+(i%4<2),"!");return c.im
def repos(i):
    c=C();sol(c);b=1 if i in(2,3,4,5) else 0;corps(c,104,64,b*.5);table(c);bougie(c,i,h=7);encrier(c);plume(c,78,60,18)
    for k,(col,l) in enumerate(((ROUGE,30),(BLEU,26),(VERT,28))):c.part(lambda q:q.rect(36,63-k*5,36+l,67-k*5,col),ombre=lambda q:q.rect(36+l-3,62-k*5,36+l,68-k*5,PAP))
    aile(c,(94,58),(96,74));tete(c,102,42+b,yeux="1" if i==0 else "-");zzz(c,i,74,34);return c.im
ETATS=[travail,attente,fete,erreur,repos]
