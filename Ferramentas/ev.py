"""Lê os diálogos originais (EVENT/EV.BIN)."""
import struct
PT=[0xDB4,0xCFC,0xCA0,0x158A,0x1556,0x1700,0x1190,0x127C,0x1640,0xA98]
FIM='＃＊＝'
def ler(d,k):
    p=PT[k]; assert struct.unpack_from('<H',d,2)[0]==p
    r=[];n=0;ini=0xffff
    while p+2*n<ini:
        o=struct.unpack_from('<H',d,p+2*n)[0]&0xfffe; ini=min(ini,o)
        q=o; s=''
        while q<len(d)-1:
            c=d[q:q+2].decode('cp932','replace'); q+=2; s+=c
            if c in FIM: break
        r.append((o,q,s)); n+=1
    return r,ini
