#!/usr/bin/env python3
"""One image: grandpa napping through his own birthday surprise.
Pure-stdlib deterministic renderer. 2x supersample -> 1024x1024 PNG
at /output/entry.png (./output/entry.png fallback). No text in picture."""
import math, os, struct, zlib
S=2; W=H=1024*S; buf=bytearray(W*H*3)
def C(h): return bytes.fromhex(h)
INK=C("33241a")
def span(y,x0,x1,c):
    if y<0 or y>=H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1<x0: return
    i=(y*W+x0)*3; buf[i:i+(x1-x0+1)*3]=c*(x1-x0+1)
def poly(pts,c):
    p=[(x*S,y*S) for x,y in pts]; ys=[q[1] for q in p]
    y0,y1=max(0,int(min(ys))),min(H-1,int(max(ys))+1); n=len(p)
    for y in range(y0,y1+1):
        yc=y+.5; xs=[]
        for i in range(n):
            x1,yy1=p[i]; x2,yy2=p[(i+1)%n]
            if (yy1<=yc<yy2) or (yy2<=yc<yy1): xs.append(x1+(yc-yy1)*(x2-x1)/(yy2-yy1))
        xs.sort()
        for i in range(0,len(xs)-1,2): span(y,int(math.ceil(xs[i])),int(math.floor(xs[i+1])),c)
def ell(cx,cy,rx,ry,c,rot=0):
    if rot:
        a=math.radians(rot); ca,sa=math.cos(a),math.sin(a)
        poly([(cx+rx*math.cos(t)*ca-ry*math.sin(t)*sa,
               cy+rx*math.cos(t)*sa+ry*math.sin(t)*ca) for t in
              [i*math.pi/24 for i in range(48)]],c); return
    for yy in range(int(cy-ry),int(cy+ry)+1):
        d=(yy+.5-cy)/ry
        if abs(d)>=1: continue
        dx=rx*math.sqrt(1-d*d)
        span(yy*S,int((cx-dx)*S),int((cx+dx)*S),c)
        span(yy*S+1,int((cx-dx)*S),int((cx+dx)*S),c)
def circ(cx,cy,r,c): ell(cx,cy,r,r,c)
def rect(x0,y0,x1,y1,c): poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
def rrect(x0,y0,x1,y1,r,c):
    rect(x0+r,y0,x1-r,y1,c); rect(x0,y0+r,x1,y1-r,c)
    for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]: circ(cx,cy,r,c)
def line(p,q,w,c):
    d=max(1,int(math.hypot(q[0]-p[0],q[1]-p[1])/3))
    for i in range(d+1):
        t=i/d; circ(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,w/2,c)
def lines(pts,w,c):
    for a,b in zip(pts,pts[1:]): line(a,b,w,c)
def arc(cx,cy,r,a0,a1,w,c,ry=None):
    ry=r if ry is None else ry; n=max(8,int(abs(a1-a0)/4))
    pts=[(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),
          cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    lines(pts,w,c)
def fluff(cx,cy,r,c=C("fff6e8")):
    for dx,dy,rr in [(0,0,1),(-.7,.25,.65),(.7,.25,.65),(-.35,-.45,.6),(.4,-.4,.62),(0,.45,.7)]:
        circ(cx+dx*r,cy+dy*r,rr*r,c)
def save():
    out=bytearray(1024*1024*3); k=0
    for y in range(1024):
        r0=(2*y)*W*3; r1=r0+W*3
        for x in range(1024):
            i=r0+x*6; j=r1+x*6
            out[k]=(buf[i]+buf[i+3]+buf[j]+buf[j+3])//4
            out[k+1]=(buf[i+1]+buf[i+4]+buf[j+1]+buf[j+4])//4
            out[k+2]=(buf[i+2]+buf[i+5]+buf[j+2]+buf[j+5])//4; k+=3
    raw=b"".join(b"\x00"+bytes(out[y*3072:(y+1)*3072]) for y in range(1024))
    def chunk(t,d):
        return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    png=(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1024,1024,8,2,0,0,0))
         +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
    for d in ("/output","output"):
        try:
            os.makedirs(d,exist_ok=True)
            with open(os.path.join(d,"entry.png"),"wb") as f: f.write(png)
            print(os.path.join(d,"entry.png"),len(png)); return
        except OSError: pass
    raise SystemExit("no writable output directory")


