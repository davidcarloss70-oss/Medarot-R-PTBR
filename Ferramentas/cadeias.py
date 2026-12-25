"""Textos de menu, batalha e tabelas: grava as traduções e acerta os ponteiros."""
import struct,re,os,collections
from fonte import C
import motor
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def le(n): return [l.rstrip('\n') for l in open(f'{RAIZ}/Textos/{n}.txt',encoding='utf-8') if l.strip() and l[0]!='#']
def refs(x,ini=0):
    t=collections.defaultdict(list);hi={};d=x.b
    for p in range(ini,len(d)-3,4):
        w=struct.unpack_from('<I',d,p)[0]
        if 0x80010000<=w<0x80100000: t[w].append(('p',p+x.B,0))
        op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff
        if op==15: hi[rt]=(im,p)
        elif op==9 and rs in hi and p-hi[rs][1]<200: t[(hi[rs][0]<<16)+(im-65536 if im&0x8000 else im)].append(('c',p+x.B,hi[rs][0]))
    return t
# Acima de LIB ficam as bibliotecas da Sony: há rotinas copiadas para dentro do BIOS (controle,
# Memory Card) que ninguém "chama"; sobrescrevê-las trava no console e no DuckStation. Ali só vale
# função compilada inteira, que monta e desmonta a própria pilha.
LIB=0x80022000
def mortas(x,outras):
    """funções do programa principal que ninguém chama: viram espaço para texto"""
    alvo=set();js=[]
    for m in [x]+outras:
        hi={};e=m.b
        for p in range(0x800 if m is x else 0,len(e)-3,4):
            w=struct.unpack_from('<I',e,p)[0];op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff;s=im-65536 if im&0x8000 else im
            if op==3: alvo.add(0x80000000|(w&0x3ffffff)<<2)
            elif op==2: js.append((p+m.B,0x80000000|(w&0x3ffffff)<<2))
            elif op in(1,4,5,6,7): js.append((p+m.B,p+m.B+4+4*s))
            elif op==15: hi[rt]=(im<<16,p)
            elif rs in hi and op in(9,13,35): alvo.add(hi[rs][0]+(im if op==13 else s))
            if 0x80010000<=w<0x80100000: alvo.add(w)
    alvo=sorted(alvo);js.sort(key=lambda j:j[1]);import bisect
    kj=[j[1] for j in js];ant=None;r=[];W=lambda p:struct.unpack_from('<I',x.b,p)[0]
    for q in range(0x800,len(x.b)-3,4):
        if W(q)!=0x03e00008: continue
        if ant is not None:
            s=ant+8
            while s<q and W(s)==0: s+=4
            a,b=s+x.B,q+8+x.B
            i=bisect.bisect_left(alvo,a)
            pilha=any(W(p)>>16==0x27bd and W(p)&0x8000 and 0x27bd0000|(-W(p)&0xffff) in(W(q-8),W(q-4),W(q+4)) for p in range(s,s+24,4))
            if 60<=b-a<8000 and (b<=LIB or pilha) and not(i<len(alvo) and alvo[i]<b):
                k=js[bisect.bisect_left(kj,a):bisect.bisect_left(kj,b)]
                # só vale se parecer código mesmo (começa montando a pilha ou desvia para dentro de si) e ninguém de fora entra
                if all(a<=o<b for o,_ in k): r.append((a,b))
        ant=q
    return r
class Espaco:
    def __init__(s): s.l=[];s.feito={}
    def mais(s,a,b): s.l.append([a,b])
    def junta(s):
        s.l.sort();r=[]
        for a,b in s.l:
            if r and a<=r[-1][1]: r[-1][1]=max(b,r[-1][1])
            else: r.append([a,b])
        s.l=r
    def pega(s,x,b,hi=None):
        for a in s.feito.get(b,()):
            if hi is None or (a+0x8000)>>16==hi: return a
        ok=[v for v in s.l if v[1]-v[0]>=len(b) and (hi is None or (v[0]+0x8000)>>16==hi)]
        if not ok: return None
        v=min(ok,key=lambda v:v[1]-v[0]); a=v[0]; v[0]+=len(b); x.por(a,b); s.feito.setdefault(b,[]).append(a); return a
    def resta(s): return sum(b-a for a,b in s.l)
def nome(a):
    """nome de peça guardado fora da tabela: marca F0 + endereço em 3 pedaços de 6 bits"""
    d=a-0x80010000; return bytes([0xf0,0x80|d>>12,0x80|d>>6&63,0x80|d&63])+b'\xe0'*4
def simples(s):
    from compilar import cod,norma
    r=b''
    for i,p in enumerate(re.split(r'\{>(\d+)\}',norma(s))): r+=bytes([0x0c,int(p)]) if i%2 else cod_(p)
    return r
def cod_(s):
    from compilar import cod
    return b'\1'.join(cod(x) for x in s.split('/'))
