"""join.py A.mp4 CUT B.mp4 OUT.mp4 : two films as one Short. The first stops where its closing card would start and melts into the second."""
import subprocess,sys
a,cut,b,out=sys.argv[1:]; cut=float(cut)+.1; x=.3
subprocess.run(["ffmpeg","-y","-v","error","-i",a,"-i",b,"-filter_complex",f"[0:v]trim=0:{cut},setpts=PTS-STARTPTS,fps=24,settb=1/24[v0];[1:v]setpts=PTS-STARTPTS,fps=24,settb=1/24[v1];[v0][v1]xfade=transition=fade:duration={x}:offset={cut-x}[v];[0:a]atrim=0:{cut},asetpts=PTS-STARTPTS[a0];[1:a]asetpts=PTS-STARTPTS[a1];[a0][a1]acrossfade=d={x}:c1=tri:c2=tri[a]","-map","[v]","-map","[a]","-c:v","libx264","-preset","slow","-crf","18","-maxrate","10M","-bufsize","20M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",out],check=True)
