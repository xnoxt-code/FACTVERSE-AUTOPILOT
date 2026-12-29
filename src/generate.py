import argparse, asyncio, json, math, random, subprocess, re, time, urllib.request, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps
from src.visuals import fetch_commons_images

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
W, H = 1080, 1920
FONT_CANDIDATES = ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
BOLD_CANDIDATES = ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(map(str, cmd))}\n{p.stderr[-3500:]}")
    return p

def find_font(candidates):
    for item in candidates:
        if Path(item).exists(): return item
    raise RuntimeError("Required font not found. Install fonts-noto-core on the runner.")

FONT_PATH, BOLD_PATH = find_font(FONT_CANDIDATES), find_font(BOLD_CANDIDATES)
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LATIN_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def get_font(size, bold=False): return ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, size)
def get_latin_font(size, bold=False):
    path = LATIN_BOLD_PATH if bold else LATIN_PATH
    if not Path(path).exists(): path = BOLD_PATH if bold else FONT_PATH
    return ImageFont.truetype(path, size)

def wrap(draw, text, font, maxw):
    words, lines, line = str(text).split(), [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0,0), candidate, font=font)[2] <= maxw: line = candidate
        else:
            if line: lines.append(line)
            if draw.textbbox((0,0), word, font=font)[2] <= maxw: line = word
            else:
                chunk = ""
                for char in word:
                    if draw.textbbox((0,0), chunk+char, font=font)[2] > maxw and chunk:
                        lines.append(chunk); chunk = char
                    else: chunk += char
                line = chunk
    if line: lines.append(line)
    return lines

def gradient(seed):
    im = Image.new("RGB",(W,H),(4,7,15)); base = ImageDraw.Draw(im); shift=(seed*17)%18
    for y in range(H):
        glow=max(0,1-abs(y-470)/1550); c=(int(4+12*glow),int(7+10*glow),int(15+26*glow+shift))
        base.line((0,y,W,y),fill=c)
    d=ImageDraw.Draw(im,"RGBA"); rng=random.Random(seed)
    for _ in range(75):
        x,y=rng.randrange(W),rng.randrange(H); r=rng.choice((1,2,3))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(220,194,145,rng.randrange(30,100)))
    d.rectangle((35,35,W-35,H-35),outline=(191,148,79,65),width=2)
    return im

def draw_subject(draw, fact_id, center=(800,520)):
    x,y=center; gold,pale=(214,170,92,210),(235,224,194,175)
    if fact_id in ("venus-day","saturn-density"):
        r=175 if fact_id=="venus-day" else 145
        draw.ellipse((x-r,y-r,x+r,y+r),fill=(174,112,69,220),outline=gold,width=5)
        for k in range(5):
            yy=y-r+45+k*48; draw.arc((x-r+12,yy-30,x+r-12,yy+45),5,175,fill=(245,194,125,90),width=8)
        if fact_id=="saturn-density":
            draw.ellipse((x-275,y-70,x+275,y+70),outline=(223,190,130,220),width=24)
            draw.ellipse((x-275,y-70,x+275,y+70),outline=(246,222,175,100),width=4)
        else: draw.arc((x-260,y-250,x+260,y+250),205,330,fill=pale,width=5)
    elif fact_id=="octopus-hearts":
        draw.ellipse((x-95,y-85,x+95,y+90),fill=(143,104,126,220),outline=gold,width=5)
        for a in range(8):
            ang=math.radians(a*45); x2,y2=x+int(250*math.cos(ang)),y+int(240*math.sin(ang))
            draw.line((x,y+45,x2,y2),fill=(175,130,150,220),width=25); draw.ellipse((x2-13,y2-13,x2+13,y2+13),fill=gold)
        for ox,oy in [(-38,-20),(38,-20),(0,35)]: draw.ellipse((x+ox-15,y+oy-15,x+ox+15,y+oy+15),fill=(220,70,78,235))
    elif fact_id=="wombat-cubes":
        draw.ellipse((x-145,y-135,x+145,y+130),fill=(137,104,80,230),outline=gold,width=5)
        draw.ellipse((x-145,y-200,x-35,y-70),fill=(137,104,80,230),outline=gold,width=5)
        draw.ellipse((x+35,y-200,x+145,y-70),fill=(137,104,80,230),outline=gold,width=5)
        draw.ellipse((x-65,y-25,x-35,y+5),fill=(20,20,25,255)); draw.ellipse((x+35,y-25,x+65,y+5),fill=(20,20,25,255))
        for ox,oy in [(230,70),(285,125),(200,180)]: draw.rectangle((x+ox-22,y+oy-22,x+ox+22,y+oy+22),outline=gold,width=5)
    elif fact_id=="sharks-older-trees":
        pts=[(x-270,y),(x-90,y-65),(x+105,y-48),(x+245,y),(x+105,y+48),(x-90,y+65)]
        draw.polygon(pts,fill=(91,133,151,225),outline=gold)
        draw.polygon([(x-90,y-50),(x-175,y-145),(x-145,y-40)],fill=(91,133,151,230))
        draw.polygon([(x-85,y+45),(x-160,y+125),(x-130,y+25)],fill=(91,133,151,230))
        draw.polygon([(x+110,y-42),(x+165,y-105),(x+155,y-25)],fill=(91,133,151,230))
        draw.ellipse((x-205,y-15,x-185,y+5),fill=(255,245,225,255))
    else: draw.ellipse((x-140,y-140,x+140,y+140),outline=gold,width=6)


