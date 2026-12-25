"""Motor de texto novo do Medarot R: letras de largura variável, 1 byte por letra, pares comprimidos."""
import struct
from mips import asm
from fonte import gera,CH,C
BX=0x8000f800; BO=0x8008b810
FONTE=0x8002c758; LARG=0x800106bc; BUF=0x80010728; NOMES=0x80010828; COD=0x80016b78; NOVO=0x800228b4
def larg_menu(c): return 8 if c.isdigit() else MENU[c]
MENU={}
CORE=f'''
; a0=texto a1=x a2=y (VRAM) a3=1: na quebra de linha pula para o bloco 18 (batalha)
; volta v0=blocos de 16 pontos usados, v1=endereço do código que terminou a linha
batalha: j linha
 li a3,1
linha: addiu sp,sp,-0x48
 sw ra,0x44(sp)
 sw s0,0x20(sp)
 sw s1,0x24(sp)
 sw s2,0x28(sp)
 sw s3,0x2c(sp)
 sw s4,0x30(sp)
 sw s5,0x34(sp)
 sw s6,0x38(sp)
 sw s7,0x3c(sp)
 move s0,a0
 move s1,a1
 move s2,a2
 move s3,zero
 move s4,zero
 move s5,zero
 sw a3,0x18(sp)
 sw zero,0x1c(sp)
 la s7,{BUF}
 addiu t1,s7,0x100
 move t2,s7
limpa: sw zero,0(t2)
 addiu t2,t2,4
 bne t2,t1,limpa
 nop
prox: lbu t0,0(s0)
 beqz s5,normal
 li t1,0xe0
 beqz s6,fimnome
 addiu s6,s6,-1
 beq t0,t1,fimnome
 nop
 bnez t0,letra
 addiu s0,s0,1
fimnome: move s0,s5
 j prox
 move s5,zero
normal: li t1,1
 lw t2,0x18(sp)
 bne t0,t1,nl
 sltiu t1,t0,6
 beqz t2,fim
 nop
 addiu s0,s0,1
 j tab
 li t9,18
nl: bnez t1,fim
 addiu t2,t0,-6
 sltiu t1,t2,5
 beqz t1,nn
 sll t2,t2,2
 la t3,{NOMES}
 addu t3,t3,t2
 addiu s5,s0,1
 lw s0,0(t3)
 li s6,8
; números vêm alinhados à direita: pula os espaços do começo
pula: lbu t1,0(s0)
 li t0,0xe0
 bne t1,t0,pul2
 li t0,0xf0
 addiu s6,s6,-1
 bnez s6,pula
 addiu s0,s0,1
pul2: bne t1,t0,prox
 nop
 jal decifra
 move a0,s0
 move s0,v0
 j prox
 li s6,40
nn: li t1,0xc
 bne t0,t1,letra
 addiu s0,s0,1
 lbu t9,0(s0)
 addiu s0,s0,1
tab: sw t9,0x14(sp)
tab2: slt t1,s4,t9
 beqz t1,prox
 move s3,zero
 jal bloco
 nop
 lw t9,0x14(sp)
 j tab2
 nop
letra:
simples: addiu t0,t0,-0x10
 sltiu t1,t0,0x6b
 bnez t1,desenha
 li t1,0x6b
 beq t0,t1,avanca
 li t8,4
 j avanca
 li t8,7
desenha: la t2,{LARG}
 addu t2,t2,t0
 lbu t8,0(t2)
 sll t1,t0,4
 andi t8,t8,15
 sll t2,t0,1
 subu t1,t1,t2
 la t2,{FONTE}
 addu t2,t2,t1
 move t3,s7
 li t4,14
lin: lbu t5,0(t2)
 move t6,s3
pt: beqz t5,flin
 andi t7,t5,0x80
 beqz t7,pn
 andi t7,t6,16
 sll t7,t7,3
 addu t7,t7,t3
 andi a0,t6,15
 srl a0,a0,1
 addu t7,t7,a0
 andi a1,t6,1
 bnez a1,impar
 li a2,0x70
 li a2,0x07
impar: lbu a0,0(t7)
 nop
 or a0,a0,a2
 sb a0,0(t7)
pn: sll t5,t5,1
 andi t5,t5,0xff
 j pt
 addiu t6,t6,1
flin: addiu t4,t4,-1
 addiu t2,t2,1
 bnez t4,lin
 addiu t3,t3,8
avanca: addu s3,s3,t8
 slti t1,s3,16
 bnez t1,prox
 nop
 jal bloco
 addiu s3,s3,-16
 j prox
 nop
fim: beqz s3,f2
 nop
 jal bloco
 nop
f2: move v0,s4
 move v1,s0
 lw ra,0x44(sp)
 lw s0,0x20(sp)
 lw s1,0x24(sp)
 lw s2,0x28(sp)
 lw s3,0x2c(sp)
 lw s4,0x30(sp)
 lw s5,0x34(sp)
 lw s6,0x38(sp)
 lw s7,0x3c(sp)
 jr ra
 addiu sp,sp,0x48
'''
# manda um bloco para a VRAM e passa o seguinte para a frente
BLOCO=f'''
bloco: addiu sp,sp,-0x20
 sw ra,0x18(sp)
 sh s1,0x10(sp)
 sh s2,0x12(sp)
 li t0,4
 sh t0,0x14(sp)
 li t0,15
 sh t0,0x16(sp)
 move a1,s7
 jal 0x8002bcc0
 addiu a0,sp,0x10
 move t2,s7
 addiu t1,s7,0x80
bl: lw t0,0x80(t2)
 sw zero,0x80(t2)
 sw t0,0(t2)
 addiu t2,t2,4
 bne t2,t1,bl
 nop
 addiu s1,s1,4
 lw ra,0x18(sp)
 addiu s4,s4,1
 jr ra
 addiu sp,sp,0x20
'''
# a0=nome guardado como F0+endereço; volta v0=endereço do texto
DECIFRA='''
decifra: lbu v0,1(a0)
 lbu v1,2(a0)
 andi v0,v0,0x3f
 sll v0,v0,12
 andi v1,v1,0x3f
 sll v1,v1,6
 or v0,v0,v1
 lbu v1,3(a0)
 lui t0,0x8001
 andi v1,v1,0x3f
 or v0,v0,v1
 jr ra
 addu v0,v0,t0
; letra seguinte da rotina de menu com contagem: s0=letra, s6=texto, s3=contagem
gancho: li v0,0xf0
 bne s0,v0,g1
 nop
 jal decifra
 move a0,s6
 move s6,v0
 lbu s0,0(s6)
 li v0,0x7f
 sw v0,0xe0(sp)
g1: li v0,2
 bne s0,v0,g2
 addiu s6,s6,1
 j 0x80017774
 nop
g2: j 0x80017890
 nop
'''
# nome com 1 byte por letra: a0=nome a1=tamanho a2: 1 entre aspas, 2 com espaço no fim
NOME=f'''
 la v0,0x80071368
 move t0,v0
 andi t1,a2,1
 beqz t1,n1
 li t2,{C['"']}
 sb t2,0(t0)
 addiu t0,t0,1
n1: li t3,0xf0
 beqz a1,n0
 lbu t1,0(a0)
; no R3000 o byte lido só está disponível uma instrução depois
 nop
 bne t1,t3,n0
 nop
 lbu v1,1(a0)
 lbu t4,2(a0)
 lbu t5,3(a0)
 andi v1,v1,0x3f
 sll v1,v1,12
 andi t4,t4,0x3f
 sll t4,t4,6
 andi t5,t5,0x3f
 or v1,v1,t4
 or v1,v1,t5
 lui a0,0x8001
 addu a0,a0,v1
 li a1,40
n0: li t3,0xe0
; números vêm alinhados à direita: pula os espaços do começo
n6: beqz a1,n3
 lbu t1,0(a0)
 nop
 bne t1,t3,n2
 nop
 addiu a0,a0,1
 j n6
 addiu a1,a1,-1
n2: beqz a1,n3
 lbu t1,0(a0)
 addiu a0,a0,1
 beqz t1,n3
 nop
 beq t1,t3,n3
 addiu a1,a1,-1
 sb t1,0(t0)
 j n2
 addiu t0,t0,1
n3: andi t1,a2,2
 beqz t1,n4
 li t2,{C[' ']}
 sb t2,0(t0)
 addiu t0,t0,1
n4: andi t1,a2,1
 beqz t1,n5
 li t2,{C['"']}
 sb t2,0(t0)
 addiu t0,t0,1
n5: jr ra
 sb zero,0(t0)
'''
def menu1(L16): return f'''
; letra de menu: v0=código. A fonte de 16 pontos tem a letra centrada, então recua antes de desenhar
 jal meio
 move a0,v0
 subu s1,s1,v0
 addiu a1,a0,-0x10
 sltiu t0,a1,0x6b
 beqz t0,av
 nop
 j 0x80017554
 nop
av: addiu a0,s0,-1
 jal meio
 lbu a0,0(a0)
 addu s1,s1,v0
 j 0x8001761c
 addu s1,s1,v1
av2: lhu a1,0xb0(sp)
 addiu a0,s0,0x10
 li t0,0xe0
 bne a0,t0,av3
 lw t2,0xe4(sp)
 nop
 beqz t2,av3
 nop
 srl a1,a1,1
 j 0x80017b0c
 addu s1,s1,a1
av3: li t0,8
 bne a1,t0,av4
 move v1,a1
 jal larg8
 nop
av4: li t0,16
 bne a1,t0,av5
 sltiu t0,s0,0x6c
 beqz t0,av5
 lui t1,0x8001
 addu t1,t1,s0
 lbu v1,TB(t1)
av5: j 0x80017b0c
 addu s1,s1,v1
; posição da letra na rotina com contagem: na fonte de 16 pontos recua a folga da esquerda
av0: lhu t2,0xb0(sp)
 li t0,16
 bne t2,t0,av1
 addiu v0,s1,-0xa0
 lui t1,0x8001
 addu t1,t1,s0
 lbu t1,TB(t1)
 nop
 subu t0,t0,t1
 srl t0,t0,1
 subu v0,v0,t0
av1: j 0x80017abc
 sh v0,0x3c(sp)
; volta v1=avanço, v0=recuo
meio: lhu a1,0x68(sp)
 li t0,8
 beq a1,t0,larg8
 li t0,16
 bne a1,t0,fixa
 move v1,a1
 addiu t0,a0,-0x10
 sltiu t1,t0,0x6c
 beqz t1,fixa
 la t1,tab16
 addu t1,t1,t0
 lbu v1,0(t1)
 li v0,16
 subu v0,v0,v1
 jr ra
 srl v0,v0,1
fixa: jr ra
 move v0,zero
larg8: addiu t0,a0,-0x10
 sltiu t0,t0,0x6c
 beqz t0,l8
 li v1,8
 la t0,{LARG}-0x10
 addu t0,t0,a0
 lbu v1,0(t0)
 nop
 srl v1,v1,4
l8: jr ra
 move v0,zero
'''
CAIXA='''
 lui s2,0x8010
 lw s0,-0x7718(s2)
 lw t0,-0x78f4(s2)
 li s3,3
 addu s0,s0,t0
 move s4,s0
 move s1,zero
 lui s5,0x8010
 addiu s5,s5,-0x7dd8
c1: move a0,s0
 li a1,0x300
 sll a2,s1,4
 addiu a2,a2,0x100
 jal linha
 move a3,zero
 sw v0,0(s5)
 addiu s5,s5,4
 lbu t0,0(v1)
 li t1,1
 bne t0,t1,c2
 addiu s0,v1,1
 addiu s1,s1,1
 bne s1,s3,c1
 nop
 j c4
 nop
c2: bnez t0,c3
 nop
 li t0,4
c3: addiu t0,t0,-1
 sw t0,-0x78f8(s2)
 li t1,2
 bne t0,t1,c4
 lui at,0x800e
 li t1,1
 sw t1,-0x3120(at)
c4: subu t0,s0,s4
 sw t0,-0x78f0(s2)
 j 0x800abda8
 nop
'''
class Img:
    def __init__(s,b,B): s.b=bytearray(b);s.B=B
    def w(s,a,*v):
        for i,x in enumerate(v): struct.pack_into('<I',s.b,a-s.B+4*i,x)
    def r(s,a): return struct.unpack_from('<I',s.b,a-s.B)[0]
    def por(s,a,b,lim=None):
        assert lim is None or a+len(b)<=lim,(hex(a),len(b),lim-a); s.b[a-s.B:a-s.B+len(b)]=b
    def troca(s,a,ant,nov,sim=None):
        assert s.r(a)==struct.unpack('<I',asm(ant,a)[0])[0],(hex(a),ant,hex(s.r(a)))
        s.por(a,asm(nov,a,sim)[0])
    def chamadas(s,alvo,novo):
        n=0
        for p in range(0,len(s.b)-3,4):
            if struct.unpack_from('<I',s.b,p)[0]==(3<<26|alvo>>2&0x3ffffff): struct.pack_into('<I',s.b,p,3<<26|novo>>2&0x3ffffff);n+=1
        return n
