"""Cloudfall. Local mesh construction helpers. Z up, one unit = 1 metre."""
import bpy, math, random, sys, os, struct, json, time
import numpy as np
from pathlib import Path
from math import sin,cos,tan,pi,atan2,sqrt,exp,radians,floor,ceil
from mathutils import Vector, Matrix, Quaternion, Euler, noise
from contextlib import contextmanager
from functools import lru_cache
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
TAU=2*pi
R=random.random
pick=random.choice
uniform=random.uniform
def clamp(x,a=0,b=1):return max(a,min(b,x))
def mix(a,b,t):return a+(b-a)*t
def lerp(a,b,t):return V(a).lerp(V(b),t)
def norm(v):return V(v).normalized()
def pos(x,y,z):return V((x,y,z))
@lru_cache(None)
def hexrgb(h):
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def rgb(h):return hexrgb(h) if isinstance(h,str) else h
def tint(c,t):return tuple(clamp(k*t) for k in rgb(c))
def blend(a,b,t):return tuple(mix(k,l,t) for k,l in zip(rgb(a),rgb(b)))
def lin(c):return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in rgb(c))
def srgb(c):return tuple(clamp(12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055) for x in c)
def rot(x=0,y=0,z=0):return Euler(tuple(radians(q) for q in (x,y,z)),'XYZ').to_matrix()
def basis(x,y,z):return Matrix((x,y,z)).transposed()
I=Matrix.Identity(3)
M=I;O=V((0,0,0))
@contextmanager
def local(origin,orientation=I,scale=1):
    global M,O
    old=M,O
    O=O+M@V(origin);M=M@orientation*scale
    try:yield
    finally:M,O=old
def tr(a):return O+M@V(a)
parts={}
part='Cabin / Deck'
bounds=[]
def group(name):
    global part
    part=name
def collider(p,d,ang=0,kind='wall'):
    yaw=atan2(M[1][0],M[0][0])*180/pi+ang
    bounds.append(dict(center=list(tr(p)),size=list(V(d)*M.col[0].length),yaw=yaw,kind=kind))
def piece(points,polys,c,mat='paint',smooth=False,colors=None):
    if len(points)<3:return
    key=(part,mat)
    if key not in parts:parts[key]=[[],[],[],[]]
    v,f,col,sm=parts[key];i=len(v)
    for q in points:v.append(tuple(tr(q)))
    for face in polys:f.append(tuple([k+i for k in face]))
    if colors is not None:col.extend(rgb(a) for a in colors)
    else:col.extend([rgb(c)]*len(points))
    sm.extend([smooth]*len(polys))
def poly(points,c,mat='paint',double=False):
    f=[tuple(range(len(points)))]
    if double:f+=[f[0][::-1]]
    piece(points,f,c,mat)
def rings(rows,c,mat='paint',smooth=False,cap=True,colors=None,invert=False):
    n=len(rows[0]);f=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            f.append((a,b,b+n,a+n))
    if cap:
        f.append(tuple(reversed(range(n))))
        f.append(tuple(range(len(rows)*n-n,len(rows)*n)))
    if invert:f=[t[::-1] for t in f]
    piece([q for row in rows for q in row],f,c,mat,smooth,colors)
@lru_cache(160)
def circle(n):return [(cos(i*TAU/n),sin(i*TAU/n)) for i in range(n)]
def axes(direction):
    a=norm(direction)
    u=(X if abs(a.x)<.9 else Y)
    u=(u-a*u.dot(a)).normalized()
    return u,a.cross(u)
def rounded(w,h,r,n=4):
    x=w/2;y=h/2;r=max(min(x,y)*.0001,min(x*.999,y*.999,r))
    return [(u*(x-r)+r*cos((s+j/n)*pi/2),v*(y-r)+r*sin((s+j/n)*pi/2)) for s,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]
def box(p,d,c,bev=.0,mat='paint',orient=I,radius=0,n=2):
    w,h,t=d;b=min(bev,w*.48,h*.48,t*.48)
    if b<=0 and not radius:
        rows=[[(u*w/2,v*h/2,z*t/2) for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))] for z in (-1,1)]
    else:
        r=max(radius,b)
        profile=[(-t/2,b*.97),(-t/2+b,0),(t/2-b,0),(t/2,b*.97)] if b else [(-t/2,0),(t/2,0)]
        rows=[[(u,v,z) for u,v in rounded(w-2*f,h-2*f,r-f,n)] for z,f in profile]
    with local(p,orient):rings(rows,c,mat)
def panel(p,w,h,t,c,b=.005,mat='paint',a=0,r=0):
    box(p,(w,h,t),c,b,mat,rot(90,0,a),r)