def draw_scene_overlay(im,fact,index,total):
    """Add fact-specific editorial diagrams on top of photos or illustrations."""
    d=ImageDraw.Draw(im,"RGBA")
    gold=(246,190,83,235); white=(245,245,238,225); blue=(90,180,235,225)
    if fact["id"]=="venus-day":
        if index in (1,2):
            d.arc((170,620,910,1360),195,345,fill=gold,width=12)
            d.ellipse((500,890,580,970),fill=(205,135,75,235),outline=white,width=4)
        elif index in (3,4):
            d.rounded_rectangle((135,900,945,1210),radius=28,fill=(4,12,25,205),outline=gold,width=4)
            d.text((190,950),"243 EARTH DAYS",font=get_latin_font(44,True),fill=white)
            d.text((190,1070),"225 EARTH DAYS",font=get_latin_font(44,True),fill=gold)
        else:
            d.arc((210,560,870,1220),30,300,fill=blue,width=18)
    elif fact["id"]=="octopus-hearts":
        if index in (1,2,3):
            for x,y in ((330,890),(540,760),(750,890)):
                d.polygon([(x,y+30),(x-55,y-20),(x-55,y-55),(x-25,y-70),(x,y-45),(x+25,y-70),(x+55,y-55),(x+55,y-20)],fill=(218,65,85,235),outline=white)
            d.line((385,900,485,825,595,825,695,900),fill=blue,width=9)
        else:
            d.rounded_rectangle((150,900,930,1120),radius=32,fill=(3,12,25,210),outline=blue,width=4)
            d.text((230,965),"3 HEARTS  •  8 ARMS",font=get_latin_font(38,True),fill=white)
    elif fact["id"]=="wombat-cubes":
        if index in (1,2,5):
            for x,y,size in ((330,920,95),(540,850,120),(750,930,80)):
                d.polygon([(x,y),(x+size,y-35),(x+size,y+size-35),(x,y+size)],fill=(192,145,91,220),outline=white)
                d.polygon([(x,y),(x+35,y-35),(x+size+35,y-35),(x+size,y)],fill=(225,180,115,235),outline=white)
        else:
            d.rounded_rectangle((140,900,940,1180),radius=28,fill=(4,12,25,210),outline=gold,width=4)
            d.text((210,950),"DIGESTION → CUBE SHAPE",font=get_latin_font(32,True),fill=white)
    elif fact["id"]=="sharks-older-trees":
        if index in (1,2,3):
            d.line((140,1060,940,1060),fill=white,width=8)
            for x,label,col in ((260,"SHARKS",blue),(780,"TREES",gold)):
                d.ellipse((x-42,1018,x+42,1102),fill=col,outline=white,width=3)
                d.text((x-95,1140),label,font=get_latin_font(30,True),fill=white)
        else:
            d.rounded_rectangle((145,900,935,1150),radius=28,fill=(3,12,25,210),outline=blue,width=4)
            d.text((220,970),"400+ MILLION YEARS",font=get_latin_font(38,True),fill=white)
    elif fact["id"]=="saturn-density":
        if index in (1,2,3):
            d.ellipse((245,900,425,1080),fill=(80,150,220,190),outline=white,width=5)
            d.ellipse((655,900,835,1080),fill=(205,155,95,210),outline=gold,width=5)
            d.text((260,1110),"WATER",font=get_latin_font(24,True),fill=white)
            d.text((675,1110),"SATURN",font=get_latin_font(24,True),fill=gold)
        else:
            d.arc((170,650,910,1390),195,345,fill=gold,width=15)
    d.rounded_rectangle((850,1430,1010,1495),radius=18,fill=(3,9,20,210),outline=gold,width=2)
    d.text((878,1447),f"SCENE {index}/{total}",font=get_latin_font(19,True),fill=white)