def exe(x,menu,L16):
    """menu: {letra: largura nos menus}"""
    G=gera()
    x.por(FONTE,b''.join(bytes(G[c][0]) for c in CH),0x8002cd40)
    x.por(LARG,bytes(G[c][1]|menu[c]<<4 for c in CH)+bytes([4|4<<4]),BUF)
    x.por(BUF,bytes(256)); x.por(NOMES,struct.pack('<5I',0x80076710,0x80076944,0x800f8728,0x800f8730,0x800f8738),0x80010860)
    b,L=asm(NOME,0x800198bc); x.por(0x800198bc,b,0x80019b1c)
    c,S=asm(CORE+BLOCO+DECIFRA,NOVO); x.por(NOVO,c,NOVO+1496)
    x.livres=[(0x800198bc+len(b),0x80019b1c),(COD,0x80016e64),(NOVO+len(c),NOVO+1496)]
    x.troca(0x80017768,'li v0,2','j gancho',S); x.w(0x8001776c,0)
    T=0x80017554-108; m,M=asm(menu1(L16).replace('tab16',hex(T)).replace('TB(',hex(T&0x7fff)+'('),0x80017398,S); x.por(0x80017398,m,T)
    x.por(T,bytes(L16[c] for c in CH+[' ']),0x80017554)
    x.troca(0x80017610,'lhu v0,0x68(sp)','j av',M); x.w(0x80017614,0); x.w(0x80017618,0)
    x.troca(0x80017a10,'slti v0,s0,0xd0','slti v0,s0,0x6b')
    x.troca(0x80017ab4,'addiu v0,s1,-0xa0','j av0',M); x.w(0x80017ab8,0)
    x.troca(0x80017ad8,'li v0,0xd0','j av2',M); x.w(0x80017adc,0)
    # na batalha a quebra de linha já vem pronta em blocos
    x.troca(0x8001727c,'bne v1,v0,0x80017294','beq zero,zero,0x80017294')
    return S
