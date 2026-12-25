"""Imagens com texto: abre o TIM dentro dos pacotes, redesenha e recoloca."""
import struct,lz
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fonte import CH
class Tim:
    def __init__(s,b):
        s.b=bytearray(b); fl=struct.unpack_from('<I',s.b,4)[0]; p=8; s.pal=[]
        if fl&8:
            n,_,_,w,h=struct.unpack_from('<IHHHH',s.b,p); s.pal=[struct.unpack_from('<%dH'%w,s.b,p+12+2*w*i) for i in range(h)]; p+=n
        n,_,_,w,h=struct.unpack_from('<IHHHH',s.b,p); s.p=p+12; s.m=fl&7; s.h=h
        d=np.frombuffer(bytes(s.b[s.p:s.p+w*2*h]),np.uint8)
        if s.m==0: a=np.stack([d&15,d>>4],1).reshape(h,w*4)
        elif s.m==1: a=d.reshape(h,w*2)
        else: a=d.view('<u2').reshape(h,w)
        s.a=a.copy(); s.w=s.a.shape[1]
    def bytes(s):
        a=s.a
        d=(a[:,0::2]|a[:,1::2]<<4).astype(np.uint8).tobytes() if s.m==0 else a.astype(np.uint8 if s.m==1 else '<u2').tobytes()
        s.b[s.p:s.p+len(d)]=d; return bytes(s.b)
    def cor(s,k=0): return np.array([[(c&31)*8,(c>>5&31)*8,(c>>10&31)*8] for c in s.pal[k]],int)
    def perto(s,rgb,k=0,opaco=True):
        """índice da paleta mais parecido com cada cor (h,w,3)"""
        P=s.cor(k); d=((rgb[...,None,:]-P)**2).sum(-1).astype(float)
        if opaco: d[...,[i for i,c in enumerate(s.pal[k]) if c==0]]+=1e9
        return d.argmin(-1).astype(s.a.dtype)
def tamanho(b,e,n,usado):
    """o jogo carrega só o tamanho anotado na tabela: se o pacote cresceu, acerta a anotação"""
    if usado>n: print('  entrada',e,'cresceu de',n,'para',usado); struct.pack_into('<I',b,4*e,usado)
class Pacote:
    """arquivo com entradas alinhadas a setor; cada entrada tem sub-itens comprimidos"""
    def __init__(s,b): s.b=bytearray(b); s.T=lz.tab(b); s.m={}
    def subs(s,e):
        o,n=s.T[e]; c=struct.unpack_from('>I',s.b,o)[0]; base=o+8+4*c
        of=[struct.unpack_from('>I',s.b,o+4+4*i)[0] for i in range(c)]+[n-8-4*c]
        return o,n,c,base,of
    def tim(s,e,k):
        if (e,k) not in s.m:
            o,n,c,base,of=s.subs(e); s.m[e,k]=Tim(lz.desc(bytes(s.b[base+of[k]:base+of[k+1]+16]))[0])
        return s.m[e,k]
    def fecha(s):
        for e in sorted({e for e,_ in s.m}):
            o,n,c,base,of=s.subs(e); P=[]
            for i in range(c):
                P.append(lz.comp(s.m[e,i].bytes()) if (e,i) in s.m else bytes(s.b[base+of[i]:base+of[i+1]]))
            q=0;novo=b''
            for i,x in enumerate(P):
                x+=bytes(-len(x)%4); struct.pack_into('>I',s.b,o+4+4*i,len(novo)); novo+=x
            lim=(n+2047)//2048*2048-8-4*c
            print('  entrada',e,len(novo),'de',lim); assert len(novo)<=lim,(e,len(novo),lim)
            s.b[base:base+lim]=novo.ljust(lim,b'\0'); tamanho(s.b,e,n,8+4*c+len(novo))
        return bytes(s.b)
F={}
def fnt(nome,t): return F.setdefault((nome,t),ImageFont.truetype('C:/Windows/Fonts/'+nome,t))
def tela(w,h): I=Image.new('L',(w,h),0); return I,ImageDraw.Draw(I)
FN=('tahomabd.ttf',12)
def larg16():
    """largura das letras grandes (menus do mapa); no teclado elas ocupam 16 pontos fixos"""
    d=tela(1,1)[1]; L={c:int(round(d.textlength(c,font=fnt(*FN)))) for c in CH}; L['♥']=13; L[' ']=4; return L
