"""Donkey and coachman."""
from kit import *
def bout(x,y,a,l):a=math.radians(a);return x-math.sin(a)*l,y+math.cos(a)*l   # angle>0 = vers l'avant (gauche)
def jambe(c,x,y,a,b,loin=False,l1=9,l2=9):
    g=GRS if loin else GR
    k=bout(x,y,a,l1);p=bout(*k,b,l2)
    def f(q):
        q.line([(x,y),k,p],5,g);h=bout(*p,b,2);q.line([p,h],5,CR)
    c.part(f)
def queue(c,x,y,b):
    e=(x+6,y+5+b);t=(x+8,y+12+b*1.5)
    c.part(lambda q:(q.line([(x,y),e,t],2,GRS),q.ell(t[0],t[1]+1,2,3,CR)))
def corps(c,x,y,rot=0):
    if not rot:
        c.part(lambda q:(q.ell(x,y,18,10,GR),q.ell(x-9,y-1,10,10,GR),q.ell(x+9,y-1,10,10,GR)),
               ombre=lambda q:(q.ell(x,y+11,17,6,GRC),))
    else:
        c.part(lambda q:(q.ell(x+7,y+7,12,11,GR),q.poly([(x-12,y-15),(x+2,y-14),(x+18,y+2),(x+4,y+16),(x-9,y+6)],GR),q.ell(x-6,y-7,8,10,GR)),
               ombre=lambda q:(q.ell(x-6,y+8,9,8,GRC),))
def oreille(q,x,y,a,l=17,dos=False):
    t=bout(x,y,180-a,l);m=bout(x,y,180-a,l*.5);n=math.radians(a);u,v=math.cos(n)*3.2,math.sin(n)*3.2
    q.poly([(x-u*.7,y-v*.7),(m[0]-u,m[1]-v),t,(m[0]+u,m[1]+v),(x+u*.7,y+v*.7)],GRS if dos else GR)
    if not dos:
        w=bout(x,y,180-a,l*.72);q.line([bout(x,y,180-a,3),w],2,ROSE)
def collier(c,x,y):
    c.part(lambda q:q.line([(x-5,y-7),(x-1,y),(x+1,y+7)],4,ROUGE))
    c.part(lambda q:q.ell(x-4,y+10,2,2,JAUNE))
def tete_profil(c,x,y,o1=20,o2=34,oeil="o",bouche=0,crin=True):
    c.part(lambda q:oreille(q,x+4,y-5,-o2,dos=True))
    def f(q):
        q.ell(x,y,8,8,GR);q.poly([(x-3,y-6),(x-13,y),(x-12,y+9),(x+3,y+7)],GR);q.ell(x-11,y+4,6,5,GRC)
        if bouche:q.ell(x-9,y+8,4,2+bouche,GRC)
    c.part(f)
    def g(q):
        q.px(x-15,y+2,K);q.px(x-14,y+2,K);q.line([(x-14,y+6),(x-8,y+7)],1,CR)
        if bouche:q.rect(x-13,y+7,x-8,y+7+bouche,(150,60,70))
        if oeil=="o":q.rect(x-5,y-4,x-2,y,BLANC);q.rect(x-5,y-3,x-4,y-1,K)
        elif oeil=="-":q.line([(x-6,y-1),(x-2,y-1)],1,K)
        elif oeil=="fache":q.line([(x-6,y-1),(x-2,y-1)],1,K);q.line([(x-7,y-3),(x-2,y-5)],2,CR)
    c.part(g,contour=False)
    c.part(lambda q:oreille(q,x+2,y-5,-o1))
