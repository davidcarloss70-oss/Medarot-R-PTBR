import re,struct
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
I={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14}
M={'lb':32,'lh':33,'lw':35,'lbu':36,'lhu':37,'sb':40,'sh':41,'sw':43}
F={'addu':33,'subu':35,'and':36,'or':37,'xor':38,'slt':42,'sltu':43}
S={'sll':0,'srl':2,'sra':3}
def asm(txt,org,sim=None):
    """montador MIPS mínimo; devolve (bytes, rótulos). Os atrasos de desvio são escritos à mão."""
    L=dict(sim or {});P=[];pc=org
    for l in txt.splitlines():
        l=l.split(';')[0].strip()
        if not l: continue
        while ':' in l:
            a,l=l.split(':',1); L[a.strip()]=pc; l=l.strip()
        if not l: continue
        if l.startswith('.space'): n=int(l.split()[1],0); P.append((pc,l));pc+=n;continue
        op=l.split()[0]; P.append((pc,l)); pc+=8 if op in('la','li32') else 4
    out=bytearray()
    def v(x):
        x=x.strip()
        try: return int(x,0)
        except ValueError: pass
        m=re.match(r'(\w+)\s*([+-])\s*(\w+)$',x)
        if m: return v(m[1])+(v(m[3]) if m[2]=='+' else -v(m[3]))
        return L[x]
    for pc,l in P:
        if l.startswith('.space'): out+=bytes(int(l.split()[1],0));continue
        op,_,r=l.partition(' ');a=[x.strip() for x in r.split(',')] if r.strip() else []
        def br(t): 
            d=(v(t)-pc-4)>>2; assert -32768<=d<32768; return d&0xffff
        W=None
        if op=='nop': W=0
        elif op in I: 
            k=v(a[2]); assert -32768<=k<65536,l; W=I[op]<<26|R[a[1]]<<21|R[a[0]]<<16|k&0xffff
        elif op=='li': k=v(a[1]); assert -32768<=k<65536; W=((13 if k>32767 else 9)<<26)|R[a[0]]<<16|k&0xffff
        elif op=='lui': W=15<<26|R[a[0]]<<16|v(a[1])&0xffff
        elif op=='la':
            k=v(a[1])&0xffffffff; hi=(k+0x8000)>>16&0xffff
            out+=struct.pack('<I',15<<26|R[a[0]]<<16|hi); W=9<<26|R[a[0]]<<21|R[a[0]]<<16|k&0xffff
        elif op in F: W=R[a[1]]<<21|R[a[2]]<<16|R[a[0]]<<11|F[op]
        elif op=='move': W=R[a[1]]<<21|R[a[0]]<<11|33
        elif op in S: W=R[a[1]]<<16|R[a[0]]<<11|v(a[2])<<6|S[op]
        elif op in M:
            m=re.match(r'(.*)\((\w+)\)$',a[1]); k=v(m[1] or '0'); W=M[op]<<26|R[m[2]]<<21|R[a[0]]<<16|k&0xffff
        elif op in('beq','bne'): W=(4 if op=='beq' else 5)<<26|R[a[0]]<<21|R[a[1]]<<16|br(a[2])
        elif op in('beqz','bnez'): W=(4 if op=='beqz' else 5)<<26|R[a[0]]<<21|br(a[1])
        elif op in('j','jal'): W=(2 if op=='j' else 3)<<26|v(a[0])>>2&0x3ffffff
        elif op=='jr': W=R[a[0]]<<21|8
        else: raise ValueError(l)
        out+=struct.pack('<I',W)
    return bytes(out),L