# ---- scene: grandpa napping through his surprise party ----
rect(0,0,1024,800,C("f9e2b8")); rect(0,800,1024,1024,C("b5763f"))
ell(512,905,480,110,C("c94f4f")); ell(512,905,405,82,C("d96a5a"))
# bunting swags
cols=["e74c3c","f4c542","2e9e8b","5b8def","e87fb1"]
for swag,(x0,x1) in enumerate([(0,512),(512,1024)]):
    pts=[(x0+(x1-x0)*i/20, 30+95*math.sin(math.pi*i/20)) for i in range(21)]
    lines(pts,5,INK)
    for i in range(10):
        t=(i+.5)/10; cx=x0+(x1-x0)*t; cy=30+95*math.sin(math.pi*t)
        poly([(cx-34,cy),(cx+34,cy),(cx,cy+72)],C(cols[(i+swag*2)%5]))
# balloons
def balloon(cx,cy,c):
    ell(cx,cy,58,72,C(c)); poly([(cx-10,cy+70),(cx+10,cy+70),(cx,cy+88)],C(c))
    lines([(cx,cy+88),(cx-18,cy+150),(cx+14,cy+215)],4,INK)
    ell(cx-20,cy-28,16,26,C("ffffff"))
balloon(92,235,"e74c3c"); balloon(185,180,"5b8def"); balloon(935,220,"2e9e8b"); balloon(845,165,"e87fb1")
# confetti frozen mid-air
import random
random.seed(7)
for _ in range(90):
    cx,cy=random.randint(30,994),random.randint(150,760)
    if 330<cx<700 and 300<cy<760: continue
    a=random.uniform(0,3.14); dx,dy=13*math.cos(a),13*math.sin(a)
    line((cx-dx,cy-dy),(cx+dx,cy+dy),7,C(random.choice(cols)))
# family, frozen between shouting and whispering
def person(cx,skin,hair,cloth,scale=1.0,hat="f4c542",hy=430):
    # body
    poly([(cx-78*scale,880),(cx-52*scale,hy+65*scale),(cx+52*scale,hy+65*scale),(cx+78*scale,880)],C(cloth))
    circ(cx,hy,72*scale,C(skin))
    arc(cx,hy-8*scale,72*scale,180,360,34*scale,C(hair),ry=62*scale)
    # party hat
    poly([(cx-34*scale,hy-58*scale),(cx+34*scale,hy-58*scale),(cx+8*scale,hy-150*scale)],C(hat))
    circ(cx+8*scale,hy-152*scale,15*scale,C("e74c3c"))
    # wide eyes glancing at grandpa, finger to lips
    look=14*scale if cx<512 else -14*scale
    for dx in (-27,27):
        ell(cx+dx*scale,hy+2*scale,17*scale,21*scale,C("ffffff"))
        circ(cx+dx*scale+look,hy+4*scale,8*scale,INK)
    ell(cx,hy+38*scale,13*scale,16*scale,C("8c4a3a"))
    line((cx+look*2.2,hy+62*scale),(cx+look*1.4,hy+30*scale),15*scale,C(skin))
    ell(cx-48*scale,hy+30*scale,16*scale,10*scale,C("f2a0a5"))
    ell(cx+48*scale,hy+30*scale,16*scale,10*scale,C("f2a0a5"))