def tete_face(c,x,y,o1=16,o2=16,yeux="o",bouche="-",regard=0,chapeau=False):
    c.part(lambda q:(oreille(q,x-6,y-6,o1),oreille(q,x+6,y-6,-o2)))
    c.part(lambda q:(q.ell(x,y,9,9,GR),q.ell(x,y+9,9,6,GRC)))
    def g(q):
        q.rect(x-2,y-10,x+2,y-6,CR);q.rect(x-1,y-6,x+1,y-5,CR)
        for s in(-1,1):
            e=x+s*4
            if yeux=="o":q.ell(e,y-1,2.5,3,BLANC);q.rect(e-1+regard,y-2,e+regard,y+1,K);q.px(e-1+regard,y-2,BLANC)
            elif yeux=="-":q.line([(e-2,y),(e+2,y)],1,K)
            else:q.line([(e-2,y+1),(e,y-1),(e+2,y+1)],1,K)
            q.rect(x+s*4-(s>0),y+7,x+s*4+(s<0),y+8,CR)
        if bouche=="-":q.line([(x-2,y+12),(x+2,y+12)],1,CR)
        else:q.ell(x,y+11,4,2.4,(150,60,70));q.rect(x-2,y+9,x+2,y+9,BLANC)
    c.part(g,contour=False)
    if chapeau:
        c.part(lambda q:q.poly([(x-5,y-8),(x+5,y-8),(x,y-20)],ROUGE),ombre=lambda q:(q.line([(x-6,y-11),(x+6,y-14)],2,JAUNE),))
        c.part(lambda q:q.ell(x,y-21,1.5,1.5,BLANC))
def cou(c,a,b,x=8):
    c.part(lambda q:q.poly([(a[0]-7,a[1]+4),(b[0]-3,b[1]+3),(b[0]+7,b[1]-3),(a[0]+9,a[1]-6)],GR))
    c.part(lambda q:q.line([(b[0]+7,b[1]-5),((a[0]+b[0])/2+9,(a[1]+b[1])/2-5),(a[0]+10,a[1]-7)],3,CR),contour=False)
def charrette(c,y,rot,brancard,foin=True):
    c.part(lambda q:q.line([brancard,(80,63+y)],3,BOISS))
    if foin:
        c.part(lambda q:(q.ell(108,51+y,9,8,PAILLE),q.ell(117,53+y,8,7,PAILLE),q.ell(100,54+y,7,6,PAILLE)),
          ombre=lambda q:[q.line([(94+i*5,52+y+(i%3)*2),(98+i*5,49+y+(i%2)*3)],1,PAILLES) for i in range(6)])
        for x,h in((104,45),(112,43)):
            c.part(lambda q:q.poly([(x-2,h+y),(x+3,h+y+1),(x-1,h+8+y)],(240,130,50)))
            c.part(lambda q:q.line([(x,h-1+y),(x+2,h-4+y)],2,VERT),contour=False)
    c.part(lambda q:q.poly([(76,55+y),(129,55+y),(124,68+y),(80,68+y)],BOIS),
      ombre=lambda q:(q.rect(70,59+y,132,59+y,BOISS),q.rect(70,64+y,132,64+y,BOISS),q.rect(70,55+y,132,56+y,BOISC),q.rect(90,55+y,91,70+y,BOISS),q.rect(113,55+y,114,70+y,BOISS)))
    x,z,R=103,SOL-13,12
    def f(q):
        q.ell(x,z,R,R,BOISS);q.ell(x,z,R-3,R-3,(0,0,0,0))
        for i in range(3):
            a=math.radians(rot+i*60);u,v=math.cos(a)*(R-2),math.sin(a)*(R-2);q.line([(x-u,z-v),(x+u,z+v)],2,BOISC)
        q.ell(x,z,2.5,2.5,ROUGE)
    c.part(f)
def bras(c,s,m,coude=None):
    c.part(lambda q:q.line([s]+([coude] if coude else [])+[m],5,BLEU));c.part(lambda q:q.ell(m[0],m[1],2.2,2.2,PEAU))
