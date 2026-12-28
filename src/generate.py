import argparse, asyncio, json, math, random, subprocess, re, time, urllib.request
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
        art.rounded_rectangle((85,260,995,1020),radius=44,outline=(214,170,92,95),width=3)
    # Keep most of the real photograph or original illustration visible; reserve only a slim lower subtitle band.
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(overlay)
    for y in range(H):
        alpha=int(4+75*(y/H)**2)
        od.line((0,y,W,y),fill=(2,5,10,alpha))
    od.rectangle((0,0,W,180),fill=(0,0,0,65))
    od.rectangle((0,1500,W,H),fill=(0,0,0,145))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
    d=ImageDraw.Draw(im,"RGBA")
    d.text((55,62),"FACTVERSE",font=get_latin_font(30,True),fill=(255,255,255,245),stroke_width=2,stroke_fill=(0,0,0,180))
    d.text((55,111),fact["category"],font=get_latin_font(19,True),fill=(238,198,128,245),stroke_width=1,stroke_fill=(0,0,0,180))
    d.text((W-190,70),f"{index:02d}/{total:02d}",font=get_latin_font(22,True),fill=(255,255,255,230),stroke_width=1,stroke_fill=(0,0,0,180))
    # Subtitle-safe area, no large text card obscuring the photograph.
    d.rounded_rectangle((44,1530,1036,1775),radius=20,fill=(0,0,0,105),outline=(255,255,255,45),width=1)
    font=get_font(37,True); lines=wrap(d,text,font,900); y=1650-len(lines)*54//2
    for line in lines:
        d.text((90,y),line,font=font,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,220)); y+=54
    im.save(path,quality=96)
def create_bunty_voice_segments(scenes, directory, api_key):
    """Generate one Hindi audio segment per scene through the official vidIQ MCP server."""
    endpoint = "https://mcp.vidiq.com/mcp"
    request_id = 1

    def call(tool_name, arguments):
        nonlocal request_id
        body = json.dumps({
            "jsonrpc": "2.0", "id": request_id, "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments}
        }).encode("utf-8")
        request_id += 1
        req = urllib.request.Request(
            endpoint, data=body, method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream"
            }
        )
        with urllib.request.urlopen(req, timeout=45) as response:
            raw = response.read().decode("utf-8", errors="replace")
        payloads = []
        for line in raw.splitlines():
            if line.startswith("data:"):
                try:
                    payloads.append(json.loads(line[5:].strip()))
                except json.JSONDecodeError:
                    continue
        if not payloads:
            try:
                payloads = [json.loads(raw)]
            except json.JSONDecodeError as exc:
                raise RuntimeError("vidIQ MCP returned an unreadable response.") from exc
        payload = payloads[-1]
        if payload.get("error"):
            raise RuntimeError(f"vidIQ MCP error: {payload['error']}")
        result = payload.get("result", payload)
        if result.get("isError"):
            detail = " ".join(x.get("text", "") for x in result.get("content", []))
            raise RuntimeError(f"vidIQ voice tool rejected the request: {detail[:500]}")
        structured = result.get("structuredContent")
        if isinstance(structured, dict):
            return structured
        for item in result.get("content", []):
            raw_text = item.get("text", "")
            if raw_text:
                try:
                    parsed = json.loads(raw_text)
                    if isinstance(parsed, dict):
                        return parsed
                except json.JSONDecodeError:
                    pass
        return result

    started = call("vidiq_voiceover_generate", {
        "scriptLines": scenes,
        "voiceId": "FZkK3TvQ0pjyDmT8fzIW",
        "output": "url_only"
    })
    status = started.get("status")
    if status == "quoted":
        raise RuntimeError("vidIQ returned a quote instead of starting Bunty voice generation.")
    job_id = started.get("mcpJobId")
    result = started.get("result")
    if not result and job_id:
        for _ in range(80):
            time.sleep(3)
            polled = call("vidiq_job_poll", {"mcpJobId": job_id})
            if polled.get("status") == "completed":
                result = polled.get("result")
                break
            if polled.get("status") in ("failed", "expired", "refunded"):
                raise RuntimeError(f"vidIQ Bunty voice job ended with status {polled.get('status')}.")
        if not result:
            raise RuntimeError("Timed out waiting for vidIQ Bunty voice generation.")
    if not isinstance(result, dict):
        raise RuntimeError("vidIQ Bunty voice response did not include an audio result.")
    lines = result.get("lines") or []
    if len(lines) != len(scenes):
        raise RuntimeError("vidIQ did not return one Bunty audio segment per scene.")
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for index, item in enumerate(lines, 1):
        audio_url = item.get("audioUrl")
        if not isinstance(audio_url, str) or not audio_url.startswith("https://"):
            raise RuntimeError(f"vidIQ Bunty segment {index} has no valid HTTPS audio URL.")
        req = urllib.request.Request(audio_url, headers={"User-Agent": "FACTVERSE-AUTOPILOT/1.0"})
        with urllib.request.urlopen(req, timeout=45) as response:
            audio_bytes = response.read()
        path = directory / f"voice_scene_{index:02d}.mp3"
        path.write_bytes(audio_bytes)
        if path.stat().st_size < 1000:
            raise RuntimeError(f"vidIQ Bunty segment {index} is empty or incomplete.")
        paths.append(path)
    return paths


