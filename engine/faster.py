"""Quicker speech with the pitch and voice colour kept (Rubber Band, inside Blender).  blender -b -P faster.py -- in.wav out.wav 1.15 [in out speed ...]"""
import sys,aud
a=sys.argv[sys.argv.index("--")+1:]
for i in range(0,len(a),3):
    s=aud.Sound(a[i]); q=getattr(aud,"STRETCHER_QUALITY_HIGH",0); s.timeStretchPitchScale(1/float(a[i+2]),1.0,q,True).write(a[i+1],48000,1,aud.FORMAT_S24,aud.CONTAINER_WAV,aud.CODEC_PCM)
    print("wrote",a[i+1])