def cocher(c,y,vue="profil",yeux="o",chap=(0,0),bouche="-",bras_dos=None,debout=0):
    y-=debout
    if bras_dos:bras(c,(92,41+y),*bras_dos)
    if debout:c.part(lambda q:(q.line([(86,52+y),(85,56+y+debout)],5,PANT),q.line([(92,52+y),(93,56+y+debout)],5,PANT)))
    else:
        c.part(lambda q:(q.line([(88,54+y),(77,54+y),(75,61+y)],5,PANT)))
        c.part(lambda q:(q.line([(75,63+y),(72,64+y)],4,CR)))
    c.part(lambda q:(q.ell(89,46+y,7,9,BLEU),q.rect(83,42+y,95,54+y,BLEU)),ombre=lambda q:(q.rect(92,34+y,97,56+y,BLEUS),q.rect(80,53+y,97,55+y,CR)))
    X,Y=88,28+y
    c.part(lambda q:(q.ell(X,Y,7.5,7.5,PEAU),q.ell(X+(-8 if vue=="profil" else 0),Y+1,2,2,PEAU)),ombre=lambda q:(q.rect(X+5,Y-9,X+9,Y+9,PEAUS),))
    c.part(lambda q:(q.line([(83,37+y),(94,37+y)],4,ROUGE)),ombre=None)
    def g(q):
        d=-3 if vue=="profil" else 0
        for e in(-3,2):
            e+=X+d
            if yeux=="o":q.rect(e,Y-2,e+1,Y,K)
            elif yeux=="-":q.line([(e-1,Y-1),(e+1,Y-1)],1,K)
            else:q.line([(e-1,Y),(e,Y-1),(e+1,Y-1),(e+2,Y)],1,K)
        q.poly([(X+d-6,Y+5),(X+d,Y+2),(X+d+5,Y+5),(X+d,Y+4)],(112,66,42))
        if bouche=="o":q.rect(X+d-2,Y+5,X+d+1,Y+6,(150,60,70))
        q.px(X+d-5,Y+2,(238,140,120));q.px(X+d+4,Y+2,(238,140,120))
    c.part(g,contour=False)
    hx,hy=X+chap[0],Y-5+chap[1]
    c.part(lambda q:(q.ell(hx,hy-4,6,6,PAILLE),q.ell(hx,hy,11,2,PAILLE)),ombre=lambda q:(q.rect(hx-6,hy-3,hx+6,hy-2,ROUGE),q.line([(hx-9,hy+1),(hx+9,hy+1)],1,PAILLES)))
def fouet(c,main,manche,pts):
    c.part(lambda q:q.line([manche]+pts,1,(236,190,130)));c.part(lambda q:q.line([main,manche],2,BOISS))
