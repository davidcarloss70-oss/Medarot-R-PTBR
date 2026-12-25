"""Grava os arquivos no disco e refaz EDC/ECC."""
import struct,os,shutil
_F, _B, _T = [0] * 256, [0] * 256, [0] * 256
for _i in range(256):
    _j = (_i << 1) ^ (0x11D if _i & 0x80 else 0)
    _F[_i] = _j & 255
    _B[_i ^ _F[_i]] = _i
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ (0xD8018001 if _c & 1 else 0)
    _T[_i] = _c


def _ecc(src, maj, mn, mult, inc):
    out = bytearray(maj * 2)
    size = maj * mn
    for m in range(maj):
        ix = (m >> 1) * mult + (m & 1)
        a = b = 0
        for _ in range(mn):
            t = src[ix]
            ix = (ix + inc) % size
            a ^= t
            b ^= t
            a = _F[a]
        a = _B[_F[a] ^ b]
        out[m] = a
        out[m + maj] = a ^ b
    return out


def corrigir(sec):
    c = 0
    for v in sec[16:2072]:
        c = (c >> 8) ^ _T[(c ^ v) & 255]
    sec[2072:2076] = struct.pack('<I', c)
    base = bytearray(sec[12:])
    base[0:4] = bytes(4)
    p = _ecc(base, 86, 24, 2, 86)
    sec[2076:2248] = p
    base[2076 - 12:2248 - 12] = p
    sec[2248:2352] = _ecc(base, 52, 43, 86, 88)
    return sec

RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def grava(j,F,ar,saida):
    raw=bytearray(j.raw); ini=sorted(l for l,t in F.values())
    def fix(s): raw[s:s+2352]=corrigir(bytearray(raw[s:s+2352]))
    for nome,b in ar.items():
        l,t=F[nome]; lim=min([x for x in ini if x>l],default=j.n)-l
        assert (len(b)+2047)//2048<=lim,(nome,len(b),lim*2048)
        for i in range(0,max(len(b),t),2048):
            s=(l+i//2048)*2352; c=b[i:i+2048].ljust(2048,b'\0')
            if raw[s+24:s+2072]!=c: raw[s+24:s+2072]=c; fix(s)
        if len(b)!=t:
            k=(nome.split('/')[-1]+';1').encode(); ach=0
            for s in range(18,24):
                q=raw.find(k,s*2352+24,s*2352+2072)
                if q>=0:
                    q-=33; assert struct.unpack_from('<I',raw,q+2)[0]==l
                    struct.pack_into('<I',raw,q+10,len(b));struct.pack_into('>I',raw,q+14,len(b)); fix(s*2352); ach=1
            assert ach,nome
        print(nome,len(b),'de',t)
    O=RAIZ+'/Edicoes/'+saida+'/'; os.makedirs(O,exist_ok=True); R=RAIZ+'/ROM/'
    open(O+'Medarot R (Japan) (Track 1).bin','wb').write(raw)
    for f in os.listdir(R):
        if 'Track 1' not in f and not os.path.exists(O+f): shutil.copy(R+f,O+f)
