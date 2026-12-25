"""Monta o disco em português do Medarot R a partir do disco japonês do usuário."""
import struct,sys,os,shutil,collections,json
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A); RAIZ=os.path.dirname(A)
import iso,lz,ev,motor,imagens,fonte,fonte_menu,setor,cadeias,cenarios
from fonte import C
comp=lz.comp
LARG={c:g[1] for c,g in fonte.gera().items()}; LARG[' ']=4
CTRL={'%':b'\6','$':b'\7','{A}':b'\x08','{B}':b'\x09','{C}':b'\x0a'}
def cod(s):
    o=bytearray()
    i=0
    while i<len(s):
        if s[i]=='{': o+=CTRL[s[i:i+3]]; i+=3; continue
        if s[i]=='\\': o.append(C[s[i+1]]); i+=2; continue
        o+=CTRL[s[i]] if s[i] in CTRL else bytes([C[s[i]]]); i+=1
    return bytes(o)
def larg(s):
    n=0;i=0
    while i<len(s):
        if s[i]=='{': n+=56;i+=3;continue
        if s[i]=='\\': n+=LARG[s[i+1]];i+=2;continue
        n+=52 if s[i] in '%$' else LARG[s[i]]; i+=1
    return n
MAX=280
def quebra(t):
    r=[];l=''
    for p in t.split(' '):
        q=l+' '+p if l else p
        if l and larg(q)>MAX: r.append(l); l=p
        else: l=q
    r.append(l)
    for x in r: assert larg(x)<=MAX,x
    return r
def norma(t):
    for a,b in(('“','"'),('”','"'),('’',"'"),('...','…')): t=t.replace(a,b)
    return t
def fala(t,uid=0):
    """texto -> códigos. / linha, | página, * escolha, = escolha tripla"""
    t=norma(t); fim=b'\4'
    if t.endswith('*'): fim=b'\3';t=t[:-1]
    elif t.endswith('='): fim=b'\5';t=t[:-1]
    pag=t.split('|'); o=b''; blocos=[]
    for n,p in enumerate(pag):
        ult=n==len(pag)-1
        if ult and fim!=b'\4':
            L=p.split('/'); assert len(L)==(3),(uid,L); assert all(larg(x)<=MAX for x in L),(uid,L); blocos.append(L)
        else:
            L=[y for x in p.split('/') for y in quebra(x)]
            for i in range(0,len(L),3): blocos.append(L[i:i+3])
    # nas escolhas o cursor ocupa 16 pontos no começo da linha
    li=lambda x: b'\xe0\xe0'+cod(x[1:]) if fim!=b'\4' and x[:1]==' ' else cod(x)
    return b'\2'.join(b'\1'.join(li(x) for x in b) for b in blocos)+fim
def textos():
    T={}
    for f in sorted(os.listdir(RAIZ+'/Textos')):
        if f.startswith('cap'):
            for l in open(RAIZ+'/Textos/'+f,encoding='utf-8'):
                l=l.rstrip('\n')
                if l: i,t=l.split(' ',1); T[int(i)]=t
    return T
def dialogos(b,T):
    b=bytearray(b); U={}; falta=0
    for k,(o,n) in enumerate(lz.tab(b)[:10]):
        d=bytearray(b[o:o+n]); r,ini=ev.ler(d,k); ids=[]
        for _,_,s in r:
            i=s.find('BANK00')
            if i>=0: s=s[:i].split('\x14')[0]
            ids.append(U.setdefault(s,len(U)))
        tx=bytearray(); on={}
        for u in ids:
            if u in on: continue
            on[u]=ini+len(tx)
            if u in T: tx+=fala(T[u],u)
            else: falta+=1; tx+=fala('[%d]'%u if 0 else 'Fala %d'%u)
        assert ini+len(tx)<=n,(k,ini+len(tx),n)
        d[ini:]=tx+bytes(n-ini-len(tx))
        for i,u in enumerate(ids): struct.pack_into('<H',d,ev.PT[k]+2*i,on[u])
        print('capítulo',k,'usa',ini+len(tx),'de',n); b[o:o+n]=d
    print('falas sem tradução:',falta); return bytes(b)
def fonte_sistema(b):
    b=bytearray(b); T=lz.tab(b)
    for e,k in((0,7),(2,12)):
        o,n=T[e]; c=struct.unpack_from('>I',b,o)[0]; base=o+8+4*c
        of=[struct.unpack_from('>I',b,o+4+4*i)[0] for i in range(c)]+[n-8-4*c]
        t,_=lz.desc(b[base+of[k]:]); t=bytearray(t); p=8+struct.unpack_from('<I',t,8)[0]+12
        px=t[p:]; L=fonte_menu.textura(px,32); t[p:]=px
        z=comp(bytes(t)); assert len(z)<=of[k+1]-of[k],(e,len(z),of[k+1]-of[k]); b[base+of[k]:base+of[k]+len(z)]=z
    return bytes(b),L