def travail(i):
    c=C();t=2*math.pi*i/N;by=r(math.sin(t)*2.4);cy=r(math.sin(t*2+1)*1);sol(c,i*17/N*1.0*2)
    x,y=46,55-1+by
    A=lambda p,f,b:(f*math.sin(t+p),f*math.sin(t+p)-b*max(0,math.cos(t+p)))
    av=[A(0,48,60),A(.7,48,60)];ar=[A(2.6,46,45),A(3.2,46,45)]
    jambe(c,x-10,y+6,*av[1],True);jambe(c,x+13,y+6,*ar[1],True)
    queue(c,x+17,y-6,-7+2*math.sin(t*2))
    corps(c,x,y)
    h=(24+r(math.cos(t)*1.5),34+by+r(math.sin(t+1)))
    cou(c,(x-13,y-2),h)
    jambe(c,x-12,y+7,*av[0]);jambe(c,x+12,y+7,*ar[0])
    c.part(lambda q:q.line([(x+2,y-10),(x+3,y+9)],3,ROUGE),contour=False)
    collier(c,x-14,y-1)
    tete_profil(c,*h,38+12*math.sin(t),52+12*math.sin(t+.5),bouche=1 if i%4<2 else 0)
    charrette(c,cy,i*60/N*2+7,(x+2,y+4))
    # fouet : claque en l'air, bien au-dessus du dos de l'âne
    F=[((99,31),(106,24),[(114,20),(122,24),(127,32)]),((97,26),(103,17),[(112,10),(122,10),(129,16)]),
       ((92,18),(95,9),[(104,3),(115,4),(124,9)]),((80,20),(74,11),[(80,4),(92,3),(102,6)]),
       ((75,26),(66,20),[(60,12),(58,7),(54,11)]),((75,28),(66,24),[(58,17),(55,11),(51,14)]),
       ((77,30),(69,27),[(62,27),(59,22),(55,24)]),((88,31),(90,22),[(98,20),(107,24),(112,20)])][i]
    cocher(c,cy,bouche="o" if i in(3,4,5) else "-",chap=(1 if i%4<2 else 0,-1 if i%4<2 else 0))
    c.part(lambda q:q.line([(84,49+cy),(77,51+cy)],3,BLEUS))
    c.part(lambda q:q.line([(76,51+cy),(60,46+by),(x-12,y-6)],1,(120,74,44)),contour=False)
    m,ma,l=F;m,ma,l=(m[0],m[1]+cy),(ma[0],ma[1]+cy),[(a,b+cy) for a,b in l]
    fouet(c,m,ma,l);bras(c,(90,43+cy),m)
    if i in(4,5):
        etoile(c,l[-1][0]-1,l[-1][1]+1,7 if i==4 else 9);etoile(c,l[-1][0]-1,l[-1][1]+1,3 if i==4 else 4,BLANC)
    for k in range(3):
        p=((i+k*8/3)%8)/8;c.part(lambda q:q.ell(66+p*16+k*2,SOL-1-p*7,3.4-p*2.4,2.8-p*2,(214,196,172)),contour=False)
    return c.im
def ane_debout(c,dy=0,ti=0,jam=((3,-3),(-3,3),(-4,4),(5,-5))):
    x,y=46,55+dy
    jambe(c,x-9,y+7,*jam[0],True);jambe(c,x+13,y+7,*jam[1],True)
    queue(c,x+17,y-6,ti);corps(c,x,y)
    return x,y
def finir(c,x,y,jam=((-2,2),(4,-3))):
    jambe(c,x-13,y+8,*jam[0]);jambe(c,x+10,y+8,*jam[1])
    c.part(lambda q:q.line([(x+2,y-10),(x+3,y+9)],3,ROUGE),contour=False);collier(c,x-14,y-1)
def attente(i):
    c=C();sol(c);x,y=ane_debout(c,0,[0,1,3,4,3,1,0,-1][i])
    cou(c,(x-13,y-2),(25,38));finir(c,x,y)
    tete_face(c,24,35+(i in(3,4)),14+(12 if i in(5,6) else 0),14+(14 if i in(1,2) else 0),yeux="-" if i==7 else "o",regard=0)
    charrette(c,0,10,(x+2,y+4))
    cocher(c,0,vue="face",yeux="-" if i==4 else "o")
    bras(c,(83,43),(77,52));bras(c,(94,43),(99,50));fouet(c,(99,50),(104,38),[(108,36),(111,40),(110,46)])
    b=[0,0,-1,-2,-2,-1,0,0][i];bulle(c,50,20+b,"?")
    return c.im
