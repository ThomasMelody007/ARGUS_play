"""Reusable original 3-D meshes; positions and unit normals in world space."""
from dataclasses import dataclass
from functools import lru_cache
import math
import numpy as np

@dataclass(frozen=True)
class Mesh:
    vertices: np.ndarray  # triangle-list xyz, normal xyz

def _mesh(rows):
    a=np.asarray(rows,dtype="f4").reshape(-1,6)
    a.setflags(write=False)
    return Mesh(a)

@lru_cache(maxsize=1)
def box():
    rows=[]
    for axis in range(3):
        for sign in (-1,1):
            n=np.zeros(3);n[axis]=sign
            u=np.zeros(3);u[(axis+1)%3]=.5
            v=np.zeros(3);v[(axis+2)%3]=.5
            c=n*.5
            points=[c-u-v,c+u-v,c+u+v,c-u+v]
            order=(0,1,2,0,2,3) if sign==1 else (0,2,1,0,3,2)
            rows.extend((*points[i],*n) for i in order)
    return _mesh(rows)

@lru_cache(maxsize=64)
def lathe(profile,segments=24):
    """Revolve (height,radius) around Y; profile includes caps where appropriate."""
    rows=[]
    for j in range(len(profile)-1):
        h0,r0=profile[j];h1,r1=profile[j+1]
        dh=h1-h0;dr=r1-r0
        length=max(1e-8,math.hypot(dh,dr))
        def at(h,r,i):
            a=2*math.pi*i/segments
            c,s=math.cos(a),math.sin(a)
            return (r*c,h,r*s,dh*c/length,-dr/length,dh*s/length)
        for i in range(segments):
            a,b=at(h0,r0,i),at(h0,r0,i+1)
            c,d=at(h1,r1,i+1),at(h1,r1,i)
            rows.extend((a,c,b,a,d,c))
    return _mesh(rows)

@lru_cache(maxsize=12)
def sphere(segments=24,rings=16):
    rows=[]
    def at(i,j):
        t=math.pi*j/rings;a=2*math.pi*i/segments
        x,y,z=math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a)
        return (x*.5,y*.5,z*.5,x,y,z)
    for j in range(rings):
        for i in range(segments):
            a,b,c,d=at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)
            rows.extend((a,b,c,a,c,d))
    return _mesh(rows)

@lru_cache(maxsize=1)
def cylinder():
    return lathe(((-.5,0),(-.5,.5),(.5,.5),(.5,0)),20)

@lru_cache(maxsize=12)
def torus(radius=.45,tube=.05,segments=32,sides=8):
    rows=[]
    def at(i,j):
        a=2*math.pi*i/segments;b=2*math.pi*j/sides
        c,s=math.cos(a),math.sin(a);cb,sb=math.cos(b),math.sin(b)
        return ((radius+tube*cb)*c,tube*sb,(radius+tube*cb)*s,cb*c,sb,cb*s)
    for i in range(segments):
        for j in range(sides):
            a,b,c,d=at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)
            rows.extend((a,b,c,a,c,d))
    return _mesh(rows)

def rotation(rx=0.,ry=0.,rz=0.):
    cx,sx=math.cos(rx),math.sin(rx);cy,sy=math.cos(ry),math.sin(ry);cz,sz=math.cos(rz),math.sin(rz)
    return np.array(((cz,-sz,0),(sz,cz,0),(0,0,1)))@np.array(((cy,0,sy),(0,1,0),(-sy,0,cy)))@np.array(((1,0,0),(0,cx,-sx),(0,sx,cx)))

def transformed(mesh,position,scale=(1,1,1),angles=(0,0,0)):
    v=mesh.vertices
    r=rotation(*angles)
    scale=np.asarray(scale,dtype="f4")
    if np.any(scale<=0):raise ValueError("Mesh scale must be positive")
    coords=(v[:,:3]*scale)@r.T+position
    normals=(v[:,3:]/scale)@r.T
    normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
    return np.ascontiguousarray(np.column_stack((coords,normals)),dtype="f4")

def beam(a,b,radius=.035):
    """Return transform for a cylinder between two world-space points."""
    a,b=np.asarray(a),np.asarray(b);v=b-a
    length=float(np.linalg.norm(v))
    if length<1e-8:raise ValueError("Zero length beam")
    direction=v/length
    y=np.array((0.,1.,0.))
    # Build an orthonormal basis, with cylinder's Y along the segment.
    ref=np.array((0.,0.,1.)) if abs(direction[2])<.9 else np.array((1.,0.,0.))
    right=np.cross(direction,ref);right/=np.linalg.norm(right)
    forward=np.cross(right,direction)
    r=np.column_stack((right,direction,forward))
    vertices=cylinder().vertices
    coords=(vertices[:,:3]*np.array((radius*2,length,radius*2)))@r.T+(a+b)/2
    normals=(vertices[:,3:]/np.array((radius*2,length,radius*2)))@r.T
    normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
    return np.ascontiguousarray(np.column_stack((coords,normals)),dtype="f4")

def look_at(eye,target,up=(0,1,0)):
    eye=np.array(eye,dtype="f4");f=np.asarray(target,dtype="f4")-eye;f/=np.linalg.norm(f)
    r=np.cross(f,up);r/=np.linalg.norm(r);u=np.cross(r,f)
    m=np.eye(4,dtype="f4");m[:3,:3]=np.vstack((r,u,-f));m[:3,3]=-m[:3,:3]@eye
    return m

def perspective(fov,aspect,near=.08,far=180.):
    f=1/math.tan(math.radians(fov)/2)
    return np.array(((f/aspect,0,0,0),(0,f,0,0),(0,0,(far+near)/(near-far),2*far*near/(near-far)),(0,0,-1,0)),dtype="f4")

def orthographic(left,right,bottom,top,near,far):
    return np.array(((2/(right-left),0,0,-(right+left)/(right-left)),(0,2/(top-bottom),0,-(top+bottom)/(top-bottom)),(0,0,-2/(far-near),-(far+near)/(far-near)),(0,0,0,1)),dtype="f4")