def create_animated_overlay(fact,index,total,duration,path):
    """Create a looping transparent cartoon host plus a moving fact diagram for one scene."""
    frames=[]
    palette={"venus-day":(220,145,78),"octopus-hearts":(177,112,145),"wombat-cubes":(160,120,88),"sharks-older-trees":(90,155,180),"saturn-density":(205,160,100)}
    accent=palette.get(fact.get("id"),(225,175,95))
    for frame_no in range(8):
        im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im,"RGBA")
        t=frame_no/8
        # Moving, fact-relevant diagram near the middle of the frame.
        cx,cy=540,900
        if fact["id"] == "saturn-density":
            if index == 1:
                d.arc((cx-260,cy-170,cx+260,cy+170),190,350,fill=(*accent,220),width=12)
                a=math.pi*(1.05+0.9*t)
                px=cx+int(250*math.cos(a)); py=cy+int(155*math.sin(a))
                d.ellipse((px-22,py-22,px+22,py+22),fill=(255,225,160,245),outline=(255,255,255,240),width=4)
            elif index == 2:
                d.rounded_rectangle((250,760,830,820),radius=25,fill=(70,145,215,190),outline=(245,245,235,230),width=4)
                d.rounded_rectangle((250,870,830,930),radius=25,fill=(195,145,85,190),outline=(245,220,175,230),width=4)
                marker=250+int(580*(0.69+0.08*math.sin(2*math.pi*t)))
                d.line((marker,735,marker,955),fill=(255,255,255,245),width=9)
            elif index == 3:
                for j in range(18):
                    a=2*math.pi*(j/18+t)
                    x=cx+int(210*math.cos(a)); y=cy+int(115*math.sin(a))
                    d.ellipse((x-9,y-9,x+9,y+9),fill=(225,205,165,230))
            elif index == 4:
                angle=math.pi*(0.15+0.7*t)
                d.ellipse((cx-250,cy-105,cx+250,cy+105),outline=(*accent,220),width=14)
                d.line((cx-245,cy+int(105*math.sin(angle)),cx+245,cy-int(105*math.sin(angle))),fill=(255,245,225,230),width=7)
            else:
                radius=115+int(12*math.sin(2*math.pi*t))
                d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=(*accent,235),width=12)
                d.arc((cx-190,cy-90,cx+190,cy+90),int(360*t),int(360*t+220),fill=(245,220,170,240),width=10)
        elif fact["id"] == "venus-day":
            if index == 1:
                d.ellipse((cx-150,cy-150,cx+150,cy+150),outline=(*accent,235),width=12)
                a=2*math.pi*t
                px=cx+int(245*math.cos(a)); py=cy+int(150*math.sin(a))
                d.ellipse((px-20,py-20,px+20,py+20),fill=(255,225,160,245),outline=(255,255,255,240),width=4)
            elif index == 2:
                d.arc((cx-280,cy-170,cx+280,cy+170),190,350,fill=(*accent,220),width=12)
                a=math.pi*(1.05+0.9*t)
                px=cx+int(250*math.cos(a)); py=cy+int(155*math.sin(a))
                d.ellipse((px-22,py-22,px+22,py+22),fill=(255,225,160,245),outline=(255,255,255,240),width=4)
            elif index == 3:
                for j in range(8):
                    a=2*math.pi*(j/8+t)
                    px=cx+int(220*math.cos(a)); py=cy+int(120*math.sin(a))
                    d.ellipse((px-12,py-12,px+12,py+12),fill=(255,220,165,230))
            elif index == 4:
                d.rounded_rectangle((250,760,830,820),radius=25,fill=(70,145,215,190),outline=(245,245,235,230),width=4)
                d.rounded_rectangle((250,870,830,930),radius=25,fill=(195,145,85,190),outline=(245,220,175,230),width=4)
                marker=250+int(580*(0.5+0.4*math.sin(2*math.pi*t)))
                d.line((marker,735,marker,955),fill=(255,255,255,245),width=9)
            else:
                angle=math.pi*(0.15+0.7*t)
                d.ellipse((cx-250,cy-105,cx+250,cy+105),outline=(*accent,220),width=14)
                d.line((cx-245,cy+int(105*math.sin(angle)),cx+245,cy-int(105*math.sin(angle))),fill=(255,245,225,230),width=7)
        elif fact["id"]=="octopus-hearts":
            pulse=1+0.16*math.sin(2*math.pi*t)
            if index == 1:
                for x,y in ((330,900),(540,790),(750,900)):
                    r=int(34*pulse)
                    d.ellipse((x-r,y-r,x+r,y+r),fill=(218,65,85,210),outline=(255,235,230,240),width=5)
                d.line((330,980,540,860,750,980),fill=(100,195,230,230),width=10)
            elif index == 2:
                for j in range(8):
                    a=2*math.pi*(j/8+t)
                    x=cx+int(210*math.cos(a)); y=cy+int(135*math.sin(a))
                    d.ellipse((x-18,y-18,x+18,y+18),fill=(100,195,230,220),outline=(255,255,255,235),width=3)
                d.ellipse((cx-65,cy-65,cx+65,cy+65),fill=(177,112,145,230),outline=(255,235,230,240),width=6)
            elif index == 3:
                for j in range(3):
                    x=340+j*200; y=820+int(22*math.sin(2*math.pi*t+j))
                    d.ellipse((x-48,y-48,x+48,y+48),outline=(218,65,85,235),width=12)
                    d.arc((x-75,y-75,x+75,y+75),int(360*t),int(360*t+220),fill=(255,235,230,230),width=7)
            elif index == 4:
                for j in range(8):
                    a=2*math.pi*j/8
                    x=cx+int(240*math.cos(a)); y=cy+int(150*math.sin(a))
                    d.line((cx,cy,x,y),fill=(100,195,230,220),width=12)
                    d.ellipse((x-15,y-15,x+15,y+15),fill=(218,65,85,230))
            else:
                r=95+int(18*math.sin(2*math.pi*t))
                d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(218,65,85,240),width=14)
                d.arc((cx-210,cy-125,cx+210,cy+125),int(360*t),int(360*t+260),fill=(100,195,230,235),width=12)
        elif fact["id"]=="wombat-cubes":
            if index == 1:
                lift=int(34*math.sin(2*math.pi*t))
                for x,y,size in ((340,910,95),(540,860,115),(740,920,80)):
                    y-=lift
                    d.polygon([(x,y),(x+size,y-35),(x+size,y+size-35),(x,y+size)],fill=(190,145,90,220),outline=(255,235,205,240))
                    d.polygon([(x,y),(x+35,y-35),(x+size+35,y-35),(x+size,y)],fill=(225,180,115,235),outline=(255,235,205,240))
            elif index == 2:
                shift=int(95*math.sin(2*math.pi*t))
                d.line((230,1010,850,1010),fill=(245,225,190,210),width=9)
                x=540+shift
                d.polygon([(x-65,900),(x+20,865),(x+85,900),(x,y+0 if False else 1010)],fill=(205,155,95,235),outline=(255,245,220,245))
                d.polygon([(x-65,900),(x,y:=865),(x+20,830),(x+20,865)],fill=(235,190,130,240),outline=(255,245,220,245))
            elif index == 3:
                for j in range(5):
                    x=260+j*140
                    pulse=1+0.12*math.sin(2*math.pi*t+j*0.8)
                    r=int(30*pulse)
                    d.rectangle((x-r,900-r,x+r,900+r),outline=(235,185,115,240),width=9)
                    d.line((x-r,900-r,x+r,900+r),fill=(255,235,205,210),width=4)
            elif index == 4:
                for j in range(4):
                    y=760+j*105
                    offset=int(45*math.sin(2*math.pi*t+j))
                    d.arc((260+offset,y,820+offset,y+180),190,350,fill=(220,175,115,225),width=13)
                d.text((360,1120),"GUT MOTION",font=get_latin_font(30,True),fill=(255,235,205,240))
            else:
                for j in range(3):
                    x=390+j*150
                    y=890-int(65*math.sin(2*math.pi*t+j*1.4))
                    d.polygon([(x,y-48),(x+48,y),(x,y+48),(x-48,y)],fill=(195,145,90,225),outline=(255,240,215,245))
                d.arc((270,780,810,1120),int(360*t),int(360*t+230),fill=(255,220,160,230),width=10)
        elif fact["id"]=="sharks-older-trees":
            if index == 1:
                x=170+int(740*t)
                d.line((170,940,910,940),fill=(235,235,225,210),width=8)
                d.ellipse((x-28,912,x+28,968),fill=(*accent,245),outline=(255,255,255,245),width=5)
                d.polygon([(x,980),(x-18,950),(x+18,950)],fill=(*accent,245))
            elif index == 2:
                pulse=1+0.15*math.sin(2*math.pi*t)
                r=int(90*pulse)
                d.polygon([(cx,cy-r),(cx-r,cy+100),(cx+r,cy+100)],fill=(110,155,180,215),outline=(245,235,215,245))
                d.arc((cx-r-35,cy-r-35,cx+r+35,cy+r+130),int(360*t),int(360*t+230),fill=(*accent,245),width=12)
            elif index == 3:
                for j in range(4):
                    x=300+j*160
                    r=34+int(10*math.sin(2*math.pi*t+j))
                    d.ellipse((x-r,cy-r,x+r,cy+r),outline=(245,235,215,230),width=7)
                marker=170+int(740*t)
                d.line((170,1080,910,1080),fill=(*accent,230),width=9)
                d.ellipse((marker-18,1062,marker+18,1098),fill=(245,220,165,245))
            elif index == 4:
                for j in range(5):
                    x=250+j*145
                    height=190+int(35*math.sin(2*math.pi*t+j*0.7))
                    d.line((x,cy+140,x,cy+140-height),fill=(135,175,125,230),width=18)
                    d.polygon([(x,cy+140-height-75),(x-62,cy+140-height+5),(x+62,cy+140-height+5)],fill=(75,135,105,220),outline=(235,225,195,230))
            else:
                left=150+int(20*math.sin(2*math.pi*t))
                right=780+int(80*math.sin(2*math.pi*t))
                d.ellipse((left,cy-125,left+250,cy+125),outline=(90,170,205,240),width=13)
                d.ellipse((right,cy-85,right+170,cy+85),outline=(235,190,120,240),width=13)
                d.line((left+250,cy,right,cy),fill=(245,235,215,220),width=8)
        # Small animated cartoon explainer character, different pose every frame.
        bob=int(12*math.sin(2*math.pi*t))
        x,y=850,1190+bob
        skin=(245,205,160,255); shirt=(*accent,255); ink=(25,27,36,255)
        # legs and shoes
        d.line((x-38,y+210,x-55,y+285),fill=ink,width=18)
        d.line((x+38,y+210,x+55,y+285),fill=ink,width=18)
        d.ellipse((x-88,y+270,x-25,y+300),fill=ink); d.ellipse((x+25,y+270,x+88,y+300),fill=ink)
        # torso
        d.rounded_rectangle((x-78,y+85,x+78,y+225),radius=42,fill=shirt,outline=(255,245,220,255),width=6)
        # arms wave
        arm=int(35*math.sin(2*math.pi*t))
        d.line((x-65,y+115,x-125,y+175),fill=skin,width=24)
        d.line((x+65,y+115,x+135,y+35+arm),fill=skin,width=24)
        d.ellipse((x+118,y+15+arm,x+155,y+52+arm),fill=skin,outline=ink,width=3)
        # head, ears, hair, face
        d.ellipse((x-100,y-75,x-55,y-25),fill=skin,outline=ink,width=4)
        d.ellipse((x+55,y-75,x+100,y-25),fill=skin,outline=ink,width=4)
        d.ellipse((x-88,y-120,x+88,y+65),fill=skin,outline=ink,width=6)
        d.arc((x-92,y-145,x+92,y+30),180,355,fill=(45,35,32,255),width=18)
        blink=frame_no in (3,4)
        if blink:
            d.line((x-48,y-25,x-20,y-25),fill=ink,width=7); d.line((x+20,y-25,x+48,y-25),fill=ink,width=7)
        else:
            d.ellipse((x-48,y-38,x-24,y-5),fill=ink); d.ellipse((x+24,y-38,x+48,y-5),fill=ink)
        d.arc((x-30,y-5,x+30,y+35),5,175,fill=(130,55,55,255),width=5)
        d.ellipse((x-13,y-5,x+13,y+8),fill=(220,120,110,110))
        # collar badge
        d.ellipse((x-20,y+100,x+20,y+140),fill=(255,245,220,255),outline=ink,width=3)
        d.text((x-13,y+106),"F",font=get_latin_font(25,True),fill=ink)
        frames.append(im)
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=125,loop=0,disposal=2,optimize=True)