def numeros(o,d):
    """número -> texto: agora 1 byte por algarismo (d = distância até a cópia da rotina no FMAP)"""
    T=[(0x800972fc,'sll v0,a2,1','sll v0,a2,0'),(0x80097308,'li v1,0x81','li v1,0x35'),(0x80097314,'sb v1,1(v0)','nop'),
       (0x80097320,'li t5,0x81','li t5,0xe0'),(0x8009735c,'sll v1,a2,1','sll v1,a2,0'),(0x80097364,'addiu v0,t0,0x4f','addiu v0,t0,0x2a'),
       (0x80097368,'sb t6,0(v1)','sb v0,0(v1)'),(0x80097370,'sb v0,1(v1)','nop'),(0x80097374,'sll v0,a2,1','sll v0,a2,0'),(0x80097380,'sb t4,1(v0)','nop')]
    for a,x,y in T: o.troca(a+d,x,y)
def fmap(o,S):
    c,_=asm(CAIXA,0x800ab77c,S); o.por(0x800ab77c,c,0x800abda8); o.por(0x800abddc,bytes(0x800ac800-0x800abddc))
    # mensagens: endereço pode ser ímpar
    for a in(0x800a9c74,0x800a9ce4): o.troca(a,'andi v0,v0,0xfffe','andi v0,v0,0xffff')
    # teclado de escrever o nome: 6 linhas de 15 letras
    T=['ABCDEabcdeáàâãé','FGHIJfghijêíóôõ','KLMNOklmnoúüç  ','PQRSTpqrstÁÀÂÃÉ','UVWXYuvwxyÊÍÓÔÕ',"Z.,&'z·-!?ÚÇ~+♥"]
    k=''.join(T)+'0123456789'; assert len(k)==100
    for i,ch in enumerate(k): o.b[0x800df2dc-o.B+12*i:0x800df2de-o.B+12*i]=bytes([0xe0 if ch==' ' else C[ch]]*2)
    # o botão que trocava hiragana/katakana agora escreve um espaço
    o.troca(0x800b5720,'bne v1,v0,0x800b5774','beq zero,zero,0x800b5774')
    for i in(0,1): o.b[0x800df2dc-o.B+1200+i]=C[' ']
    # nomes sugeridos: Ikki, Metabee e (campo vazio) Ninja
    def nome(a,fim,t):
        q=struct.unpack('<%dI'%((len(t)+3)//4),bytes(C[c] for c in t).ljust((len(t)+3)//4*4,b'\xe0')); s=' lui at,0x8010\n'
        for i,v in enumerate(q): s+=f' lui v0,{v>>16}\n ori v0,v0,{v&0xffff}\n sw v0,{-0x3180+4*i}(at)\n'
        s+=f' li v0,{len(t)}\n lui at,0x800e\n sw v0,-0x85c(at)\n'
        c=asm(s,a)[0]; assert len(c)<=fim-a,(t,len(c),fim-a); o.por(a,c.ljust(fim-a,b'\0'))
    nome(0x800b5124,0x800b5150,'Ikki'); nome(0x800b517c,0x800b51b8,'Metabee'); nome(0x800b56ac,0x800b56f4,'Ninja')
    # texto que rola
    o.troca(0x800ae894,'sll v1,s0,1','sll v1,s0,0'); o.troca(0x800ae8a0,'sll v0,v0,1','sll v0,v0,0')
    o.troca(0x800ae8ac,'lhu v0,0(v1)','lbu v0,0(v1)'); o.troca(0x800ae8b8,'sh v0,0(s1)','sb v0,0(s1)')
    o.troca(0x800ae8bc,'ori v0,zero,0x9781','ori v0,zero,1'); o.troca(0x800ae8c4,'ori v0,zero,0x9481','ori v0,zero,4')
    o.troca(0x800ae8d0,'li v0,0x4081','li v0,0'); o.troca(0x800ae8f0,'li v0,0x4081','li v0,0')
    o.troca(0x800ae910,'slti v0,s0,0x12','slti v0,s0,0x40'); o.troca(0x800ae918,'addiu s1,s1,2','addiu s1,s1,1')
