"""Encode the gameplay walk or the five-camera character reel with its own ambient mix."""
import bpy, sys, math, wave
from pathlib import Path
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
import os
src=Path(__file__).resolve().parent
art=src.parent
take=Path(args[0]).resolve()
destination=Path(args[1]).resolve()
sound=art/'Explore'/'Assets'/'Sound'
files=sorted(take.glob('????.jpg'))
assert len(files) in (26*30,16*30),len(files)
secs=len(files)//30
album=secs==16
assert all(f.name==f'{i:04d}.jpg' for i,f in enumerate(files))
rate=32000
length=secs*rate
def clip(name):
    with wave.open(str(sound/(name+'.wav')),'rb') as f:
        assert f.getframerate()==rate
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,f.getnchannels())/32768
mix=np.zeros((length,2))
t=np.arange(length)/rate
def fade(x):return np.clip(x,0,1)
def layer(name,at,gain,pan=0,loop=False):
    y=clip(name);start=round(at*rate)
    if loop:y=np.tile(y,(math.ceil(length/len(y)),1))
    size=min(length-start,len(y))
    mix[start:start+size,:]+=y[:size]*np.array([1-pan*.46,1+pan*.46])*np.asarray(gain).reshape(-1,1)
outside=fade((t-7.88)*.21)*(1-fade((t-20.51)*1.24))
layer('Valley',0,.17+.18*outside,0,True)
layer('Cascade',0,.29+.182*outside,-.41,True)
layer('Swifts',0,.264,.63,True)
layer('Porcelain',0,.139+.216*outside,.55,True)
j=0
for line in (take/'footsteps.txt').read_text().strip().splitlines():
    frame,kind=line.split()
    layer(('Cedar' if kind=='wood' else 'Grate')+str(j%4),int(frame)/30,.316,.16*(-1)**j)
    j+=1
if not album:
    layer('Latch',18,.21)
    layer('Latch',21,.21)
mix*=np.minimum(fade(t*1.9),fade((secs-t)*1.4))[:,None]
mix*=min(2.3,.864/max(.0001,np.max(np.abs(mix))))
print('TRACK',len(mix),'frames, peak',np.abs(mix).max(),'rms',np.mean(mix*mix)**.5,flush=True)
wav=take/'field.wav'
with wave.open(str(wav),'wb') as f:
    f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.render.fps_base=1
sc.render.resolution_x=1920 if album else 1536;sc.render.resolution_y=1080 if album else 864;sc.render.resolution_percentage=100
seq=sc.sequence_editor_create()
group=seq.strips if hasattr(seq,'strips') else seq.sequences
strip=group.new_image('Cloudfall',str(files[0]),1,1)
for f in files[1:]:strip.elements.append(f.name)
strip.frame_final_duration=len(files)
track=group.new_sound('Foley',str(wav),2,1)
sc.frame_start=1;sc.frame_end=len(files)
sc.render.use_sequencer=True
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='FFMPEG'
v=sc.render.ffmpeg
v.format='MPEG4';v.codec='H264';v.constant_rate_factor='HIGH';v.ffmpeg_preset='GOOD'
v.audio_codec='AAC';v.audio_bitrate=192;v.audio_channels='STEREO';v.audio_mixrate=48000
sc.render.filepath=str(destination)
bpy.ops.render.render(animation=True)
print('ENCODED',str(destination),len(files),'frames')
