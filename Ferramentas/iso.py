import struct,os,hashlib
import os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP=os.path.join(RAIZ,'ROM','Medarot R (Japan) (Track 1).bin')
class Disco:
    def __init__(s,p):
        d=open(p,'rb').read(); s.raw=d; s.n=len(d)//2352
    def sec(s,l): return s.raw[l*2352+24:l*2352+24+2048]
    def ler(s,l,t): return b''.join(s.sec(l+i) for i in range((t+2047)//2048))[:t]
    def lista(s):
        p=s.sec(16); r=p[156:190]; out={}
        def an(l,t,pre):
            d=s.ler(l,t); i=0
            while i<len(d):
                n=d[i]
                if n==0: i=(i//2048+1)*2048; continue
                e=d[i:i+n]; i+=n
                el,et=struct.unpack_from('<I',e,2)[0],struct.unpack_from('<I',e,10)[0]
                nm=e[33:33+e[32]]
                if nm in(b'\0',b'\1'): continue
                nm=pre+'/'+nm.decode('ascii','replace').split(';')[0]
                if e[25]&2: an(el,et,nm)
                else: out[nm]=(el,et)
        an(struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0],''); return out
if __name__=='__main__':
    d=Disco(JP); print(d.n,hashlib.sha256(d.raw).hexdigest()); f=d.lista()
    os.makedirs('jp',exist_ok=True)
    for k,(l,t) in f.items():
        b=d.ler(l,t); print(k,l,t,b[:12].hex(),b[:12]); open('jp/'+k[1:].replace('/','_'),'wb').write(b)