def zona(x,L):
    """tamanho original (com o enchimento de zeros) de cada texto"""
    r={}
    for a in L:
        e=x.b.index(0,a-x.B); 
        while e+1<len(x.b) and x.b[e+1]==0 and (e+1)%4: e+=1
        r[a]=(a,e+1+x.B)
    return r
def troca(x,arq,E,geral,fala=None,ini=0):
    L=collections.OrderedDict((int(l[:8],16),l[9:]) for l in le(arq)); R=refs(x,ini)
    if 0x800dffa8 in R: R[0x800dffa8]=[r for r in R[0x800dffa8] if r[0]=='p']  # o addiu em 800b554c é só uma conta
    Z=zona(x,L); orig={a:bytes(x.b[a-x.B:Z[a][1]-x.B]).rstrip(b'\0') for a in L}
    for a in L: E.mais(*Z[a])
    for a in L: x.b[a-x.B:Z[a][1]-x.B]=bytes(Z[a][1]-a)
    E.junta()
    ordem=sorted(L,key=lambda a:(not any(k=='c' for k,_,_ in R[a]),-len(L[a])))
    for a in ordem:
        assert R[a],hex(a)
        t=L[a]; o=orig[a]
        if fala and o[-2:] in(b'\x81\x94',b'\x81\x96'):
            b=(fala(t,a) if '/ ' not in t else cod_(t)+b'\4')+b'\0'
        else: b=simples(t)+b'\0'
        his={h for k,_,h in R[a] if k=='c'}; assert len(his)<2
        n=E.pega(x,b,his.pop() if his else None) if his or not geral else E.pega(x,b)
        if n is None:
            assert not any(k=='c' for k,_,_ in R[a]),hex(a); n=geral[1].pega(geral[0],b)
        assert n,('sem espaço',hex(a))
        for k,p,h in R[a]:
            if k=='p': x.w(p,n)
            else: x.w(p,x.r(p)&0xffff0000|n&0xffff)
    print(arq,len(L),'textos; sobra',E.resta())
def numeros_fixos(x,L):
    """campos que o jogo preenche com algarismos: 1 byte por letra, no mesmo lugar"""
    import unicodedata
    for a,t in L:
        e=x.b.index(0,a-x.B); s=bytes(x.b[a-x.B:e]).decode('cp932')
        v=t if t is not None else unicodedata.normalize('NFKC',s.replace('　','\xff'))
        b=bytes(0xe0 if c in'\xff_' else C[c] for c in v); assert len(b)<=e-(a-x.B)
        x.b[a-x.B:e]=b.ljust(e-(a-x.B),b'\0')
def tabelas(x,E):
    def poe(a,t):
        b=bytes(C[c] for c in t)
        x.por(a,b.ljust(8,b'\xe0') if len(b)<=8 else nome(E.pega(x,b+b'\0')))
    P=[l[3:].split('|') for l in le('pecas')]; assert len(P)==256
    n=0
    for i,l in enumerate(P):
        for g,t in zip((1,3,2,0),l):
            a=0x8004c09c+(g*256+i)*26+2
            if t!='-': poe(a,t)
            else: x.por(a,bytes([C['-']])*8)
    for i,t in enumerate(le('medalhas')): poe(0x8005289c+40*i,t)
    for i,t in enumerate(le('medaforcas')): poe(0x800531fc+14*i,t)
    print('nomes de peças, medalhas e golpes; sobra',E.resta())

def lista(o,a,passo,n,L,x,E):
    """lista de nomes de tamanho fixo; o que não cabe vai para fora, com a marca F0"""
    for i,t in enumerate(L):
        b=bytes(C[c] for c in t)
        if len(b)>n:
            e=E.pega(x,b+b'\0'); assert e and 0x80010000<=e<0x80050000,(t,e); b=nome(e)[:4]
        o.por(a+passo*i,b.ljust(n,b'\xe0'))
def listas(O,x,E):
    for l in le('tabelas'):
        n,a,p,k,t=l.split(' ',4); lista(O[n],int(a,16),int(p),int(k),t.split('|'),x,E)
    q=[l[3:] for l in le('medabots')]; assert len(q)==256; lista(O['FMAP'],0x800e1b8c,9,8,q,x,E)
    q=[l[3:] for l in le('adversarios')]; assert len(q)==66; lista(O['FMAP'],0x800e4738,10,9,q,x,E)
    O['MAKE'].por(0x8008c67c,bytes(C[c] for c in 'Medalhas')+b'\0')
    print('listas de nomes; sobra',E.resta())
def medaforca(o,x,E):
    """títulos "Medaforça 1 a 3": o jogo corta em 7 letras, então vão com a marca de nome longo"""
    for i in range(3):
        p=0x800976dc+4*i; a=o.r(p); q=o if a>=o.B else x; e=q.b.index(0,a-q.B)
        k=E.pega(x,bytes(q.b[a-q.B:e])+b'\0'); o.w(p,E.pega(x,nome(k)[:4]+b'\0'))