def letras_nome(t):
    """células de 16x16, 16 por linha, tons de cinza, letra centrada"""
    P=t.cor()[:,0]; t.a[:]=0; f=fnt(*FN); L=larg16()
    for i,c in enumerate(CH):
        I,d=tela(16,16)
        if c=='♥': d.polygon([(8,13),(2,7),(2,4),(5,3),(8,5),(11,3),(14,4),(14,7)],fill=255)
        else: d.text(((16-L[c])//2,13),c,255,font=f,anchor='ls')
        a=np.asarray(I).astype(int); x,y=i%16*16,i//16*16
        t.a[y:y+16,x:x+16]=np.where(a<16,0,np.abs(a[...,None]-P[:15]-np.where(np.arange(15)==0,999,0)).argmin(-1))
def branco(t,s,x,y,fonte='verdanab.ttf',tam=11,caixa=None,k=0,anchor='ls'):
    """texto claro sobre fundo transparente"""
    if caixa: x0,y0,x1,y1=caixa; t.a[y0:y1,x0:x1]=0
    I,d=tela(t.w,t.h); d.text((x,y),s,255,font=fnt(fonte,tam),anchor=anchor); a=np.asarray(I).astype(int)
    m=a>40; r=t.perto(np.repeat(a[...,None],3,-1),k); t.a[m]=r[m]
def larg_txt(s,fonte,tam): return tela(1,1)[1].textlength(s,font=fnt(fonte,tam))
def cabe(s,maxw,fonte='verdanab.ttf',tam=11):
    """maior tamanho de letra em que o texto cabe; por fim usa a letra estreita"""
    for f,t0,m in((fonte,tam,9),('tahomabd.ttf',tam,10),('arialnb.ttf',tam+1,9)):
        for t in range(t0,m-1,-1):
            if larg_txt(s,f,t)<=maxw: return f,t
    raise ValueError((s,maxw))
def esc(t,s,x,y,maxw,anchor='ls',tam=11,k=0):
    f,z=cabe(s,maxw,tam=tam); branco(t,s,x,y,f,z,None,k,anchor)
def limpa(t,caixa,cor=None):
    """apaga uma caixa com o valor de um ponto do fundo"""
    x0,y0,x1,y1=caixa; t.a[y0:y1,x0:x1]=0 if cor is None else t.a[cor[1],cor[0]]
def camada(t,pinta,k=0,z=4):
    """pinta em tamanho z vezes maior, reduz e mistura com a imagem"""
    I=Image.new('RGBA',(t.w*z,t.h*z),(0,0,0,0)); pinta(I,z)
    a=np.asarray(I).astype(float); al=a[...,3:]/255; pm=(a[...,:3]*al).reshape(t.h,z,t.w,z,3).mean((1,3)); al=al.reshape(t.h,z,t.w,z,1).mean((1,3))
    C=t.cor(k); vazio=np.array([c==0 for c in t.pal[k]])[t.a]; fundo=C[t.a].astype(float)
    m=al[...,0]>np.where(vazio,.5,.06); al2=np.where(vazio[...,None],1,al); pm=np.where(vazio[...,None],pm/np.maximum(al,.01),pm)
    r=t.perto((pm+fundo*(1-al2)).round().astype(int),k); t.a[m]=r[m]
def grad(w,h,cores):
    """gradiente vertical ou horizontal: lista de (posição 0-1, cor)"""
    p=np.linspace(0,1,h); return np.stack([np.interp(p,[c[0] for c in cores],[c[1][i] for c in cores]) for i in range(3)],1)[:,None].repeat(w,1).astype(np.uint8)
def letreiro(s,fonte,tam,larg,alt,cores,borda,bl,sombra=None,ds=(0,0),deita=0,horizontal=False):
    """letreiro com gradiente e contorno; devolve imagem RGBA com larg x alt de letra"""
    f=fnt(fonte,tam); x0,y0,x1,y1=f.getbbox(s); M=Image.new('L',(x1-x0+4,y1-y0+4),0); ImageDraw.Draw(M).text((2-x0,2-y0),s,255,font=f)
    M=M.resize((larg,alt),Image.LANCZOS); m=bl+max(map(abs,ds)); W=larg+2*m+int(abs(deita)*alt); H=alt+2*m
    L=Image.new('L',(W,H),0); L.paste(M,(m+(int(deita*alt) if deita<0 else 0),m))
    if deita: L=L.transform((W,H),Image.AFFINE,(1,deita,-deita*(H-m),0,1,0),Image.BICUBIC)
    from PIL import ImageFilter
    B=L.filter(ImageFilter.MaxFilter(2*bl+1)) if bl else L
    O=Image.new('RGBA',(W,H),(0,0,0,0))
    if sombra: S=Image.new('RGBA',(W,H),sombra+(255,)); O.paste(S,ds,B)
    O.paste(Image.new('RGBA',(W,H),borda+(255,)),(0,0),B)
    G=grad(H,W,cores).transpose(1,0,2) if horizontal else grad(W,H,[(( m+c[0]*alt)/H,c[1]) for c in cores])
    g=Image.fromarray(G.copy()).convert('RGBA'); O.paste(g,(0,0),L); return O
def cola(I,O,cx,cy,giro=0):
    if giro: O=O.rotate(giro,Image.BICUBIC,expand=True)
    T=Image.new('RGBA',I.size,(0,0,0,0)); T.paste(O,(int(cx-O.width/2),int(cy-O.height/2))); I.alpha_composite(T)
def miudo(t,linhas,alt,larg,x=0):
    """texto na letra dos menus: uma linha por célula"""
    import fonte_menu
    C=t.cor().sum(1); op=[i for i,c in enumerate(t.pal[0]) if c]; b=max(op,key=lambda i:C[i]); t.a[:]=0
    for i,s in enumerate(linhas):
        px=x
        for c in s:
            if c==' ': px+=3; continue
            R,w=fonte_menu.celula(c)
            for yy in range(11):
                for bx in range(8):
                    if R[yy]>>(7-bx)&1 and 0<=yy+min(0,alt-11)<alt: assert px+bx<larg,(s,px+bx,larg); t.a[i*alt+yy+min(0,alt-11),px+bx]=b
            px+=w
def dialogo(t,linhas,simnao=False,yb=None):
    limpa(t,(18,8,222,56),(120,6)); limpa(t,(14,14,227,50),(120,6)); n=len(linhas); 
    if simnao:
        for i,s in enumerate(linhas): esc(t,s,120,(20 if n==2 else 26)+12*i,204,'ms',10)
        esc(t,'Sim',66,47,40); esc(t,'Não',130,47,40); return
    p={1:0,2:15,3:15,4:12}[n]
    for i,s in enumerate(linhas): esc(t,s,120,36-(n-1)*p//2+i*p,204,'ms',11 if n<4 else 10)
CARTAO={7:['Não há Memory Card no','conector de Memory Card 1.','Insira um Memory Card.','O ou X para voltar'],8:['Não há blocos livres para salvar.','São necessários 2 blocos livres.','O ou X para voltar'],
 9:['Já existem dados salvos.','Gravar por cima?'],10:['Salvando os dados.','Não retire nem insira','o Memory Card.'],11:['Falha ao salvar.'],12:['O Memory Card não está formatado.','Formatar agora?'],
 13:['Erro ao verificar','o Memory Card.'],14:['Carregando os dados...','Não retire nem insira','o Memory Card.'],15:['Falha ao carregar.'],16:['Dados salvos!'],17:['Não há arquivo','do Medabot R...'],
 18:['Os dados estão danificados.'],19:['Gravação interrompida.'],20:['Dados carregados!'],21:['Leitura interrompida.'],22:['Verificando o Memory Card'],23:['Formatando o Memory Card'],
 24:['Não há arquivo do Medabot R.','Criar um arquivo?'],25:['Criando o arquivo','do Medabot R'],26:['O jogo atual será salvo no','conector de Memory Card 1.','Quando estiver pronto, aperte O.'],
 27:['O jogo será carregado do','conector de Memory Card 2.','Quando estiver pronto, aperte O.'],28:['Não há Memory Card no','conector de Memory Card 2.','Insira um Memory Card.','O ou X para voltar'],
 29:['O Memory Card não está formatado.','O ou X para voltar'],30:['Apagar o arquivo danificado','e criar um novo?']}
CIDADES=['Omikuji','Medarópolis','Daikichi','Kodawari','Shiranami','Bikkuri Site','Medal TV','Parque Andromedal','Ruínas da Medalha','Anki','Colina Hoshimiru','Fábrica de Doces','Nimousaku']
TROCA={14:['Trocando as peças.','Não retire o Memory Card.'],15:['Fazer a troca das peças?'],16:['Jogador 1, escolha','a peça para trocar.'],17:['Jogador 2, escolha','a peça para trocar.'],
 20:['Trocando as medalhas.','Não retire o Memory Card.'],21:['Fazer a troca das medalhas?'],22:['Jogador 1, escolha','a medalha para trocar.'],23:['Jogador 2, escolha','a medalha para trocar.'],
 25:['O arquivo não é válido.','Troca interrompida.'],26:['Falha na troca.','Troca interrompida.'],27:['Troca concluída!'],28:['Troca interrompida.'],
 29:['Jogador 1 já tem esta medalha.','A habilidade dela vai subir.'],30:['Jogador 2 já tem esta medalha.','A habilidade dela vai subir.'],31:['Os dois dados salvos são iguais.','Troca interrompida.']}
def botoes(t):
    """barra de ajuda: conserva os desenhos dos botões"""
    a=t.a.copy(); f=t.a[8,120]
    cz=a[8:24,19:35].copy(); ci=a[8:24,76:91].copy(); xi=a[8:24,133:148].copy(); ci[:,13:]=a[8,120]; xi[:,13:]=a[8,120]
    limpa(t,(18,8,222,24),(120,7)); t.a[8:24,16:32]=cz; t.a[8:24,82:97]=ci; t.a[8:24,150:165]=xi
    esc(t,'Escolher',33,20,48,tam=10); esc(t,'Confirmar',98,20,51,tam=10); esc(t,'Cancelar',166,20,50,tam=10)
AM,VM,LR=(255,230,0),(222,33,0),(255,173,0)
def mapa(t,dy):
    def p(I,z):
        d=ImageDraw.Draw(I); q=lambda *v:[(a*z,(b+dy)*z) for a,b in v]
        d.polygon(q((10,44),(31,40),(52,33),(60,38),(86,30),(92,34),(100,60),(76,68),(80,78),(50,88),(44,78),(8,70)),fill=(248,248,248,255))
        O=letreiro('MAPA','impact.ttf',120,84*z,27*z,[(0,AM),(1,AM)],VM,2*z,LR,(z,2*z)); cola(I,O,55*z,(47+dy)*z,12)
        O=letreiro('DA CIDADE','impact.ttf',90,64*z,12*z,[(0,AM),(1,AM)],VM,int(1.5*z),LR,(z//2,z)); cola(I,O,63*z,(73+dy)*z,12)
    a=t.a; C=t.cor(); c=C[a]; cor=(c[...,2]<120)&(c[...,0]>150)
    H=np.indices(a.shape); y,x=H; fora=cor&(x>84)&(y>20+dy)&(y<66+dy); a[fora]=0; a[cor&(x>56)&(x<98)&(y>19+dy)&(y<42+dy)]=0
    lj=(c[...,0]>200)&(c[...,1]>120)&(c[...,1]<205)&(c[...,2]<90)&(x>8)&(y>24+dy)&(y<92+dy); a[lj]=np.where(x<96,t.perto(np.array([[[248,248,248]]]))[0,0],0)[lj]
    camada(t,p)
def tempo(t):
    def p(I,z):
        q=lambda *v:[(a*z,b*z) for a,b in v]; d=ImageDraw.Draw(I)
        d.polygon(q((25,28),(78,8),(131,28),(131,84),(78,105),(25,84)),fill=(240,222,40,255)); d.polygon(q((25,28),(78,40),(78,105),(25,84)),fill=(247,239,140,255))
        VD=[(0,(0,160,90)),(.45,(0,160,90)),(1,(190,222,190))]
        cola(I,letreiro('PREVISÃO','impact.ttf',150,108*z,33*z,VD,(110,140,120),z),78*z,49*z); cola(I,letreiro('DO TEMPO','impact.ttf',150,100*z,24*z,VD,(110,140,120),z),78*z,82*z)
        cola(I,letreiro('META META!!','ariblk.ttf',90,92*z,16*z,[(0,(247,99,33)),(1,(247,99,33))],(198,16,24),z,(170,8,24),(z,z)),78*z,18*z)
    k=np.indices(t.a.shape); y,x=k; t.a[(y<29)&(x>27)&(x<128)]=0
    C=t.cor()[t.a]; verde=(C[...,1]>C[...,0]+12)&(C[...,1]>C[...,2]+4); t.a[verde&(x>22)]=0; t.a[(y>84)&(x>38)&(x<126)]=0
    camada(t,p)
def bilhete(t,n):
    c=t.cor()[t.a]; vm=(c[...,0]>150)&(c[...,1]<110); y,x=np.indices(t.a.shape); dentro=(x-34)**2+(y-22)**2<9.3**2
    t.a[dentro]=t.perto(np.array([[[222,222,222]]]))[0,0]
    camada(t,lambda I,z:cola(I,letreiro(n,'ariblk.ttf',90,int((6 if n=='1' else 8)*z),11*z,[(0,(231,0,16)),(1,(231,0,16))],(231,0,16),0),34*z,22*z,0))
def pontos(t,s,x,y,v,passo=4):
    """letra 3x5 direto nos índices da imagem"""
    from cenarios import P as L3
    for i,c in enumerate(s):
        for r,l in enumerate(L3[c]):
            for k in range(3):
                if int(l)>>(2-k)&1: t.a[y+r,x+passo*i+k]=v
def ingresso(t):
    """bilhete da Medabot EXPO"""
    a=t.a; a[16:24,24:55]=10; a[24:31,24:54]=14; a[24:31,54:59]=15; a[31:39,24:33]=11; a[31:39,33:54]=8; a[31:39,54:59]=11; a[18:36,7:15]=5; a[17:24,15:24]=10; a[24:31,15:24]=14; a[31:39,16:24]=11
    pontos(t,'MEDABOT',26,17,1); pontos(t,'EXPO',28,25,2,6); pontos(t,'INGRESSO',25,33,1)
def verso(t):
    a=t.a; a[14:30,6:45]=1; a[30:39,6:45]=2; a[16:38,45:59]=4
    pontos(t,'MEDABOT',14,19,5); pontos(t,'EXPO',16,33,3,6)
def cartaz(t,s,y=78):
    AZ=[(0,(90,165,222)),(.45,(247,247,247)),(.6,(247,247,247)),(.62,(214,165,33)),(1,(247,222,156))]
    def p(I,z):
        d=ImageDraw.Draw(I); d.rounded_rectangle((5*z,(y-15)*z,(t.w-6)*z,(y+20)*z),4*z,fill=(33,44,130,255),outline=(49,132,189,255),width=z)
        cola(I,letreiro(s,'ariblk.ttf',120,int(min(84,12.5*len(s))*z),21*z,AZ,(24,24,49),z,deita=.12),t.w/2*z,(y+2)*z)
    camada(t,p)
def placa(t,L):
    f=t.a[9,24]; t.a[9:23,8:40]=f
    for i,s in enumerate(L): esc(t,s,24,(20 if len(L)==1 else 15+8*i),33,'ms',10) if len(L)==1 else branco(t,s,24,15+8*i,'arialbd.ttf',8,None,0,'ms')
LET={'J':['..##','...#','...#','#..#','.##.'],'M':['#...#','##.##','#.#.#','#...#','#...#'],'R':['###.','#..#','###.','#.#.','#..#']}
def letra_medalha(t,c):
    C=t.cor()[t.a].sum(-1); cx=26; pr=t.perto(np.zeros((1,1,3),int))[0,0]
    cl=t.a[4,26]; m=np.zeros(t.a.shape,bool); m[5:12,23:31]=True; m&=C<150; t.a[m]=t.a[10,21]
    for i,l in enumerate(LET[c]):
        for k,p in enumerate(l):
            if p=='#': t.a[6+i,cx-len(l)//2+k+(len(l)%2==0)]=pr
def marca(t,P,cx,cy,w,h,z=4,fino=False):
    """logotipo: placa azul-escura com MEDABOT inclinado"""
    def p(I,z):
        d=ImageDraw.Draw(I); Q=[(a*z,b*z) for a,b in P]; AZE=(16,16,90) if not fino else (41,16,99)
        d.polygon(Q,fill=AZE+(255,)); d.line(Q+Q[:1],fill=(190,190,222,255),width=z if not fino else z//2)
        G=[(0,(231,16,33)),(.22,(247,115,33)),(.45,(255,214,74)),(.6,(255,206,66)),(.8,(247,115,33)),(1,(231,0,33))]
        cola(I,letreiro('MEDABOT','impact.ttf',160,w*z,h*z,G,(247,239,239),z if not fino else z*3//4,(8,8,49),(z,z),deita=.35,horizontal=True),cx*z,cy*z)
    camada(t,p,z=z)
class Tela8:
    """tela de 320x240 feita de blocos de 16x16 (abertura); usa a mesma interface do Tim"""
    def __init__(s,mapa,T):
        s.m=bytearray(mapa); s.T=T; s.pal=T[0].pal; s.igual=all(t.pal==s.pal for t in T); s.w,s.h=320,240; c=np.frombuffer(bytes(mapa[8224:8224+600]),'<u2')
        E=[struct.unpack_from('<BBHHH',mapa,24+8*k) for k in range(1024)]; s.vaga=[]; s.a=np.zeros((240,320),np.uint8)
        assert s.igual
        for k in range(300):
            u,v,_,_,p=E[c[k]]; y,x=k//20*16,k%20*16; s.a[y:y+16,x:x+16]=T[p&255!=138].a[v:v+16,u:u+16]
        n=c.max()+1; s.vaga=[E[k] for k in range(256*len(T))]
    cor=Tim.cor; perto=Tim.perto
    def fecha(s):
        U={}; 
        for t in s.T: t.a[:]=0
        for k in range(300):
            y,x=k//20*16,k%20*16; b=s.a[y:y+16,x:x+16]; h=b.tobytes()
            if h not in U:
                i=U[h]=len(U); t=s.T[i//256]; u,v=i%16*16,i%256//16*16; t.a[v:v+16,u:u+16]=b; struct.pack_into('<BBHHH',s.m,24+8*i,u,v,*((0x7a80,0,0x408c) if i>255 else (0x7a40,0,138)))
            struct.pack_into('<H',s.m,8224+2*k,U[h])
        print('  blocos',len(U)); assert len(U)<=256*len(s.T); return bytes(s.m),[t.bytes() for t in s.T]
def caixa(L):
    """monta um pacote de sub-itens"""
    of=[];o=b''
    for x in L: x+=bytes(-len(x)%4); of.append(len(o)); o+=x
    return struct.pack('>%dI'%(len(L)+2),len(L),*of,0)+o
def abre(b):
    c=struct.unpack_from('>I',b)[0]; of=[*struct.unpack_from('>%dI'%c,b,4),len(b)-8-4*c]; return [b[8+4*c+of[i]:8+4*c+of[i+1]] for i in range(c)]
def titulo(b):
    """TITLEBG.BIN: menu inicial, créditos e logotipo"""
    o,n=lz.tab(b)[0]; I=abre(b[o:o+n]); M=[Tim(lz.desc(x)[0]) for x in abre(I[0])]
    for k,s in((0,'Aperte o botão START'),(2,'Novo jogo'),(3,'Continuar')): M[k].a[:]=np.bincount(M[k].a.ravel()).argmax(); esc(M[k],s,M[k].w//2,12,M[k].w-2,'ms')
    letras_nome(M[4]); I[0]=caixa([lz.comp(x.bytes()) for x in M])
    for i in(4,5):
        m,T=abre(I[i]); T=[Tim(lz.desc(x)[0]) for x in abre(T)]; t=Tela8(lz.desc(m)[0],T)
        if i==4:
            f=t.a[4,4]; t.a[:]=f
            def p(I,z):
                d=ImageDraw.Draw(I)
                for s,y,c,h in(('Conceito dos personagens',62,(206,0,24),16),('Horumarin e Kenki Fujioka',92,(8,8,8),18),('Design dos personagens',156,(206,0,24),16),('Kenki Fujioka',186,(8,8,8),18)): d.text((160*z,y*z),s,c+(255,),font=fnt('ariblk.ttf',h*z),anchor='ms')
            camada(t,p)
        else: marca(t,[(61,108),(88,107),(110,97),(137,97),(141,102),(213,101),(203,133),(196,143),(44,143)],127,122,146,28)
        m,T=t.fecha(); I[i]=caixa([lz.comp(m),caixa([lz.comp(x) for x in T])])
    r=caixa(I); lim=(n+2047)//2048*2048; print('  título',len(r),'de',lim); assert len(r)<=lim
    b=bytearray(b); b[o:o+lim]=r.ljust(lim,b'\0'); tamanho(b,0,n,len(r)); return bytes(b)
def medalhas(b,ini):
    """medalhas do SYSTEM.TEX que trazem kana na ponta"""
    b=bytearray(b); T=lz.tab(b)
    for e,c in((137,'J'),(138,'J'),(139,'M'),(140,'M'),(141,'R')):
        o,n=T[e]; t=Tim(lz.desc(bytes(b[o:o+n+16]))[0]); letra_medalha(t,c); z=lz.comp(t.bytes()); lim=(n+2047)//2048*2048; assert len(z)<=lim; b[o:o+lim]=z.ljust(lim,b'\0'); tamanho(b,e,n,len(z))
    return bytes(b)
def album(b):
    """MEDAL.BIN: as mesmas medalhas, com as evoluções juntas"""
    b=bytearray(b); T=lz.tab(b)
    for e,c in((28,'J'),(29,'M'),(30,'R')):
        o,n=T[e]; L=[Tim(lz.desc(x+bytes(40))[0]) for x in abre(bytes(b[o:o+n]))]
        for t in L: letra_medalha(t,c)
        z=caixa([lz.comp(t.bytes()) for t in L]); lim=(n+2047)//2048*2048; assert len(z)<=lim; b[o:o+lim]=z.ljust(lim,b'\0'); tamanho(b,e,n,len(z))
    return bytes(b)
def sistema(S):
    for e in(0,2): miudo(S.tim(e,5),['Med.','Cab.','B.D.','B.E.','Per.'],9,24)
    for k,L in((7,['MUITA','SORTE']),(6,['SORTE']),(12,['POUCA','SORTE']),(11,['AZAR'])): placa(S.tim(1,k),L)
    for k,L,h,w in((6,['Exp. restante'],12,64),(7,['Habilid.'],12,44),(8,['Habilidade/Acerto'],12,96),(9,['NÍVEL'],12,36),(10,['Medalha'],11,36),(11,['Medaforça'],11,64),
        (18,['Blind.','Poder','Acerto','Usos','Atrib.','Ação','Carga','Calor','Propul','Mobil.','Golpe','Tiro','Rastr.','Camuf','Afin.','Traço','Gênio','Nome'],12,28),
        (20,['Bater','Fúria','Atirar','Mirar','Apoiar','Proteger','Curar','Outros'],11,52),(34,['Cabeça','Braço direito','Braço esq.','Pernas'],12,60),(35,['Gasto de Medaforça'],12,92),
        (39,['Voo','Flutua','Multi','Bíped.','Rodas','Tanq.','Sub'],12,28)): miudo(S.tim(2,k),L,h,w)
def tudo(P):
    D=P['/FDATA/DISP_TIM.BIN']; E=P['/EVENT/EVDAT.BIN']; sistema(P['/DATA/SYSTEM.TEX'])
    letras_nome(D.tim(0,31))
    for k in(2,3): branco(E.tim(2,k),'FIM',62,13,tam=11,caixa=(0,0,80,16),anchor='ms'); branco(E.tim(2,k),'espaço',21,12,tam=9,anchor='ms')
    t=D.tim(0,29); f=(100,12)
    limpa(t,(14,16,184,113),f); limpa(t,(14,113,113,145),f); limpa(t,(140,113,184,145),f); limpa(t,(14,145,184,164),f)
    for i,(a,b) in enumerate((('Medalutas',''),('Vitórias',''),('Aprov.',''),('Peças','tip.'),('','un.'),('Medalhas','tip.'),('Tinpet','un.'),('','un.'),('Dinheiro','¥'))):
        y=30+16*i; esc(t,a,17,y,90); esc(t,b,162,y,24)
    esc(t,'Derr.',98,46,34); esc(t,'%',98,62,20)
    for e in(2,5): botoes(D.tim(e,0))
    tempo(D.tim(4,0))
    ingresso(D.tim(0,8)); verso(D.tim(0,18))
    for k in range(4): bilhete(D.tim(0,21+k),str(k+1))
    for k,s in((4,'MEDALHA'),(5,'MEDABOT'),(6,'PEÇAS')): cartaz(D.tim(2,k),s)
    a,b=D.tim(5,3),D.tim(5,4); limpa(a,(24,14,158,50),(60,10)); limpa(b,(4,14,143,50),(60,10)); esc(a,'Medalutas',34,45,100); esc(b,'Tempo',18,30,46); esc(b,':',100,30,9); esc(b,'vit.',25,45,30); esc(b,'der.',98,45,30)
    a,b=D.tim(5,5),D.tim(5,6); limpa(a,(24,14,160,50),(60,10)); limpa(b,(0,14,143,50),(60,10)); esc(a,'Não há dados',164,38,120,'ms'); esc(b,'Não há dados',4,38,120,'ms')
    for k,L in CARTAO.items(): dialogo(D.tim(5,k),L,k in(9,12,24,30))
    for k,s in enumerate(CIDADES): t=D.tim(7,1+k); t.a[:]=np.bincount(t.a.ravel()).argmax(); esc(t,s,1,12,125,tam=12)
    mapa(D.tim(7,14),0); mapa(D.tim(7,15),5)
    # lojas, senha e trocas
    PC=['Cabeça','Braço direito','Braço esquerdo','Pernas']
    for k,L,x in((1,['Comprar','Vender','Sorriso','Sair'],21),(4,PC,14)):
        t=E.tim(1,k); t.a[:]=0
        for i,s in enumerate(L): esc(t,s,x,27+16*i,t.w-x-2)
    for k,s,x,y in((3,'¥',90,18),(6,'Comprar',2,18),(7,'Vender',4,18),(12,PC[0],17,18),(13,PC[1],17,18),(14,PC[2],12,18),(15,PC[3],17,18)): t=E.tim(1,k); t.a[:]=0; esc(t,s,x,y,t.w-x-1)
    t=E.tim(1,9); t.a[:]=0; esc(t,'¥  /',108,18,40); esc(t,'un.',168,18,24)
    t=E.tim(1,10); t.a[:]=0; esc(t,'Você tem  /',138,18,110,'rs'); esc(t,'un.',168,18,24)
    t=E.tim(3,18); t.a[:]=0; esc(t,'Nome /',2,13,60)
    t=E.tim(3,91); limpa(t,(20,22,200,42),(120,10)); esc(t,'Nenhum Medabot está montado',26,36,174)
    t=E.tim(5,0); limpa(t,(25,8,160,26),(100,7)); esc(t,'Senha',26,22,120,tam=13)
    t=E.tim(5,2); limpa(t,(30,8,160,26),(100,7)); esc(t,'Digite a senha',33,22,125,tam=13)
    for k,s in((6,'Peças J1'),(7,'Peças J2'),(8,'Medal. J1'),(9,'Medal. J2'),(10,'Cab.'),(11,'B.Dir'),(12,'B.Esq'),(13,'Per.'),(18,'Sim'),(19,'Não')): t=E.tim(6,k); t.a[:]=0; esc(t,s,8 if k==18 else 2,13,t.w-3)
    for k,L in TROCA.items():
        t=E.tim(6,k); t.a[:]=0
        for i,s in enumerate(L): esc(t,s,t.w//2,(20 if k in(27,28) else 12+17*i),t.w-4,'ms',12)
    marca(E.tim(8,0),[(21,13),(42,11),(53,5),(67,5),(70,10),(118,9),(113,28),(107,35),(13,35)],64,22,82,17,fino=True)
