"""qa.py VIDEO SHEET.jpg: automatic checks on a finished video. Prints JSON; exit 1 if anything fails."""
import json,re,subprocess,sys
def check(v,sheet=None):
    run=lambda *a: subprocess.run(a,capture_output=True,text=True)
    bad=[]; r={}
    try:
        p=json.loads(run("ffprobe","-v","error","-show_streams","-show_format","-of","json",v).stdout)
        V=next(s for s in p["streams"] if s["codec_type"]=="video"); r["secs"]=round(float(p["format"]["duration"]),1); r["mb"]=round(int(p["format"]["size"])/1e6,1)
    except Exception as e: return {"ok":False,"problems":[f"unreadable file: {type(e).__name__}"]}
    if (V["width"],V["height"])!=(1080,1920): bad.append(f"size is {V['width']}x{V['height']}")
    if not 28<=r["secs"]<=59.5: bad.append(f"length {r['secs']} s, want 28 to 59.5")
    if not any(s["codec_type"]=="audio" for s in p["streams"]): bad.append("no sound track")
    e=run("ffmpeg","-hide_banner","-i",v,"-vf","scale=270:-1,blackdetect=d=1:pix_th=0.06,freezedetect=n=-60dB:d=2","-af","volumedetect","-f","null","-").stderr
    m=re.search(r"mean_volume: (-?[\d.]+)",e); r["db"]=float(m[1]) if m else None
    if r["db"] is not None and not -21<=r["db"]<=-9: bad.append(f"loudness {r['db']} dB")
    dark=max([float(x) for x in re.findall(r"black_duration:([\d.]+)",e)]+[0]); still=max([float(x) for x in re.findall(r"freeze_duration: ([\d.]+)",e)]+[0])
    if dark>6: bad.append(f"black for {dark:.1f} s")
    if still>6: bad.append(f"picture frozen for {still:.1f} s")
    if "Error" in e or "corrupt" in e: bad.append("damaged frames")
    if sheet and not bad: run("ffmpeg","-v","error","-y","-i",v,"-vf",f"fps=12/{r['secs']},scale=200:-1,tile=12x1","-frames:v","1",sheet)
    return {"ok":not bad,**r,**({"problems":bad} if bad else {})}
if __name__=="__main__":
    r=check(*sys.argv[1:3]); print(json.dumps(r)); sys.exit(not r["ok"])