def make_scene(fact,text,index,total,path,photo=None):
    if photo and Path(photo).exists():
        raw=Image.open(photo).convert("RGB")
        im=ImageOps.fit(raw,(W,H),method=Image.Resampling.LANCZOS,centering=(0.5,0.46))
        im=ImageEnhance.Color(im).enhance(1.08)
        im=ImageEnhance.Contrast(im).enhance(1.08)
    else:
        # Original, license-safe illustrated scene when Commons has no suitable photo.
        seed=sum(ord(ch) for ch in str(fact.get("id","fact")))+index*31
        im=gradient(seed)
        art=ImageDraw.Draw(im,"RGBA")
        draw_subject(art,fact.get("id",""),center=(540,620))
        # Scene-specific original compositions prevent the same fallback artwork repeating.
        scene_no=index
        if fact.get("id")=="saturn-density":
            gold=(230,190,120,220); pale=(225,230,240,190)
            if scene_no==1:
                art.arc((130,300,950,980),195,345,fill=pale,width=7)
                art.ellipse((790,340,850,400),outline=gold,width=5)
                art.ellipse((810,360,830,380),fill=gold)
            elif scene_no==2:
                art.ellipse((145,950,365,1170),fill=(90,155,220,170),outline=pale,width=6)
                art.ellipse((690,950,910,1170),fill=(205,155,95,190),outline=gold,width=6)
                art.arc((175,990,335,1130),190,350,fill=(235,245,255,220),width=7)
                art.text((205,1190),"WATER",font=get_latin_font(28,True),fill=pale)
                art.text((720,1190),"SATURN",font=get_latin_font(28,True),fill=gold)
            elif scene_no==3:
                art.arc((160,340,920,1100),20,320,fill=pale,width=12)
                art.arc((220,400,860,1040),30,310,fill=gold,width=10)
                art.ellipse((475,555,605,685),outline=(240,220,180,220),width=5)
                art.line((540,690,540,890),fill=pale,width=5)
                art.text((370,910),"GAS GIANT",font=get_latin_font(32,True),fill=gold)
            elif scene_no==4:
                for j in range(6):
                    yy=350+j*105
                    art.arc((180,yy,900,yy+170),5,175,fill=(190+j*7,150+j*5,105+j*4,175),width=13)
                art.ellipse((465,430,615,580),outline=pale,width=5)
                art.text((350,1110),"HYDROGEN  •  HELIUM",font=get_latin_font(25,True),fill=gold)
            else:
                for j in range(4):
                    rr=220+j*65
                    art.arc((540-rr,620-rr//2,540+rr,620+rr//2),195,345,fill=(225,190-j*8,130,170),width=7)
                for x0,y0 in [(210,430),(850,520),(300,900),(780,920)]:
                    art.ellipse((x0-16,y0-16,x0+16,y0+16),fill=pale)
        else:
            motif=scene_no%4
            if motif==1: art.arc((130,300,950,1100),205,335,fill=(235,210,160,170),width=7)
            elif motif==2:
                for rr in (70,125,180): art.ellipse((540-rr,620-rr,540+rr,620+rr),outline=(225,190,130,110),width=4)
            elif motif==3:
                art.line((160,930,920,360),fill=(225,190,130,150),width=8)
                art.ellipse((820,330,900,410),outline=(235,225,195,180),width=5)
            else:
                for x0 in (250,540,830): art.ellipse((x0-28,930,x0+28,986),outline=(235,210,160,170),width=5)
        art.rounded_rectangle((85,260,995,1020),radius=44,outline=(214,170,92,95),width=3)
    draw_scene_overlay(im,fact,index,total)
    # Keep most of the real photograph or original illustration visible; reserve only a slim lower subtitle band.
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(overlay)
    for y in range(H):
        alpha=int(4+75*(y/H)**2)
        od.line((0,y,W,y),fill=(2,5,10,alpha))
    od.rectangle((0,0,W,180),fill=(0,0,0,65))
    od.rectangle((0,1500,W,H),fill=(0,0,0,145))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
    d=ImageDraw.Draw(im,"RGBA")
    # Pro explainer layout: strong editorial hook, compact category badge and scene progress.
    d.rounded_rectangle((48,42,1032,142),radius=30,fill=(5,12,27,220),outline=(235,185,92,190),width=3)
    d.text((82,68),"FACTVERSE",font=get_latin_font(30,True),fill=(255,255,255,255))
    d.text((W-330,76),fact["category"],font=get_latin_font(18,True),fill=(238,198,128,255))
    # Each scene gets its own short headline derived from its narration, not a repeated title card.
    headline=re.split(r"[।!?]",str(text).strip())[0].strip()
    headline_words=headline.split()
    headline=" ".join(headline_words) or fact["topic"]
    d.rounded_rectangle((48,205,1032,515),radius=34,fill=(4,10,23,185),outline=(255,255,255,48),width=2)
    d.text((82,235),"THE BIG QUESTION" if index==1 else f"FACT {index:02d}",font=get_latin_font(22,True),fill=(245,190,83,255))
    head_font=get_font(49,True); head_lines=wrap(d,headline,head_font,900); yy=290
    for line in head_lines[:3]:
        d.text((82,yy),line,font=head_font,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,180)); yy+=66
    # Timed narration captions are burned in from captions.srt during final rendering.
    # Animated-render progress indicator, kept clear of platform UI edges.
    d.rounded_rectangle((48,1850,1032,1864),radius=7,fill=(255,255,255,45))
    progress_x=48+int(984*index/max(1,total))
    d.rounded_rectangle((48,1850,progress_x,1864),radius=7,fill=(245,190,83,255))
    im.save(path,quality=96)
async def create_voice_segments(scenes,directory):
    """Try free Microsoft neural Hindi voice first; fall back to Google Hindi TTS if blocked."""
    from gtts import gTTS
    import edge_tts

    directory.mkdir(parents=True,exist_ok=True)
    paths=[directory/f"voice_scene_{i:02d}.mp3" for i in range(1,len(scenes)+1)]
    provider="Microsoft Edge Neural Hindi (hi-IN-MadhurNeural)"
    for text,path in zip(scenes,paths):
        edge_ok=False
        last_edge_error=None
        for edge_attempt in range(1,3):
            try:
                communicate=edge_tts.Communicate(text=text,voice="hi-IN-MadhurNeural",rate="+12%",volume="+0%")
                await communicate.save(str(path))
                edge_ok=path.exists() and path.stat().st_size>1000
                if edge_ok: break
                last_edge_error=RuntimeError("Edge TTS returned an empty audio segment.")
            except Exception as exc:
                last_edge_error=exc
                path.unlink(missing_ok=True)
            if edge_attempt<2: await asyncio.sleep(2*edge_attempt)
        if not edge_ok:
            print(f"Edge neural Hindi TTS unavailable for this scene; using Google fallback: {last_edge_error}")
            provider="Google gTTS Hindi fallback (free; less expressive)"
            last_error=None
            for attempt in range(1,4):
                try:
                    gTTS(text=text,lang="hi",slow=False).save(str(path))
                    if not path.exists() or path.stat().st_size<1000:
                        raise RuntimeError("Google TTS returned an empty audio segment.")
                    break
                except Exception as exc:
                    last_error=exc; path.unlink(missing_ok=True)
                    if attempt<3: await asyncio.sleep(2*attempt)
            else:
                for partial in paths: partial.unlink(missing_ok=True)
                raise RuntimeError(f"Both free Hindi TTS paths unavailable: {last_error}")
    return provider
def combine_audio_segments(paths,output):
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]
    for path in paths: cmd += ["-i",str(path)]
    labels="".join(f"[{i}:a]" for i in range(len(paths)))
    voice_filter=f"{labels}concat=n={len(paths)}:v=0:a=1,atempo=1.08,highpass=f=85,lowpass=f=11500,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=1.8,acompressor=threshold=-20dB:ratio=2.2:attack=15:release=120,loudnorm=I=-16:TP=-1.5:LRA=9[aout]"
    cmd += ["-filter_complex",voice_filter,"-map","[aout]","-c:a","libmp3lame","-q:a","4",str(output)]
    run(cmd)

