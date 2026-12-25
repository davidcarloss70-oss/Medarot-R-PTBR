import collections
import struct
def desc(b,p=0):
    t=b[p]; n=struct.unpack_from('<I',b,p+1)[0]; p+=5; o=bytearray()
    if t==0: return b[p:p+n],p+n
    if t!=1: raise ValueError(t)
    while len(o)<n:
        f=b[p]|b[p+1]<<8;p+=2
        for k in range(16):
            if f>>k&1:
                a,c=b[p],b[p+1];p+=2; d=(a|(c&7)<<8)+1
                for _ in range((c>>3)+3): o.append(o[-d])
            else: o.append(b[p] if p<len(b) else 0);p+=1
            if len(o)>=n: break
    return bytes(o),p
def tab(b):
    r=[];o=8192
    for i in range(512):
        n=struct.unpack_from('<I',b,i*4)[0]
        if n==0: break
        r.append((o,n)); o+=(n+2047)//2048*2048
    return r
def comp(b):
    n=len(b);o=bytearray(b'\1'+struct.pack('<I',n));H=collections.defaultdict(list);p=0
    def melhor(p):
        if p+3>n: return 0,0
        L=H.get(b[p:p+3]); bl=bd=0
        if L:
            m=min(34,n-p)
            for q in reversed(L[-48:]):
                if p-q>2048: break
                if bl and b[q:q+bl+1]!=b[p:p+bl+1]: continue
                k=3
                while k<m and b[q+k]==b[p+k]: k+=1
                if k>bl: bl,bd=k,p-q
                if bl==m: break
        return bl,bd
    while p<n:
        fl=0;it=bytearray()
        for k in range(16):
            if p>=n: break
            l,d=melhor(p)
            if l>=3:
                H[b[p:p+3]].append(p)
                if l<34 and melhor(p+1)[0]>l: it.append(b[p]);p+=1;continue
                fl|=1<<k; it+=bytes([(d-1)&255,(d-1)>>8|(l-3)<<3])
                for q in range(p+1,p+l): H[b[q:q+3]].append(q)
                p+=l
            else: H[b[p:p+3]].append(p); it.append(b[p]);p+=1
        o+=struct.pack('<H',fl)+it
    return bytes(o)