async def create_voice_segments(scenes,directory):
    """Use Edge Hindi neural TTS first, then a dependable Hindi gTTS fallback.

    Neither service is vidIQ's proprietary Bunty voice or a voice clone.
    """
    import os
    from gtts import gTTS

    directory.mkdir(parents=True,exist_ok=True)
    vidiq_key=os.environ.get("VIDIQ_API_KEY","").strip()
    if vidiq_key:
        try:
            bunty_paths=create_bunty_voice_segments(scenes,directory,vidiq_key)
            for path in bunty_paths:
                if not path.exists() or path.stat().st_size < 1000:
                    raise RuntimeError("Bunty audio segment failed local validation.")
            return "Hindi TTS delivery (vidIQ Bunty; official MCP; punchy Hindi creator voice)"
        except Exception as exc:
            print(f"vidIQ Bunty voice unavailable; using configured Hindi TTS fallback: {exc}")
            for path in directory.glob("voice_scene_*.mp3"):
                path.unlink(missing_ok=True)
    selected_voice=os.environ.get("FACTVERSE_TTS_VOICE","hi-IN-MadhurNeural")
    rate=os.environ.get("FACTVERSE_TTS_RATE","+8%")
    pitch=os.environ.get("FACTVERSE_TTS_PITCH","+2Hz")
    volume=os.environ.get("FACTVERSE_TTS_VOLUME","+5%")
    if selected_voice != "hi-IN-MadhurNeural":
        raise RuntimeError("Unsupported FACTVERSE_TTS_VOICE. Use hi-IN-MadhurNeural.")

    paths=[directory/f"voice_scene_{i:02d}.mp3" for i in range(1,len(scenes)+1)]
    edge_error=None
    try:
        import edge_tts
        for text,path in zip(scenes,paths):
            last_error=None
            for attempt in range(1,4):
                try:
                    await edge_tts.Communicate(text,selected_voice,rate=rate,pitch=pitch,volume=volume).save(str(path))
                    if not path.exists() or path.stat().st_size < 1000:
                        raise RuntimeError("Edge TTS returned an empty audio segment.")
                    break
                except Exception as exc:
                    last_error=exc
                    path.unlink(missing_ok=True)
                    if attempt<3: await asyncio.sleep(2*attempt)
            else:
                raise RuntimeError(f"Edge Hindi TTS unavailable: {last_error}")
        return f"Hindi TTS delivery (Edge neural {selected_voice}; brisk preset; not vidIQ Bunty)"
    except Exception as exc:
        edge_error=str(exc)
        # Remove partial Edge output so all scenes use one consistent fallback voice.
        for path in paths: path.unlink(missing_ok=True)

    google_error=None
    try:
        for text,path in zip(scenes,paths):
            last_error=None
            for attempt in range(1,4):
                try:
                    gTTS(text=text,lang="hi",slow=False).save(str(path))
                    if not path.exists() or path.stat().st_size < 1000:
                        raise RuntimeError("Google TTS returned an empty audio segment.")
                    break
                except Exception as exc:
                    last_error=exc
                    path.unlink(missing_ok=True)
                    if attempt<3: await asyncio.sleep(2*attempt)
            else:
                raise RuntimeError(f"Google Hindi TTS unavailable: {last_error}")
        return f"Hindi TTS fallback (Google gTTS; standard Hindi voice; not Bunty; Edge error: {edge_error[:180]})"
    except Exception as exc:
        google_error=str(exc)
        for path in paths: path.unlink(missing_ok=True)

    # Last-resort offline voice: keeps the daily render from depending on
    # either external TTS service being reachable. This is intentionally
    # labelled as a basic synthetic voice, never as Bunty or neural TTS.
    try:
        for text,path in zip(scenes,paths):
            wav=path.with_suffix(".wav")
            subprocess.run(
                ["espeak-ng","-v","hi","-s","160","-p","50","-a","170","-w",str(wav),text],
                check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True
            )
            if not wav.exists() or wav.stat().st_size < 1000:
                raise RuntimeError("eSpeak-NG produced an empty Hindi WAV segment.")
            subprocess.run(
                ["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(wav),
                 "-codec:a","libmp3lame","-q:a","4",str(path)],
                check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True
            )
            wav.unlink(missing_ok=True)
            if not path.exists() or path.stat().st_size < 1000:
                raise RuntimeError("eSpeak-NG MP3 conversion produced an empty segment.")
        return f"Hindi TTS emergency fallback (offline eSpeak-NG hi; basic synthetic voice; not Bunty; Edge error: {edge_error[:100]}; Google error: {google_error[:100]})"
    except Exception as exc:
        raise RuntimeError(
            f"All Hindi TTS providers failed. Edge: {edge_error}; Google gTTS: {google_error}; "
            f"offline eSpeak-NG: {exc}"
        ) from exc