def beam(a,b,w,h,c,bev=0,mat='paint',along=None):
    a,b=V(a),V(b);v=(b-a).normalized()
    if not v.length:return
    side=v.cross(Z if abs(v.z)<.99 else Y).normalized() if along is None else norm(along)
    box((a+b)*.5,(w,h,(b-a).length),c,bev,mat,basis(side,v.cross(side),v))
def rod(a,b,r,c,mat='paint',r2=None,n=12,smooth=True):
    a,b=V(a),V(b)
    if (b-a).length<1e-7:return
    u,v=axes(b-a)
    rows=[[p+(u*x+v*y)*w for x,y in circle(n)] for p,w in ((a,r),(b,r2 if r2!=None else r))]
    rings(rows,c,mat,smooth)
def disc(p,r,h,c,mat='paint',n=16,axis=Z):
    a=norm(axis)*h/2;rod(V(p)-a,V(p)+a,r,c,mat,n=n)
def lathe(p,profile,c,mat='paint',n=20,smooth=True,axis=Z,cap=True):
    u,v=axes(axis);a=norm(axis)
    rings([[V(p)+a*z+(u*x+v*y)*r for x,y in circle(n)] for z,r in profile],c,mat,smooth,cap)
def oval(p,d,c,mat='paint',orient=I,n=14,m=9,smooth=True):
    a,b,h=d
    rows=[]
    for j in range(m+1):
        t=(j/m-.5)*(pi-.004)
        rows.append([(a*x*cos(t),b*y*cos(t),h*sin(t)) for x,y in circle(n)])
    with local(p,orient):rings(rows,c,mat,smooth)
def spline(points,steps=3):
    if steps==1:return [V(q) for q in points]
    pts=[V(q) for q in points]
    P=[pts[0]]+pts+[pts[-1]]
    out=[]
    for i in range(len(pts)-1):
        a,b,c,d=P[i:i+4]
        for j in range(steps):
            t=j/steps
            out.append(b+((c-a)+(2*a-5*b+4*c-d+(-a+3*b-3*c+d)*t)*t)*(.5*t))
    return out+[pts[-1]]
def tube(pts,rad,c,mat='paint',n=9,steps=3,squish=1,guide=None,smooth=True):
    q=spline(pts,steps)
    if isinstance(rad,(int,float)):rad=[rad]*len(pts)
    rows=[];u=guide
    for i,p in enumerate(q):
        j=min(i//steps,len(rad)-2)
        r=mix(rad[j],rad[j+1],i/steps-j)
        t=(q[min(i+1,len(q)-1)]-q[max(0,i-1)]).normalized()
        if u is None or abs(u.dot(t))>.998:u=axes(t)[0]
        u=(u-t*u.dot(t)).normalized();v=t.cross(u)
        rows.append([p+r*(x*u+squish*y*v) for x,y in circle(n)])
    rings(rows,c,mat,smooth)
def hoop(p,r,th,c,mat='paint',axis=Z,n=28,scale=1):
    u,v=axes(axis)
    tube([V(p)+r*(x*u+scale*y*v) for x,y in circle(n)+[(1,0)]],th,c,mat,n=7,steps=1,guide=norm(axis))
def slab(poly2,z,h,c,mat='paint'):
    rings([[(x,y,w) for x,y in poly2] for w in (z-h,z)],c,mat)
def soft(p,d,c,r=.08,b=.03,mat='fabric',orient=I):
    w,h,t=d
    b=min(b,t*.48,h*.4,w*.4)
    f=[(-.50,.98),(-.46,.55),(-.32,.18),(-.1,.01),(.17,0),(.35,.19),(.462,.65),(.5,1.2)]
    rows=[[(x,y,t*z) for x,y in rounded(w-2*b*sc,h-2*b*sc,max(.002,r-b*sc),6)] for z,sc in f]
    with local(p,orient):rings(rows,c,mat,True)
def cord_rect(p,d,r,th,c,mat='fabric',orient=I):
    a=rounded(*d,r,6)
    with local(p,orient):tube([(x,y,0) for x,y in a+[a[0]]],th,c,mat,n=6,steps=1,guide=Z)

ink='222739';rubber='2b3245';flint='3c4862';iron='59677d';steel='97a5b7';pale='c8cfd3';bone='f4e9d8';brass='c4915f';cyan='7ce9e0';orange='dd7950';rust='955243';gold='ffd79a'
CAM=(41,22,7.32,44,.88,-.23,1.01,7)
def getcam(cam):
    yaw,pitch,D,fov,tx,ty,tz,roll=cam
    y,p,r=map(radians,(yaw,pitch,roll))
    f=V((sin(y)*cos(p),cos(y)*cos(p),-sin(p)))
    u=V((cos(y),-sin(y),0));v=u.cross(f)
    return V((tx,ty,tz))-f*D,f,u*cos(r)+v*sin(r),v*cos(r)-u*sin(r),fov