def create_ambient_music(duration, output):
    """Create a quiet, original ambient bed locally; no copyrighted music assets."""
    # Soft original synth pad (harmonic tones), not broadband noise.
    run([
        "ffmpeg","-y","-hide_banner","-loglevel","error",
        "-f","lavfi","-i",f"sine=frequency=110:sample_rate=44100:duration={duration:.3f}",
        "-f","lavfi","-i",f"sine=frequency=164.81:sample_rate=44100:duration={duration:.3f}",
        "-f","lavfi","-i",f"sine=frequency=220:sample_rate=44100:duration={duration:.3f}",
        "-f","lavfi","-i",f"sine=frequency=329.63:sample_rate=44100:duration={duration:.3f}",
        "-filter_complex","[0:a]volume=0.12[a0];[1:a]volume=0.075[a1];[2:a]volume=0.045[a2];[3:a]volume=0.025[a3];[a0][a1][a2][a3]amix=inputs=4:normalize=0,lowpass=f=900,highpass=f=70,tremolo=f=0.12:d=0.12,volume=0.45,afade=t=in:st=0:d=2,afade=t=out:st="+f"{max(0,duration-3):.3f}"+":d=3[aout]",
        "-map","[aout]","-ac","2","-c:a","aac","-b:a","96k",str(output)
    ])


