import os, struct, zlib, math

W = H = 1024
px = bytearray(W * H * 3)

def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1-a) + c[k] * a)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0,y0), min(H,y1)):
        base = (y*W + max(0,x0)) * 3
        row = bytes(c) * (min(W,x1)-max(0,x0))
        px[base:base+len(row)] = row

def ellipse(cx, cy, rx, ry, c, outline=None, ow=7):
    if outline:
        ellipse(cx, cy, rx, ry, outline)
        ellipse(cx, cy, rx-ow, ry-ow, c)
        return
    for y in range(int(cy-ry), int(cy+ry+1)):
        t = 1 - ((y-cy)/ry)**2
        if t < 0: continue
        dx = rx * math.sqrt(t)
        rect(int(cx-dx), y, int(cx+dx)+1, y+1, c)

def circle(cx, cy, r, c, outline=None, ow=6):
    ellipse(cx, cy, r, r, c, outline, ow)

def poly(pts, c, outline=None, ow=6):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                setp(x, y, c)
    if outline:
        for i in range(len(pts)):
            line(pts[i][0], pts[i][1], pts[(i+1)%len(pts)][0], pts[(i+1)%len(pts)][1], ow, outline)

def line(x1, y1, x2, y2, w, c):
    steps = int(max(abs(x2-x1), abs(y2-y1))) + 1
    for s_ in range(steps+1):
        t = s_/steps
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, c)

