"""Gera Patches/MedabotR-PTBR.ppf (PPF 3.0) comparando a faixa 1 original com a traduzida.

Depois aplica o patch numa cópia em memória e confere que o resultado é idêntico.
"""
import hashlib,struct,sys
from pathlib import Path
import numpy as np
RAIZ=Path(__file__).resolve().parent.parent; N='Medarot R (Japan) (Track 1).bin'
orig=(RAIZ/'ROM'/N).read_bytes(); novo=(RAIZ/'Edicoes'/(sys.argv[1] if len(sys.argv)>1 else 'teste')/N).read_bytes()
assert len(orig)==len(novo)
p=bytearray(b'PPF30\x02'+'Medabot R PT-BR SLPS-02414'.encode().ljust(50)+bytes(4))
d=np.flatnonzero(np.frombuffer(orig,'u1')!=np.frombuffer(novo,'u1'))
# junta diferenças separadas por menos de 9 bytes: cada registro custa 9
c=np.flatnonzero(np.diff(d)>9); ini=d[np.r_[0,c+1]]; fim=d[np.r_[c,len(d)-1]]+1
for a,b in zip(ini.tolist(),fim.tolist()):
    for i in range(a,b,255):
        k=min(255,b-i); p+=struct.pack('<QB',i,k)+novo[i:i+k]
t=bytearray(orig); q=60
while q<len(p):
    i,k=struct.unpack_from('<QB',p,q); t[i:i+k]=p[q+9:q+9+k]; q+=9+k
assert bytes(t)==novo
o=RAIZ/'Patches'/'MedabotR-PTBR.ppf'; o.parent.mkdir(exist_ok=True); o.write_bytes(p)
print(f'patch {len(p):,} bytes'); print('original',len(orig),hashlib.sha256(orig).hexdigest()); print('traduzida',hashlib.sha256(novo).hexdigest())
