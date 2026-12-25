from PIL import Image,ImageDraw,ImageFont
CH=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')+['·','-','!','?','♥']+list('abcdefghijklmnopqrstuvwxyzáàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÇ.,\'":;/()%&+…~*')
assert len(CH)==107
C={c:0x10+i for i,c in enumerate(CH)}; C[' ']=0x7B
OV={ # desenhos à mão (linha de base na linha 10)
'M':(1,"""#.....#
##...##
#.#.#.#
#..#..#
#.....#
#.....#
#.....#
#.....#
#.....#"""),
'W':(1,"""#.....#
#.....#
#.....#
#..#..#
#..#..#
#..#..#
#..#..#
#.#.#.#
.#...#."""),
'm':(4,"""####.#.
#..#..#
#..#..#
#..#..#
#..#..#
#..#..#"""),
'w':(4,"""#.....#
#..#..#
#..#..#
#..#..#
#.#.#.#
.#...#."""),
'%':(1,"""##....#
##...#.
....#..
...#...
...#...
..#....
.#.....
#....##
#....##"""),
'…':(8,"""#..#..#
#..#..#"""),
'♥':(3,""".##.##.
#######
#######
.#####.
..###..
...#..."""),
'~':(5,""".##...#
#..#..#
#...##."""),
'*':(2,"""#.#
.#.
#.#"""),
}
def gera():
    ft=ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf',12)
    G={}
    for c in CH:
        if c in OV:
            y,t=OV[c]; t=t.split('\n'); y+=2; rows=[0]*14
            for i,l in enumerate(t):
                rows[y+i]=sum(128>>k for k,x in enumerate(l) if x=='#')
            G[c]=(rows,len(t[0])+1);continue
        I=Image.new('L',(24,24),0);d=ImageDraw.Draw(I);d.fontmode='1';d.text((6,3),c,255,font=ft)
        bb=I.getbbox(); 
        w=bb[2]-bb[0]
        G[c]=(I,bb,w)
    # linha de base: base do 'A'
    base=G['A'][1][3]
    out={}
    for c,g in G.items():
        if len(g)==2: out[c]=g;continue
        I,bb,w=g; rows=[0]*14; top=base-12  # base do A na linha 11 (última linha)
        if w>8: print('largo',c,w)
        for y in range(bb[1],bb[3]):
            r=sum(128>>(x-bb[0]) for x in range(bb[0],min(bb[2],bb[0]+8)) if I.getpixel((x,y)))
            if 0<=y-top<14: rows[y-top]|=r
            elif r: print('fora',c,y-top)
        out[c]=(rows,w+1)
    return out
if __name__=='__main__':
    G=gera()
    def draw(s):
        I=Image.new('L',(300,15),0);x=0
        for ch in s:
            if ch==' ': x+=4;continue
            r,w=G[ch]
            for y in range(14):
                for k in range(8):
                    if r[y]>>(7-k)&1 and x+k<300: I.putpixel((x+k,y),255)
            x+=w
        return I
    T=['Salty, não faça isso! É a última peça do Medabot…','Você quer lutar comigo? "Sim" ou "Não", (100%)','WMwm ÁÀÂÃÉÊÍÓÔÕÚÇ áàâãéêíóôõúüç gjpqy','0123456789 ♥ ~ * + & / : ; \' - · Robô JQK','Mãe! Medalha Kabuto, homem, web, WOW, Missão']
    W=Image.new('L',(300,len(T)*18),40)
    for i,t in enumerate(T): W.paste(draw(t),(0,i*18))
    W.resize((1200,W.height*4),0).save('f2.png')