FIXOS={'FMAP':[(a,None) for a in(0x8008c6ec,0x8008c6f4,0x8008c6fc,0x8008c704,0x8008c70c,0x8008c714,0x8008c71c,0x8008c724,0x8008c72c,0x8008c734,0x8008c73c,0x8008c744,0x8008c74c,0x8008c754,0x8008c75c,0x8008c764,0x8008c76c,0x8008c774,0x8008c77c,0x8008c784,0x8008c78c,0x8008c794,0x8008c79c,0x8008c858,0x8008d220,0x8008d22c,0x8008d230,0x8008d234,0x8008d23c,0x8008d24c,0x8008d258,0x8008d260,0x8008d268,0x8008d608,0x8008d610,0x8008d618,0x8008d620,0x8008d634,0x8008d63c,0x8008d644,0x8008d64c,0x8008d654,0x8008d668,0x8008d670,0x8008d678,0x8008d680,0x8008d688)]+[(0x8008c870,'AGUARDE___'),(0x800d2074,'00 un'),(0x800d2080,'N. 00')],
 'TITLE':[(a,None) for a in(0x8008b810,0x8008b818,0x8008b820,0x8008b828,0x8008b830,0x8008b844,0x8008b84c,0x8008b854,0x8008b85c,0x8008b864,0x8008b878,0x8008b880,0x8008b888,0x8008b890,0x8008b898)]}
def textos_menu(O,x,E):
    for n,a in(('FMAP','mapa'),('TEST','batalha'),('MAKE','oficina')): cadeias.troca(O[n],a,cadeias.Espaco(),(x,E),fala)
    for n in FIXOS: cadeias.numeros_fixos(O[n],FIXOS[n])
def main(saida):
    j=iso.Disco(iso.JP);F=j.lista(); ar={}
    g=lambda n:j.ler(*F[n])
    sysb,ML=fonte_sistema(g('/DATA/SYSTEM.TEX')); sysb=imagens.medalhas(sysb,0)
    ar['/EVENT/EV.BIN']=dialogos(g('/EVENT/EV.BIN'),textos())
    P={n:imagens.Pacote(g(n)) for n in('/FDATA/DISP_TIM.BIN','/EVENT/EVDAT.BIN')}; P['/DATA/SYSTEM.TEX']=imagens.Pacote(sysb)
    imagens.tudo(P)
    for n in P: print(n); ar[n]=P[n].fecha()
    ar['/EVENT/MEDAL.BIN']=imagens.album(g('/EVENT/MEDAL.BIN'))
    ar['/TITLE/TITLEBG.BIN']=imagens.titulo(g('/TITLE/TITLEBG.BIN'))
    ar['/FDATA/BG.BIN']=cenarios.tudo(g('/FDATA/BG.BIN'))
    x=motor.Img(g('/MAIN.EXE'),motor.BX)
    O={n:motor.Img(lz.desc(g('/%s.BBB'%n))[0],motor.BO) for n in('FMAP','TEST','MAKE','TITLE')}
    mortas=cadeias.mortas(x,list(O.values())); S=motor.exe(x,ML,imagens.larg16())
    E=cadeias.Espaco()
    for a,b in mortas+x.livres:
        if a!=motor.NOVO: E.mais(a,b)
    E.junta(); print('espaço livre no programa:',E.resta())
    cadeias.tabelas(x,E); cadeias.troca(x,'sistema',E,None,ini=0x800)
    cadeias.listas(O,x,E); motor.fmap(O['FMAP'],S); textos_menu(O,x,E); cadeias.medaforca(O['MAKE'],x,E); motor.numeros(O['FMAP'],0); motor.numeros(O['TITLE'],0x8009479c-0x80097320)
    # linha de 18 espaços japoneses usada para limpar a caixa: no motor novo o byte 0x40 é um "h"
    q=0x8008c8d4-motor.BO; assert O['TEST'].b[q:q+36]==b'\x81\x40'*18; O['TEST'].b[q:q+36]=b'\x0c\x12'+bytes(34)
    O['TEST'].troca(0x800a02e4,'li v0,0x47','li v0,0x42')  # nome do braço esquerdo começa 5 pontos antes
    # nome do arquivo no Memory Card: Shift-JIS de largura dupla, 32 letras
    ct='ＭＥＤＡＢＯＴ　Ｒ　－　ＤＡＤＯＳ　ＳＡＬＶＯＳ'.ljust(32,'　').encode('cp932'); assert len(ct)==64
    for n,p in(('FMAP',0x800dbccc),('TITLE',0x80094b98)):
        q=p-motor.BO; assert O[n].b[q-4:q-2]==b'SC' and O[n].b[q:q+10]=='メダロット'.encode('cp932'); O[n].b[q:q+64]=ct
    print('chamadas na batalha:',O['TEST'].chamadas(0x80016cb4,S['batalha']))
    ar['/MAIN.EXE']=bytes(x.b)
    for n in O: ar['/%s.BBB'%n]=comp(bytes(O[n].b))
    setor.grava(j,F,ar,saida)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'teste')