def combine_audio_segments(paths,output):
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error"]
    for path in paths: cmd += ["-i",str(path)]
    labels="".join(f"[{i}:a]" for i in range(len(paths)))
    cmd += ["-filter_complex",f"{labels}concat=n={len(paths)}:v=0:a=1[aout]","-map","[aout]","-c:a","libmp3lame","-q:a","4",str(output)]
    run(cmd)

def create_ambient_music(duration, output):
    """Create a quiet, original ambient bed locally; no copyrighted music assets."""
    run([
        "ffmpeg","-y","-hide_banner","-loglevel","error",
        "-f","lavfi","-i",f"anoisesrc=color=pink:amplitude=0.018:sample_rate=44100:duration={duration:.3f}",
        "-af","lowpass=f=420,highpass=f=65,volume=0.22,afade=t=in:st=0:d=2,afade=t=out:st="+f"{max(0,duration-3):.3f}"+":d=3",
        "-ac","2","-c:a","aac","-b:a","96k",str(output)
    ])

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
    lines=wrap(d,fact["topic"],get_font(56,True),1120); yy=325-len(lines)*72//2
    for line in lines:
        d.text((70,yy),line,font=get_font(56,True),fill=(255,250,235,255),stroke_width=2,stroke_fill=(0,0,0,255)); yy+=72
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
    cmd += ["-i",str(audio)]
    n=len(scene_files)
    pieces=[f"[{i}:v]scale=1200:2134,crop=1080:1920,zoompan=z='min(zoom+0.0009,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,trim=duration={scene_durations[i]:.4f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.18,fade=t=out:st={max(0,scene_durations[i]-0.18):.4f}:d=0.18[v{i}]" for i in range(n)]
    fc=";".join(pieces)+";"+"".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vbase]"
    subtitle_path=(OUT/"captions.srt").as_posix()
    fc += ";[vbase]subtitles='"+subtitle_path+"':force_style='FontName=Noto Sans Devanagari,FontSize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=250'[vfinal]"
    output=OUT/"FACTVERSE_SHORT.mp4"
    music=OUT/"ambient_music.m4a"
    create_ambient_music(duration,music)
    cmd += ["-i",str(music)]
    fc+=f";[{n}:a]highpass=f=85,loudnorm=I=-16:TP=-1.5:LRA=10[voicebed];[{n+1}:a]volume=0.10[amb];[voicebed][amb]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[aout]"
    cmd += ["-filter_complex",fc,"-map","[vfinal]","-map","[aout]","-c:v","libx264","-preset","medium","-tune","stillimage","-threads","2","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",f"{duration:.3f}","-movflags","+faststart",str(output)]
    run(cmd)
    make_thumbnail(fact,scene_files[0],OUT/"THUMBNAIL.jpg")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height","-show_entries","format=duration","-of","json",str(output)],text=True))
    streams=probe.get("streams",[])
    video=next((x for x in streams if x.get("codec_type")=="video"),None)
    sound=next((x for x in streams if x.get("codec_type")=="audio"),None)
    vd=float(probe["format"]["duration"])
    if not video or not sound: raise RuntimeError("Quality check failed: MP4 must contain video and audio streams.")
    if (video.get("width"),video.get("height"))!=(1080,1920): raise RuntimeError("Quality check failed: expected 1080x1920 video.")
    if abs(vd-duration)>1.0: raise RuntimeError(f"Quality check failed: audio/video duration mismatch ({duration:.2f}s vs {vd:.2f}s).")
    if output.stat().st_size<250000: raise RuntimeError("Quality check failed: MP4 file is unexpectedly small.")
    if not credits_path.exists(): raise RuntimeError("Quality check failed: real-photo attribution file is missing.")
    credits=json.loads(credits_path.read_text(encoding="utf-8"))
    if len(credits)<photo_count: raise RuntimeError("Quality check failed: not every downloaded photograph has attribution metadata.")
    if not all(p.exists() and p.stat().st_size>10000 for p in scene_files):
        raise RuntimeError("Quality check failed: one or more scene image files are missing or too small.")
    return {"topic":fact["topic"],"audio_seconds":round(duration,2),"video_seconds":round(vd,2),"video_bytes":output.stat().st_size,"resolution":"1080x1920","source":fact["source"],"photo_scenes":photo_count,"illustrated_scenes":illustrated_count,"total_scenes":len(scene_files),"background_music":"original procedurally generated ambient bed mixed quietly under narration","visual_mode":"licensed Wikimedia Commons photographs where available; original vector illustrations fill missing scenes","quality_check":"PASS — audio/video streams, duration, resolution, scene assets and available photo attributions verified"}
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--mock-audio",action="store_true",help="Local render test only; uses synthetic audio, not Hindi TTS."); args=parser.parse_args()
    OUT.mkdir(exist_ok=True); facts=json.loads((ROOT/"data/facts.json").read_text(encoding="utf-8")); validate_facts(facts)
    cursor=ROOT/"data/cursor.txt"
    try: idx=int(cursor.read_text().strip())%len(facts)
    except (ValueError,OSError): idx=0
    fact=facts[idx]; scenes=fact["scenes"]; (OUT/"script.txt").write_text(" ".join(scenes),encoding="utf-8")
    metadata={"title":fact["topic"]+" | FACTVERSE #shorts","description":fact["topic"]+"\n\nSource: "+fact["source_name"]+" — "+fact["source"]+"\n\nFACTVERSE — Duniya Ke Ansune Raaz","hashtags":["#Facts","#Mystery","#HindiFacts","#Shorts"],"source":fact["source"]}
    (OUT/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    segment_dir=OUT/"voice_segments"; paths=[segment_dir/f"voice_scene_{i:02d}.mp3" for i in range(1,len(scenes)+1)]
    if args.mock_audio:
        segment_dir.mkdir(parents=True,exist_ok=True); weights=[max(1,len(s)) for s in scenes]; total=45.0
        for i,w in enumerate(weights): run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","lavfi","-i",f"sine=frequency={220+i*15}:sample_rate=44100:duration={total*w/sum(weights):.3f}","-q:a","5",str(paths[i])])
        voice="synthetic test audio — NOT Hindi TTS"
    else: voice=asyncio.run(create_voice_segments(scenes,segment_dir))
    if not args.mock_audio and not voice.startswith(("Hindi TTS delivery","Hindi TTS fallback","Hindi TTS emergency fallback")):
        raise RuntimeError("Voice quality gate failed: a real Hindi TTS provider is required.")
    durations=[probe_duration(p) for p in paths]; audio=OUT/"voice.mp3"; combine_audio_segments(paths,audio); duration=probe_duration(audio)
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