def create_scene_sfx(scene_durations, output):
    """Create original soft whoosh accents, varied per scene; no stock audio."""
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]
    starts=[]; elapsed=0.0
    for duration in scene_durations:
        starts.append(elapsed); elapsed+=duration
    for i,_ in enumerate(starts):
        cmd += ["-f","lavfi","-i","anoisesrc=color=pink:amplitude=0.10:sample_rate=44100:duration=0.78"]
    labels=[]
    cutoffs=[1800,2600,1400,3200,2100]
    for i,start in enumerate(starts):
        delay=int(start*1000)
        labels.append(f"[{i}:a]highpass=f=180,lowpass=f={cutoffs[i%len(cutoffs)]},volume=0.28,afade=t=in:st=0:d=0.16,afade=t=out:st=0.42:d=0.34,adelay={delay}|{delay}[s{i}]")
    mix="".join(f"[s{i}]" for i in range(len(starts)))
    fc=";".join(labels)+f";{mix}amix=inputs={len(starts)}:duration=longest:normalize=0,alimiter=limit=0.75[out]"
    cmd += ["-filter_complex",fc,"-map","[out]","-c:a","aac","-b:a","96k",str(output)]
    run(cmd)

def probe_duration(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True)
    return float(out.strip())

def stamp(seconds):
    ms=max(0,int(seconds*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def make_srt(scenes,durations,path):
    elapsed=0.0; rows=[]; counter=1
    for scene,duration in zip(scenes,durations):
        # Split narration into short readable phrases and estimate timing proportionally.
        phrases=[]
        for sentence in re.split(r"(?<=[।!?])\s+",scene.strip()):
            words=sentence.split()
            while words:
                phrases.append(" ".join(words[:5])); words=words[5:]
        if not phrases: phrases=[scene.strip()]
        weights=[max(1,len(x.split())) for x in phrases]; total=sum(weights); local=0.0
        for phrase,weight in zip(phrases,weights):
            span=duration*weight/total
            rows.append(f"{counter}\n{stamp(elapsed+local)} --> {stamp(elapsed+local+span)}\n{phrase}\n")
            counter+=1; local+=span
        elapsed+=duration
    path.write_text("\n".join(rows),encoding="utf-8",newline="\n")
def make_thumbnail(fact,scene_file,path):
    thumb=Image.new("RGB",(1280,720),(5,8,17))
    bg=Image.open(scene_file).convert("RGB").resize((1280,720)).filter(ImageFilter.GaussianBlur(9)); thumb.paste(bg,(0,0))
    d=ImageDraw.Draw(thumb,"RGBA"); d.rectangle((0,0,1280,720),fill=(0,0,0,125))
    d.rounded_rectangle((55,45,650,110),radius=22,fill=(176,127,52,240))
    d.text((82,60),"FACTVERSE  /  "+fact["category"],font=get_latin_font(25,True),fill=(255,255,255,255))
    lines=wrap(d,fact.get("hook",fact["topic"]),get_font(58,True),1120); yy=325-len(lines)*76//2
    for line in lines:
        d.text((70,yy),line,font=get_font(58,True),fill=(255,250,235,255),stroke_width=2,stroke_fill=(0,0,0,255)); yy+=76
    d.text((70,640),"DUNIYA KE ANSUNE RAAZ",font=get_latin_font(25,True),fill=(225,185,110,255)); thumb.save(path,quality=92)

def validate_facts(facts):
    if not isinstance(facts,list) or not facts: raise RuntimeError("data/facts.json must contain a non-empty list.")
    ids=set(); required={"id","topic","category","scenes","source","source_name"}
    for i,fact in enumerate(facts):
        missing=required-set(fact)
        if missing: raise RuntimeError(f"Fact #{i+1} is missing fields: {sorted(missing)}")
        if fact["id"] in ids: raise RuntimeError(f"Duplicate fact id: {fact['id']}")
        ids.add(fact["id"])
        if len(fact["scenes"])<3 or not all(isinstance(x,str) and x.strip() for x in fact["scenes"]): raise RuntimeError(f"Fact {fact['id']} needs at least 3 non-empty scene paragraphs.")
        if not str(fact["source"]).startswith("https://"): raise RuntimeError(f"Fact {fact['id']} must use an HTTPS source URL.")

def render(fact,audio,scene_durations):
    scene_files=[]
    queries=fact.get("visual_queries",[])
    if len(queries)<len(fact["scenes"]):
        raise RuntimeError("Real-photo quality gate failed: each narration scene needs its own visual query.")
    visual_paths=fetch_commons_images(queries,OUT/"assets")
    if len(visual_paths)<len(fact["scenes"]):
        visual_paths += [None] * (len(fact["scenes"])-len(visual_paths))
    visual_paths=visual_paths[:len(fact["scenes"])]
    photo_count=sum(1 for p in visual_paths if p and Path(p).exists())
    illustrated_count=len(visual_paths)-photo_count
    credits_path=OUT/"assets"/"ATTRIBUTION.json"
    for i,txt in enumerate(fact["scenes"],1):
        p=OUT/f"scene{i:02}.png"
        make_scene(fact,txt,i,len(fact["scenes"]),p,visual_paths[i-1])
        scene_files.append(p)
    make_srt(fact["scenes"],scene_durations,OUT/"captions.srt")
    duration=sum(scene_durations)
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]
    for p,sd in zip(scene_files,scene_durations):
        cmd += ["-loop","1","-framerate","30","-t",f"{sd:.4f}","-i",str(p)]
    animated_files=[]
    for i,sd in enumerate(scene_durations,1):
        gif=OUT/f"animated_scene{i:02}.gif"
        create_animated_overlay(fact,i,len(scene_files),sd,gif)
        animated_files.append(gif)
    for gif in animated_files:
        cmd += ["-ignore_loop","0","-i",str(gif)]
    cmd += ["-i",str(audio)]
    n=len(scene_files)
    pieces=[]
    for i in range(n):
        base=f"[{i}:v]scale=1080:1920,zoompan=z='min(zoom+0.0012,1.14)':x='iw/2-(iw/zoom/2)+sin(on/38)*24':y='ih/2-(ih/zoom/2)+cos(on/46)*18':d=1:s=1080x1920:fps=30,trim=duration={scene_durations[i]:.4f},setpts=PTS-STARTPTS[base{i}]"
        anim=f"[base{i}][{n+i}:v]overlay=0:0:shortest=1,trim=duration={scene_durations[i]:.4f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.18,fade=t=out:st={max(0,scene_durations[i]-0.18):.4f}:d=0.18[v{i}]"
        pieces.extend([base,anim])
    fc=";".join(pieces)+";"+"".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vbase]"
    # Burn phrase-timed Hindi subtitles into the final video.
    fc += ";[vbase]subtitles=output/captions.srt:force_style='FontName=Noto Sans Devanagari,FontSize=8,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=3,BackColour=&H99030A14,Outline=1,Shadow=0,Alignment=2,MarginV=30'[vfinal]"
    output=OUT/"FACTVERSE_SHORT.mp4"
    music=OUT/"ambient_music.m4a"
    sfx=OUT/"scene_sfx.m4a"
    create_ambient_music(duration,music)
    create_scene_sfx(scene_durations,sfx)
    cmd += ["-i",str(music),"-i",str(sfx)]
    fc+=f";[{2*n}:a]highpass=f=85,loudnorm=I=-16:TP=-1.5:LRA=10[voicebed];[{2*n+1}:a]volume=0.10[amb];[{2*n+2}:a]volume=0.55[sfxbed];[voicebed][amb][sfxbed]amix=inputs=3:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]"
    cmd += ["-filter_complex",fc,"-map","[vfinal]","-map","[aout]","-c:v","libx264","-preset","medium","-tune","stillimage","-threads","2","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",f"{duration:.3f}","-movflags","+faststart",str(output)]
    run(cmd)
    make_thumbnail(fact,scene_files[0],OUT/"THUMBNAIL.jpg")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height,duration","-show_entries","format=duration","-of","json",str(output)],text=True))
    streams=probe.get("streams",[])
    video=next((x for x in streams if x.get("codec_type")=="video"),None)
    sound=next((x for x in streams if x.get("codec_type")=="audio"),None)
    vd=float(probe["format"]["duration"])
    ad=float(sound.get("duration",0)) if sound else 0.0
    if not video or not sound: raise RuntimeError("Quality check failed: MP4 must contain audio and video streams.")
    if (video.get("width"),video.get("height"))!=(1080,1920): raise RuntimeError("Quality check failed: expected 1080x1920 video.")
    if ad<=0 or abs(vd-ad)>0.50: raise RuntimeError(f"Quality check failed: encoded audio/video stream mismatch ({ad:.2f}s audio vs {vd:.2f}s video).")
    if abs(vd-duration)>0.75: raise RuntimeError(f"Quality check failed: rendered video duration differs from mastered narration ({duration:.2f}s target vs {vd:.2f}s video).")
    if output.stat().st_size<250000: raise RuntimeError("Quality check failed: MP4 file is unexpectedly small.")
    if not credits_path.exists(): raise RuntimeError("Quality check failed: real-photo attribution file is missing.")
    credits=json.loads(credits_path.read_text(encoding="utf-8"))
    if len(credits)<photo_count: raise RuntimeError("Quality check failed: not every downloaded photograph has attribution metadata.")
    if not all(p.exists() and p.stat().st_size>10000 for p in scene_files):
        raise RuntimeError("Quality check failed: one or more scene image files are missing or too small.")
    visual_hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in scene_files}
    unique_visuals=len(visual_hashes)
    if unique_visuals < min(3,len(scene_files)):
        raise RuntimeError(f"Visual variety check failed: only {unique_visuals} distinct scene images.")
    animated_hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in animated_files}
    unique_animations=len(animated_hashes)
    if unique_animations != len(animated_files):
        raise RuntimeError(f"Animation variety check failed: {unique_animations}/{len(animated_files)} animated overlays are distinct.")
    animation_frames=[]
    for gif in animated_files:
        with Image.open(gif) as anim:
            animation_frames.append(getattr(anim,"n_frames",1))
    if any(count < 2 for count in animation_frames):
        raise RuntimeError("Animation check failed: a scene overlay contains fewer than two frames.")
    if photo_count < 2:
        raise RuntimeError(f"Real-photo quality gate failed: only {photo_count}/{len(scene_files)} relevant reusable photographs were found.")
    return {"topic":fact["topic"],"audio_seconds":round(duration,2),"video_seconds":round(vd,2),"video_bytes":output.stat().st_size,"resolution":"1080x1920","source":fact["source"],"photo_scenes":photo_count,"illustrated_scenes":illustrated_count,"total_scenes":len(scene_files),"unique_scene_images":unique_visuals,"unique_animated_overlays":unique_animations,"animation_frame_counts":animation_frames,"animated_cartoon_scenes":len(animated_files),"moving_fact_diagrams":len(animated_files),"visual_queries":queries,"subtitle_timing":"scene audio duration aligned; phrase timing estimated by word count, not forced alignment","voiceover":"Microsoft Edge neural Hindi attempted; Google gTTS fallback if unavailable","sound_effects":"original per-scene filtered whoosh accents; peak-limited; listening check remains a manual perceptual check","background_music":"original low-level harmonic synth pad mixed beneath narration","visual_mode":"licensed Wikimedia Commons photographs plus original vector illustrations where needed","quality_check":"PASS — streams, sync, resolution, distinct scene images, distinct multi-frame animations, minimum real-photo coverage and attribution metadata verified"}
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--mock-audio",action="store_true",help="Local render test only; uses synthetic audio, not Hindi TTS."); args=parser.parse_args()
    OUT.mkdir(exist_ok=True); facts=json.loads((ROOT/"data/facts.json").read_text(encoding="utf-8")); validate_facts(facts)
    cursor=ROOT/"data/cursor.txt"
    try: idx=int(cursor.read_text().strip())%len(facts)
    except (ValueError,OSError): idx=0
    fact=facts[idx]; scenes=fact["scenes"]; (OUT/"script.txt").write_text(" ".join(scenes),encoding="utf-8")
    hook=fact.get("hook",fact["topic"]).strip()
    tags=["Hindi facts","amazing facts","mystery facts","science facts","unknown facts","FACTVERSE","shorts"]
    metadata={"title":hook[:78].rstrip()+" | FACTVERSE #shorts","description":hook+"\n\n"+fact["topic"]+"\n\nIs short mein janiye ek hairaan karne wala fact, simple Hindi explanation ke saath.\n\nSource: "+fact["source_name"]+" — "+fact["source"]+"\n\nFACTVERSE — Duniya Ke Ansune Raaz","hashtags":["#HindiFacts","#AmazingFacts","#Mystery","#ScienceFacts","#Shorts"],"tags":tags,"source":fact["source"],"review_required":True}
    (OUT/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    segment_dir=OUT/"voice_segments"; paths=[segment_dir/f"voice_scene_{i:02d}.mp3" for i in range(1,len(scenes)+1)]
    if args.mock_audio:
        segment_dir.mkdir(parents=True,exist_ok=True); weights=[max(1,len(s)) for s in scenes]; total=45.0
        for i,w in enumerate(weights): run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","lavfi","-i",f"sine=frequency={220+i*15}:sample_rate=44100:duration={total*w/sum(weights):.3f}","-q:a","5",str(paths[i])])
        voice="synthetic test audio — NOT Hindi TTS"
    else: voice=asyncio.run(create_voice_segments(scenes,segment_dir))
    if not args.mock_audio and not voice.startswith(("Microsoft Edge Neural Hindi","Google gTTS Hindi fallback","Hindi TTS (","Hindi TTS delivery","Hindi TTS fallback","Hindi TTS emergency fallback")):
        raise RuntimeError("Voice quality gate failed: a real Hindi TTS provider is required.")
    # Build scene timings from the measured mastered MP3, not a hard-coded speed ratio.
    raw_segment_durations=[probe_duration(p) for p in paths]
    audio=OUT/"voice.mp3"
    combine_audio_segments(paths,audio)
    duration=probe_duration(audio)
    raw_total=sum(raw_segment_durations)
    if raw_total<=0: raise RuntimeError("Voice timing quality gate failed: source segments have no duration.")
    durations=[duration*(part/raw_total) for part in raw_segment_durations]
    durations[-1]=max(0.01,duration-sum(durations[:-1]))
    if not 25<=duration<=75: raise RuntimeError(f"Voiceover duration {duration:.1f}s is outside accepted 25–75s range.")
    report=render(fact,audio,durations); report["voice_mode"]=voice
    credits_path=OUT/"assets"/"ATTRIBUTION.json"
    if credits_path.exists():
        credits=json.loads(credits_path.read_text(encoding="utf-8"))
        if credits:
            credit_lines=[f'{x.get("file","")} — {x.get("author","")} — {x.get("license","")} — {x.get("source","")}' for x in credits]
            metadata["description"] += "\n\nVisual credits (Wikimedia Commons):\n" + "\n".join(credit_lines)
            (OUT/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/"quality_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    cursor.write_text(str((idx+1)%len(facts))+"\n",encoding="utf-8")
    print("SUCCESS: "+json.dumps(report,ensure_ascii=False))

if __name__=="__main__": main()
