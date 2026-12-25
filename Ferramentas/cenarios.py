"""Placas e cartazes dos cenários (BG.BIN): cada cenário é um mapa de blocos de 16x16 em páginas de 256 cores."""
import struct,hashlib,os,sys,lz
import numpy as np
from PIL import Image,ImageDraw
from imagens import Tim,abre,caixa,letreiro,cola,fnt
# letra miúda 3x5 (só maiúsculas)
P={'A':'757 55','B':'65656','C':'74447','D':'65556','E':'74647','F':'74644','G':'74557','H':'55755','I':'72227','J':'11157','K':'55655','L':'44447','M':'57755','N':'65555','O':'75557','P':'75744','Q':'75571','R':'75655','S':'74717','T':'72222','U':'55557','V':'55552','X':'55255','Y':'55222','Z':'71247',
 '0':'75557','2':'71747','3':'71717','5':'74717','7':'71122','8':'75757','¥':'52722','/':'11244',':':'02020','!':'22202','.':'00002',' ':'00000','É':'74647','Í':'72227','Ç':'74447','Ã':'75755','Á':'75755','Õ':'75557','-':'00700'}
P['A']='75755'
ACENTO={'É':2,'Í':2,'Á':2,'Ã':6,'Õ':6}
def larg3(s): return 4*len(s)-1
class Cena:
    def __init__(s,b):
        s.I=abre(b); s.m=lz.desc(s.I[0]+bytes(400))[0]; S=abre(s.m); s.E=np.frombuffer(S[0][8:8+(len(S[0])-8)//8*8],'u1').reshape(-1,8)
        s.Z=abre(s.I[1]); s.T=[Tim(lz.desc(x+bytes(400))[0]) for x in s.Z]; s.C=[np.frombuffer(L[8:8+2*L[4]*L[5]],'<u2').reshape(L[5],L[4]) for L in S[1:]]
        s.h,s.w=[16*k for k in s.C[0].shape]; s.uso={}
        for i,c in enumerate(s.C):
            for (y,x),v in np.ndenumerate(c):
                p=s.pag(v)
                if p: s.uso.setdefault(p,[]).append((i,y,x))
        s.rgb=s.desenha(); s.o=s.rgb.copy()
    def pag(s,c):
        if c>=len(s.E): return None
        e=s.E[c]; p=((int(e[2])|int(e[3])<<8)>>6)-489
        return (p,int(e[0]),int(e[1])) if 0<=p<len(s.T) else None
    def bloco(s,p,u,v): t=s.T[p]; b=t.a[v:v+16,u:u+16]; return b,t.cor()[b],np.array([k!=0 for k in t.pal[0]])[b]
    def desenha(s):
        o=np.zeros((s.h,s.w,3),float); s.topo=np.full((s.h,s.w),-1)
        for i,c in enumerate(s.C):
            for (y,x),v in np.ndenumerate(c):
                p=s.pag(v)
                if not p: continue
                b,q,ok=s.bloco(*p); Y,X=slice(y*16,y*16+16),slice(x*16,x*16+16); o[Y,X][ok]=q[ok]; s.topo[Y,X][ok]=i
        return o
    def pinta(s,f,z=4):
        """desenha em tamanho z vezes maior e mistura"""
        I=Image.new('RGBA',(s.w*z,s.h*z),(0,0,0,0)); f(I,z); s.mistura(I,z)
    def recorte(s,x0,y0,x1,y1,f,z=4):
        """idem, só numa região; f recebe coordenadas relativas"""
        w,h=x1-x0,y1-y0; I=Image.new('RGBA',(w*z,h*z),(0,0,0,0)); f(I,z)
        a=np.asarray(I).astype(float); al=a[...,3:]/255; pm=(a[...,:3]*al).reshape(h,z,w,z,3).mean((1,3)); al=al.reshape(h,z,w,z,1).mean((1,3))
        s.rgb[y0:y1,x0:x1]=pm+s.rgb[y0:y1,x0:x1]*(1-al)
    def mini(s,t,cx,y,cor,vert=0,incl=0):
        """letra 3x5 centrada em cx; na vertical cx é a esquerda e y o centro (1 sobe, 2 desce); incl desce a linha"""
        w=larg3(t); x=cx-w//2
        for i,c in enumerate(t):
            L=[int(k) for k in P[c]]
            if c in ACENTO: L=[ACENTO[c]]+L
            for r,l in enumerate(L):
                for k in range(3):
                    if l>>(2-k)&1:
                        px,py=4*i+k,r-(c in ACENTO)
                        if vert==1: X,Y=cx+py,y+w//2-px
                        elif vert==2: X,Y=cx+4-py,y-w//2+px
                        else: X,Y=x+px,y+py+int(round(px*incl))
                        s.rgb[Y,X]=cor
            if c=='Ç': 
                if not vert: s.rgb[y+5+int(round((4*i+1)*incl)),x+4*i+1]=cor
    def letra(s,t,cx,by,cor,fonte='tahomabd.ttf',tam=9,larg=None):
        """letra comum (sem serrilhado suave), centrada, base em by"""
        for fo,k in((fonte,tam),(fonte,tam-1),('tahoma.ttf',tam),('tahoma.ttf',tam-1)):
            I=Image.new('L',(s.w,s.h),0); d=ImageDraw.Draw(I); d.fontmode='1'; d.text((cx,by),t,255,font=fnt(fo,k),anchor='ms'); m=np.asarray(I)>127; x=np.where(m.any(0))[0]
            if not larg or x[-1]-x[0]<larg: break
        else: raise AssertionError((t,x[-1]-x[0]+1,larg))
        s.rgb[m]=cor
    def liso(s,x0,y0,x1,y1,ref=None):
        """apaga: cada linha recebe a cor mediana das bordas (ou das colunas de referência)"""
        for y in range(y0,y1):
            r=s.o[y,ref[0]:ref[1]] if ref else np.concatenate([s.o[y,max(0,x0-2):x0],s.o[y,x1:x1+2]]); s.rgb[y,x0:x1]=np.median(r,0)
    def textura(s,x0,y0,x1,y1,claro):
        """apaga letras sobre fundo com textura: troca os pontos fora do padrão (claro(cor) falso) por pontos vizinhos do fundo"""
        R=s.o[y0:y1,x0:x1].copy(); ok=claro(R); g=np.random.default_rng(1); ys,xs=np.where(ok)
        for y,x in zip(*np.where(~ok)):
            d=np.abs(ys-y)*2+np.abs(xs-x); k=np.argsort(d,kind='stable')[:12]; j=k[g.integers(len(k))]; s.rgb[y0+y,x0+x]=R[ys[j],xs[j]]
    def fecha(s,nome):
        """devolve o pacote com as páginas mudadas"""
        novo=np.clip(s.rgb.round(),0,255); M=(np.abs(novo-s.o)>0).any(-1); mud=set(); conta={}; 
        for i,c in enumerate(s.C):
            for (y,x),v in np.ndenumerate(c):
                Y,X=slice(y*16,y*16+16),slice(x*16,x*16+16); m=M[Y,X]&(s.topo[Y,X]==i)
                if not m.any(): continue
                p=s.pag(v); t=s.T[p[0]]; b=t.a[p[2]:p[2]+16,p[1]:p[1]+16]; r=t.perto(novo[Y,X].astype(int)); n=np.where(m,r,b).astype(b.dtype)
                conta.setdefault(p,[]).append(((i,y,x),n))
        ind=lambda i,y,x: struct.unpack_from('>I',s.m,4+4*(i+1))[0]+8+4*(len(s.C)+1)+8+2*(y*s.C[i].shape[1]+x)
        usados={int(v) for c in s.C for v in c.ravel()}; ent=[k for k in range(1,len(s.E)) if k not in usados]; s.m=bytearray(s.m)
        modelo={s.pag(v)[0]:v for c in s.C for v in c.ravel() if s.pag(v)}
        for p,l in conta.items():
            grupos={}
            for pos,n in l: grupos.setdefault(n.tobytes(),(n,[]))[1].append(pos)
            livre={(y,x) for (_,y,x),_ in l}=={(y,x) for _,y,x in s.uso[p]}  # as duas camadas podem repetir o bloco no mesmo lugar
            for n,L in grupos.values():
                q=p
                if livre: livre=False
                else:   # o bloco aparece em outro lugar que não muda: usa um bloco vago
                    vago=lambda g:next(((g,u,v) for v in range(240,-1,-16) for u in range(240,-1,-16) if (g,u,v) not in s.uso and not s.T[g].a[v:v+16,u:u+16].any()),None)
                    q=next(z for z in map(vago,[p[0]]+[g for g in range(len(s.T)) if g!=p[0]]) if z); print('  cenário',nome,'bloco novo',q)
                    if q[0]!=p[0]:  # outra página, outra paleta
                        i,y,x=L[0]; n=s.T[q[0]].perto(np.where(n[...,None]>=0,novo[y*16:y*16+16,x*16:x*16+16],0).astype(int))
                    s.uso[q]=L; k=ent.pop()
                    v=s.C[L[0][0]][L[0][1],L[0][2]]; o=20+4*len(s.C)+8*k; assert struct.unpack_from('>I',s.m,4)[0]==0
                    s.m[o:o+8]=s.m[20+4*len(s.C)+8*int(modelo[q[0]]):][:8]; s.m[o]=q[1]; s.m[o+1]=q[2]
                    for i,y,x in L: assert struct.unpack_from('<H',s.m,ind(i,y,x))[0]==s.C[i][y,x]; struct.pack_into('<H',s.m,ind(i,y,x),k)
                    s.novo=True
                s.T[q[0]].a[q[2]:q[2]+16,q[1]:q[1]+16]=n; mud.add(q[0])
        for q in mud: s.Z[q]=lz.comp(s.T[q].bytes())
        I=list(s.I); I[1]=caixa(s.Z)
        if getattr(s,'novo',0): I[0]=lz.comp(bytes(s.m))
        return caixa(I)
LOJAS=(7,17,21,29,60,78,85,92,96,64); MEDS=(22,61,79,97)
LAR=[(0,(255,150,40)),(.5,(247,107,33)),(1,(231,74,24))]
BR=[(0,(255,255,255)),(1,(255,255,255))]
def um(c): return [(0,c),(1,c)]
def logo_loja(s,x0,y0,x1,y1,cy=.5,al=255,cores=LAR,bor=(24,16,74)):
    w,h=x1-x0,y1-y0
    def f(I,z):
        O=letreiro('MEDABOTERS','impact.ttf',160,(w-14)*z,int(h*.5)*z,cores,bor,z*3//2,deita=.25)
        if al<255: O.putalpha(O.getchannel('A').point(lambda v:v*al//255))
        cola(I,O,w/2*z,h*cy*z)
    s.recorte(x0,y0,x1,y1,f)
def edita(e,s):
    PR=(24,24,24)
    if e==6:
        s.liso(215,210,250,222,(213,215)); s.letra('JORNAL',233,220,PR,'tahomabd.ttf',9,37)
        s.liso(239,60,267,71,(238,240)); s.mini('REVE-',253,60,(180,60,50)); s.mini('LANDO',253,66,(180,60,50))
    if e in LOJAS:
        for x0,y0,x1,y1,lim in((22,24,44,30,330),(22,30,44,35,330),(22,40,44,47,330),(32,209,55,215,520),(32,216,55,222,520),(32,226,55,231,520)):
            C=s.o[y0:y1,x0:x1]; L=C.sum(-1); s.rgb[y0:y1,x0:x1]=np.where((L<lim)[...,None],np.median(C[L>=lim],0),C)
        for cx,ys in((33,(24,30,41)),(44,(209,216,226))):
            for y,t in zip(ys,('VAGAS','¥750','¥850')): s.mini(t,cx,y,(56,56,56))
        s.liso(223,209,250,216,(222,224)); s.mini('NOVO!',237,210,(255,255,255))
    if e in MEDS:
        logo_loja(s,71,15,139,44,.45); logo_loja(s,218,208,300,246,.45,190)
    if e==95: logo_loja(s,200,34,310,80,.5,255,um((132,132,41)),(8,57,41))
    if e==24:
        for y,ref in((29,None),(415,None)):
            R=s.o[y-10:y+11,245:269]; G=(R[...,0]>R[...,1]*.9)&(R[...,0]>40); s.rgb[y-10:y+11,245:269]=np.where(G[...,None],np.median(R[~G],0),R)
            s.mini('TEMPLO',257 if y==29 else 256,y-2,(222,165,49))
    if e==46:
        s.liso(48,317,170,336,(45,47))
        def f(I,z):
            cola(I,letreiro('QUIZ','ariblk.ttf',120,32*z,11*z,um((90,90,206)),(222,239,247),z//2),20*z,9*z); cola(I,letreiro('MEDABOT','ariblk.ttf',120,76*z,13*z,um((206,82,82)),(222,239,247),z//2),80*z,10*z)
        s.recorte(48,317,170,337,f)
    if e in(49,50):
        x=331 if e==49 else 16; s.rgb[18:26,x+1:x+30]=s.o[17,x+15]; s.mini('REGRAS',x+15,19,(222,24,24))
    if e==53:
        s.liso(140,28,215,38,(216,220)); s.letra('Apoio: Medabot S.A.',178,36,PR,'arialbd.ttf',8,76); s.rgb[28:38,139:216]=np.where((s.rgb[28:38,139:216]==24).all(-1)[...,None],s.rgb[28:38,139:216],(231,239,239))
        s.liso(143,41,372,61,(130,142))
        s.recorte(143,40,372,61,lambda I,z:cola(I,letreiro('TESTE PARA A HEROÍNA DA NOVELA','ariblk.ttf',120,220*z,12*z,um((206,49,66)),(222,214,231),z//2,(173,140,206),(z,z)),114*z,11*z))
    if e==63:
        s.textura(298,600,340,610,lambda R:R.sum(-1)>270); s.mini('RUÍNAS DA',319,600,(66,49,33)); s.mini('MEDALHA',319,606,(66,49,33))
    if e==72:
        s.liso(219,180,266,186,(217,219)); s.mini('LAB. MEDABOT',242,180,(40,40,40))
    if e==73:
        s.liso(58,443,144,457,(57,59))
        s.recorte(58,443,144,457,lambda I,z:cola(I,letreiro('LAB. MEDABOT','ariblk.ttf',120,78*z,9*z,um((247,247,247)),(140,123,148),z//2),43*z,7*z))
    if e==74: s.rgb[505:512,150:365]=s.o[504:505,150:365]
    if e==100:
        s.liso(91,90,160,100,(89,91)); s.letra('INSCRIÇÕES',126,99,(16,66,66),'tahomabd.ttf',9,72)
    if e==102:
        s.textura(202,24,294,40,lambda R:(R.sum(-1)>330)&(R.sum(-1)<470))
        s.recorte(200,23,296,41,lambda I,z:cola(I,letreiro('TREINO DIÁRIO','georgiab.ttf',120,86*z,10*z,um((24,16,16)),(24,16,16),0),48*z,9*z))
        s.textura(618,33,632,62,lambda R:(R.sum(-1)>170)&(R[...,2]<R[...,1]*1.1)); [s.textura(a,62,b,70,lambda R:(R.sum(-1)>110)&(R[...,2]<R[...,1])) for a,b in((618,620),(625,632))]
        s.mini('MENTE E',626,48,(8,16,16),2); s.mini('CORPO',619,48,(8,16,16),2)
    if e==108:
        s.textura(270,74,324,112,lambda R:(R[...,1]-R[...,2])<24)
        for k,t in enumerate(('LANÇAMENTO','EM PREPARO','ALVO: GALÁXIA')): s.mini(t,271+larg3(t)//2,(75,83,92)[k],(214,206,41),0,.32)
    if e==116:
        def f(I,z):
            d=ImageDraw.Draw(I); CI=(0,150,222)
            d.rounded_rectangle((4*z,11*z,101*z,37*z),11*z,fill=CI+(255,))
            cola(I,letreiro('MEDANET','ariblk.ttf',140,88*z,21*z,BR,CI,3*z,(0,74,156),(0,z),deita=.12),52*z,24*z)
        s.recorte(35,40,140,88,f)
    if e==117:
        s.rgb[69:84,186:213]=s.o[68,190]; s.letra('NADA',199,81,(206,16,115),'tahomabd.ttf',9,27)
    if e==44:
        nx=lambda R:(R[...,0]<115)&(R[...,2]>R[...,1])&(R[...,2]<R[...,0]*1.25)
        s.textura(246,433,284,447,nx); s.letra('MEDAL TV',265,444,(181,24,66),'tahomabd.ttf',8,40)
        s.textura(23,262,43,285,nx); s.textura(470,242,492,272,nx)
        for a,(x0,y0,x1,y1) in((90,(471,242,485,271)),(270,(28,260,42,287))):
            f=fnt('tahomabd.ttf',8); I=Image.new('L',(y1-y0+12,14),0); d=ImageDraw.Draw(I); d.fontmode='1'; d.text((0,11),'M.TV',255,font=f,anchor='ls'); I=I.rotate(a,expand=True); m=np.asarray(I)>127
            ys,xs=np.where(m); ys=ys-ys.min(); xs=xs-xs.min(); s.rgb[y0+2+ys,x0+2+xs]=(181,24,66)
        def f(I,z):
            d=ImageDraw.Draw(I); d.rounded_rectangle((55*z,6*z,119*z,57*z),4*z,fill=(41,49,74,255)); 
            V=[(0,(255,214,41)),(1,(255,230,90))]
            cola(I,letreiro('META META!!','ariblk.ttf',90,56*z,10*z,um((247,74,24)),(107,16,16),z),87*z,13*z)
            cola(I,letreiro('PREVISÃO','impact.ttf',150,59*z,17*z,V,(0,115,66),z),87*z,29*z); cola(I,letreiro('DO TEMPO','impact.ttf',150,54*z,12*z,V,(0,115,66),z),87*z,47*z)
        for x0,x1 in((67,81),(143,156)): s.rgb[66:106,x0:x1]=s.o[66:106,40:41]
        s.recorte(25,46,200,112,f)
    return s
TODAS=sorted({6,24,44,46,49,50,53,63,72,73,74,95,100,102,108,116,117,*LOJAS,*MEDS})
def monta(a):
    e,b=a; s=Cena(b); return e,edita(e,s).fecha(e)
def tudo(b):
    b=bytearray(b); T=lz.tab(b)
    from multiprocessing import Pool
    with Pool(4) as p:
        for e,r in p.imap(monta,[(e,bytes(b[T[e][0]:T[e][0]+T[e][1]])) for e in TODAS]):
            o,n=T[e]; lim=(n+2047)//2048*2048; assert len(r)<=lim,(e,len(r),lim); b[o:o+lim]=r.ljust(lim,b'\0'); struct.pack_into('<I',b,4*e,max(len(r),lim-2047))  # a posição dos próximos vem da soma dos tamanhos
    return bytes(b)