person(165,"f2c49b","5a3a22","2e9e8b",1.0,"e87fb1")
circ(165,338,30,C("5a3a22"))  # bun
person(862,"c98a5e","2b2b2b","5b8def",1.0,"f4c542")
person(748,"f2c49b","33241a","e74c3c",0.62,"2e9e8b",hy=545)
# cake held out toward grandpa (left), candles lit
line((215,665),(300,640),30,C("f2c49b"))
ell(315,642,110,20,C("e8e8e8"))
rrect(228,562,402,642,14,C("fff3dd")); rrect(228,562,402,596,14,C("e87fb1"))
for cx in (268,315,362):
    rect(cx-6,512,cx+6,564,C("5b8def")); ell(cx,494,13,22,C("f4c542")); ell(cx,499,6,11,C("e67e22"))
for cx in (252,300,348,388): circ(cx,588,10,C("e74c3c"))
# gift + party blower on the right
line((815,680),(745,720),28,C("c98a5e"))
rrect(668,712,762,806,10,C("f4c542")); rect(707,712,723,806,C("e74c3c")); rect(668,751,762,767,C("e74c3c"))
# grandpa's favourite armchair, centre stage
rrect(320,330,704,830,80,C("8c4a3a")); rrect(352,362,672,720,60,C("a85a44"))
for cx in (345,679): ell(cx,665,62,150,C("7a3e30"))
# grandpa: belly, sweater, arms on rests, slippers up
ell(512,665,150,165,C("3f7d5c")); ell(512,700,105,120,C("4c9169"))
for sx,ex in [(400,352),(624,672)]:
    line((sx,600),(ex,665),52,C("3f7d5c")); circ(ex,672,30,C("f2c49b"))
for cx in (445,579):
    line((cx,790),(cx,875),56,C("5a4a7a")); ell(cx,892,58,30,C("c94f4f"))
# head tipped back, fast asleep
circ(512,415,118,C("f2c49b"))
ell(405,430,34,62,C("f5f5f5")); ell(619,430,34,62,C("f5f5f5"))  # side hair
arc(512,345,95,195,345,16,C("f5f5f5"),ry=55)                  # wispy top
# crooked party hat sliding off
poly([(455,330),(545,300),(565,185)],C("e74c3c")); circ(567,182,20,C("f4c542"))
for cx,cy in [(500,285),(525,245)]: circ(cx,cy,9,C("ffffff"))
# closed happy eyes, glasses askew, big moustache, open snore mouth
arc(462,425,30,15,165,8,INK,ry=18); arc(562,415,30,15,165,8,INK,ry=18)
arc(462,422,44,0,360,6,C("555555"),ry=40); arc(562,412,44,0,360,6,C("555555"),ry=40)
line((506,415),(518,412),6,C("555555"))
ell(512,470,30,24,C("e8a37c"))
ell(472,505,52,26,C("f5f5f5"),rot=14); ell(552,505,52,26,C("f5f5f5"),rot=-14)
ell(512,540,24,30,C("8c4a3a")); ell(512,552,14,13,C("e87f8f"))
ell(420,480,26,15,C("f2a0a5")); ell(604,475,26,15,C("f2a0a5"))
# Zzz drifting up, bigger and bigger
def zee(cx,cy,s,w):
    lines([(cx-s,cy-s),(cx+s,cy-s),(cx-s,cy+s),(cx+s,cy+s)],w,C("5b8def"))
zee(640,320,20,11); zee(700,255,30,14); zee(775,175,42,18)
# cake and gift redrawn in the foreground so both read at a glance
ell(255,700,105,18,C("e8e8e8"))
rrect(172,622,338,700,14,C("fff3dd")); rrect(172,622,338,654,14,C("e87fb1"))
for cx in (212,255,298):
    rect(cx-6,572,cx+6,624,C("5b8def")); ell(cx,554,13,22,C("f4c542")); ell(cx,559,6,11,C("e67e22"))
for cx in (195,240,285,322): circ(cx,646,10,C("e74c3c"))
rrect(712,828,806,922,10,C("f4c542")); rect(751,828,767,922,C("e74c3c")); rect(712,867,806,883,C("e74c3c"))
arc(742,828,17,180,360,9,C("e74c3c"),ry=22); arc(776,828,17,180,360,9,C("e74c3c"),ry=22)
save()