def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 220
    prev = None
    for s in range(steps+1):
        a = math.radians(a0 + (a1-a0)*s/steps)
        p = (cx+rx*math.cos(a), cy+ry*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

FONT = {
 'I':["111","010","010","010","111"], 'S':["011","100","010","001","110"],
 'A':["010","101","111","101","101"], 'W':["101","101","101","111","101"],
 'N':["101","111","111","101","101"], 'O':["010","101","101","101","010"],
 'T':["111","010","010","010","010"], 'H':["101","101","111","101","101"],
 'G':["011","100","101","101","011"], '.':["0","0","0","0","1"],
 'M':["101","111","111","101","101"], 'E':["111","100","110","100","111"],
 ' ':["000","000","000","000","000"], '!':["1","1","1","0","1"],
}
def text(s, cx, cy, scale, c):
    widths = [len(FONT[ch][0]) for ch in s]
    total = (sum(widths) + len(s)-1) * scale
    x = cx - total//2
    for ch in s:
        g = FONT[ch]
        for r in range(5):
            for col in range(len(g[r])):
                if g[r][col] == '1':
                    rect(x+col*scale, cy+r*scale, x+(col+1)*scale-2, cy+(r+1)*scale-2, c)
        x += (len(g[0])+1)*scale

INK = (43,26,18); ORANGE = (244,144,52); ORANGE_D = (214,104,30)
CREAM = (255,238,205); PINK = (244,130,150); RED = (198,40,44)
COFFEE = (74,38,18); COFFEE_L = (122,72,34)

# wall + floor
for y in range(H):
    t = y/H
    c = (int(252-30*t), int(226-44*t), int(190-52*t)) if y < 700 else (int(176-40*t), int(112-26*t), int(66-16*t))
    rect(0, y, W, y+1, c)
rect(0, 692, W, 706, (120,72,40))
for i in range(6):
    line(0, 742+i*48, W, 742+i*48, 4, (140,86,48))
for x in (140, 420, 700, 940):
    line(x, 706, x-70, H, 4, (140,86,48))
# window with moon (night, caught at 3am)
rect(742, 56, 978, 292, (38,52,92))
rect(742, 56, 978, 292, (38,52,92))
for (x,y) in [(780,100),(830,150),(920,90),(790,220),(950,210),(880,250)]:
    circle(x,y,5,(255,240,180))
circle(905, 120, 34, (255,232,150))
circle(888, 108, 30, (38,52,92))
for x in (742, 854, 966): rect(x, 50, x+12, 298, INK)
rect(736, 50, 984, 62, INK); rect(736, 286, 984, 298, INK); rect(736, 166, 984, 178, INK)
# small rug under the cat
ellipse(352, 930, 330, 62, (150,60,70))
ellipse(352, 930, 290, 48, (176,82,88))

# coffee puddle (foreground right) + splash
ellipse(742, 884, 300, 104, COFFEE)
ellipse(660, 856, 170, 52, COFFEE_L)
ellipse(842, 916, 150, 40, COFFEE_L)
for (x,y,r) in [(452,908,16),(500,952,11),(964,800,13),(986,856,9),(430,852,9)]:
    ellipse(x,y,r,r*0.55,COFFEE)
# pawprint trail from puddle to cat
def paw(cx, cy, s, c, rot=0):
    ellipse(cx, cy, 20*s, 15*s, c)
    for dx,dy in [(-24,-16),(-8,-24),(9,-24),(24,-15)]:
        ellipse(cx+dx*s, cy+dy*s, 8*s, 10*s, c)
paw(560, 928, 0.9, CREAM); paw(640, 884, 0.8, CREAM); paw(716, 930, 0.7, CREAM)

# tail curling into the spill
arc(300, 830, 230, 96, 150, 392, 54, ORANGE)
arc(300, 830, 230, 96, 150, 392, 54, ORANGE)
for a in (200, 245, 290, 335):
    x = 300+230*math.cos(math.radians(a)); y = 830+96*math.sin(math.radians(a))
    line(x-14, y-20, x+14, y+20, 13, ORANGE_D)
ellipse(528, 884, 34, 24, ORANGE, INK, 6)
ellipse(528, 884, 34, 14, COFFEE)

# sitting body
ellipse(352, 690, 216, 238, ORANGE, INK, 9)
ellipse(352, 742, 128, 168, CREAM)
# haunches + feet
ellipse(196, 852, 104, 72, ORANGE, INK, 8)
ellipse(512, 852, 104, 72, ORANGE, INK, 8)
ellipse(222, 908, 84, 34, ORANGE, INK, 7)
ellipse(492, 908, 84, 34, ORANGE, INK, 7)
for x in (192,222,252,462,492,522):
    line(x, 890, x, 916, 6, INK)
# body stripes
for (x,y) in [(196,600),(182,664),(508,600),(522,664)]:
    line(x-26, y, x+26, y+16, 15, ORANGE_D)

# raised surrender paw (left)
line(238, 660, 104, 566, 70, ORANGE)
ellipse(96, 536, 62, 74, ORANGE, INK, 8)
ellipse(96, 562, 32, 38, PINK)
for dx in (-42,-15,14,42):
    ellipse(96+dx, 488+abs(dx)//4, 14, 18, PINK, INK, 4)

# head, ears flattened sideways
poly([(196,318),(84,262),(150,428)], ORANGE, INK, 9)
poly([(508,318),(620,262),(554,428)], ORANGE, INK, 9)
poly([(188,330),(124,292),(158,398)], PINK)
poly([(516,330),(580,292),(546,398)], PINK)
ellipse(352, 402, 232, 204, ORANGE, INK, 10)
# forehead stripes + coffee pawprint evidence
for dx in (-88,-44,0,44,88):
    line(352+dx, 214, 352+dx+dx//6, 282, 17, ORANGE_D)
paw(492, 300, 0.75, COFFEE)
# muzzle
ellipse(352, 492, 132, 84, CREAM)
# huge side-eye eyes, pupils slid toward mug (right-down)
for cx in (262, 442):
    ellipse(cx, 402, 74, 88, (255,255,255), INK, 9)
    circle(cx+34, 436, 36, (46,140,74))
    circle(cx+38, 440, 21, (20,16,14))
    circle(cx+28, 424, 9, (255,255,255))
    circle(cx+48, 452, 5, (255,255,255))
# guilty brows raised in middle
line(196, 300, 300, 262, 16, INK)
line(508, 300, 404, 262, 16, INK)
# nose + wobbly mouth + fang + coffee drip on chin
poly([(326,472),(378,472),(352,502)], PINK, INK, 5)
line(352, 502, 352, 520, 6, INK)
pts = [(292+12*i, 532 + (10 if i%2 else -4)) for i in range(11)]
for i in range(len(pts)-1):
    line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 8, INK)
poly([(388,534),(406,534),(397,568)], (255,255,255), INK, 4)
ellipse(352, 584, 9, 16, COFFEE)
# whiskers, one bent/broken
for (x1,y1,x2,y2) in [(226,486,96,462),(226,512,100,516),(478,486,606,458),(478,512,600,522)]:
    line(x1,y1,x2,y2,6,(255,255,255))
line(478, 538, 560, 560, 6, (255,255,255)); line(560, 560, 592, 534, 6, (255,255,255))
# sweat drops flying
for (x,y) in [(128,330),(586,322),(640,400),(84,420)]:
    poly([(x,y-30),(x-17,y+14),(x+17,y+14)], (110,190,235), INK, 4)
    circle(x, y+12, 16, (110,190,235), INK, 4)
# collar + NOT ME tag
arc(352, 540, 168, 96, 18, 162, 30, RED)
ellipse(352, 640, 88, 36, (250,196,64), INK, 6)
text("NOT ME", 352, 625, 6, INK)

# extended arm, paw STILL on the mug (smoking gun)
line(500, 668, 692, 586, 70, ORANGE)
# huge tipped mug, foreground right: opening facing viewer-left
poly([(700,548),(948,600),(912,852),(664,800)], RED, INK, 10)
poly([(700,548),(948,600),(940,668),(692,616)], (226,74,70))
arc(938, 726, 58, 104, -78, 78, 36, RED)
arc(938, 726, 58, 104, -78, 78, 9, INK)
ellipse(682, 674, 58, 132, (255,246,230), INK, 9)
ellipse(682, 674, 42, 110, COFFEE)
ellipse(672, 626, 22, 46, COFFEE_L)
paw(822, 716, 1.25, (255,246,230))
poly([(656,772),(692,782),(680,884),(640,884)], COFFEE)
ellipse(654, 888, 46, 16, COFFEE)
for (x,y) in [(610,824),(706,840)]:
    ellipse(x,y,8,14,COFFEE)
# paw gripping mug rim, coffee dripping off it
ellipse(730, 578, 60, 50, ORANGE, INK, 8)
for dx in (-38,-13,13,38):
    ellipse(730+dx, 536, 14, 17, PINK, INK, 4)
ellipse(730, 594, 29, 24, PINK)
for x in (696, 730, 764):
    line(x, 620, x, 656, 9, COFFEE)
    ellipse(x, 720, 8, 12, COFFEE)
# spoon + beans in spill
line(520, 972, 640, 946, 13, (190,198,208))
ellipse(664, 942, 34, 17, (205,214,224), INK, 5)
for (x,y) in [(880,852),(928,884),(856,928)]:
    ellipse(x,y,17,12,COFFEE,INK,4)
    line(x-10,y,x+10,y,4,INK)

# speech bubble
ellipse(386, 92, 372, 80, (255,255,255), INK, 8)
poly([(430,158),(492,158),(452,232)], (255,255,255))
line(430, 158, 452, 232, 7, INK); line(492, 158, 452, 232, 7, INK)
text("I SAW NOTHING.", 386, 60, 12, RED)

out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
with open(os.path.join(out, "entry.png"), "wb") as f:
    f.write(png)
print("entry.png", len(png))