CONF=None
def fete(i):
    global CONF
    if not CONF:
        R=random.Random(5);CONF=[(R.uniform(2,W-3),R.uniform(0,H),R.choice([ROUGE,JAUNE,VERT,BLEU,(236,120,180),BLANC]),R.uniform(0,6),R.randint(0,1)) for _ in range(34)]
    c=C();sol(c);t=math.pi*(i%4)/4;s=r(math.sin(t)*9)
    def conf(sel):
        for n,(x,y,k,p,f) in enumerate(CONF):
            if n%3==sel or (sel and n%3):
                Y=(y+i*H/N)%H;X=x+math.sin(p+i*math.pi/4)*2;c.part(lambda q:q.rect(X,Y,X+(1+(i+n)%2),Y+1+f*((i+n+1)%2),k),contour=False)
    conf(0)
    a=s*3.2;jam=((a,a-s*6),(-a,-a-s*3));x,y=ane_debout(c,-s,-6+(i%2)*4,jam+jam)
    cou(c,(x-13,y-2),(25,38-s));finir(c,x,y,((a+6,a-s*5),(-a-4,-a-s*4)))
    tete_face(c,24,35-s,22+s,22+s,yeux="^",bouche="rire",chapeau=True)
    s2=r(abs(math.sin(math.pi*((i+2)%4)/4))*5)
    charrette(c,0,10,(x+2,y+4))
    g=(i%4) in(1,2)
    cocher(c,0,vue="face",yeux="^",bouche="o",debout=s2+3,chap=(0,[0,-2,-4,-2][(i+2)%4]),bras_dos=((101,25-s2+g*3),(99,35-s2)))
    bras(c,(84,41-s2-3),(75,22-s2+(not g)*3),(77,33-s2))
    conf(1);return c.im
def erreur(i):
    c=C();sol(c);x,y=47,58
    b=[0,0,-1,-1,0,0,-1,-1][i]
    queue(c,x+16,y+10,2 if i%4<2 else 0)
    jambe(c,x-6,y+4,8,2,True,9,11)
    c.part(lambda q:(q.line([(x+8,y+14),(x-1,y+21)],6,GRS),q.line([(x-4,y+21),(x-6,y+21)],5,CR)))
    corps(c,x,y,1)
    cou(c,(x-9,y-11),(30,32+b))
    jambe(c,x-9,y+3,4,0,False,10,9)
    c.part(lambda q:(q.ell(x+9,y+12,8,8,GR),q.line([(x+7,y+20),(x-6,y+22)],5,GR),q.line([(x-10,y+22),(x-12,y+20)],5,CR)))
    collier(c,x-13,y-12)
    tete_profil(c,27,28+b,64+(8 if i in(2,3) else 0),80,oeil="fache")
    if i in(3,4,5,6):
        k=i-3
        for d,u in((0,0),(4,3)):c.part(lambda q:q.ell(9-k*1.6-d*.6,34+u+k*.4,2.6-k*.3,2.1-k*.25,BLANC))
    charrette(c,0,10,(x+8,y+4))
    cocher(c,0,vue="profil",chap=(3,-1))
    # il tire sur les rênes, sans effet
    d=[0,1,2,2,2,1,0,0][i]
    c.part(lambda q:q.line([(75+d,47),(56,46),(x-10,y-14)],1,(120,74,44)),contour=False)
    bras(c,(86,43),(76+d,47));bras(c,(94,43),(103,28+(i%4<2)*2),(103,38))
    bulle(c,61,17+(i%4<2),"!")
    g=i%4;c.part(lambda q:q.ell(76-g,22+g*2,1,1.6,(130,200,240)),contour=(g<3))
    return c.im
def repos(i):
    c=C();sol(c);x,y=ane_debout(c,0,[0,1,2,1,0,-1,-1,0][i]);b=1 if i in(2,3,4,5) else 0
    cou(c,(x-13,y),(25,47+b));finir(c,x,y)
    c.part(lambda q:[q.line([(8+k*3,SOL+1),(6+k*3+k%3,SOL-5-k%2*2)],2,VERT) for k in range(5)])
    tete_profil(c,24,46+b,70,84,oeil="-")
    charrette(c,0,10,(x+2,y+4))
    cocher(c,0,vue="profil",yeux="-",chap=(-3,4+b))
    bras(c,(87,44),(80,51))
    for k in range(3):
        p=((i+k*8/3)%8)/8;ztxt(c,76-p*9+math.sin(p*7)*2,16-p*14,2+r(p*3))
    return c.im
ETATS=[travail,attente,fete,erreur,repos]
