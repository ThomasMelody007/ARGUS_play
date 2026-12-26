"""Original geometric football: truncated icosahedron panels projected onto a sphere."""
from functools import lru_cache
import numpy as np
from argus_play.mesh3d import Mesh

@lru_cache(maxsize=1)
def football_panels():
    g=(1+5**.5)/2
    verts=[]
    for a in (-1,1):
        for b in (-g,g):verts.extend([(0,a,b),(a,b,0),(b,0,a)])
    v=np.array(verts,dtype=float)
    distances=np.linalg.norm(v[:,None,:]-v[None,:,:],axis=2)
    edge=np.min(distances[distances>1e-6])
    adjacent=distances<edge+1e-5
    np.fill_diagonal(adjacent,False)
    faces=[]
    for i in range(12):
        for j in range(i+1,12):
            for k in range(j+1,12):
                if adjacent[i,j] and adjacent[i,k] and adjacent[j,k]:faces.append((i,j,k))
    def trunc(i,j):return (2*v[i]+v[j])/3
    def ordered(points,center):
        n=center/np.linalg.norm(center);ref=points[0]-center;ref/=np.linalg.norm(ref)
        other=np.cross(n,ref)
        return sorted(points,key=lambda p:np.arctan2(np.dot(p-center,other),np.dot(p-center,ref)))
    def surface(polygons):
        rows=[]
        for points in polygons:
            center=np.mean(points,axis=0)
            points=ordered(points,center)
            # Tiny gaps expose the underlying dark seam sphere.
            points=[center+(p-center)*.98 for p in points]
            def vert(p):
                n=p/np.linalg.norm(p)
                return (*(.505*n),*n)
            for i in range(len(points)):
                a,b=points[i],points[(i+1)%len(points)]
                # Four subdivisions per panel keep the sphere rounded.
                for j in range(4):
                    for k in range(4-j):
                        p=center+(a-center)*j/4+(b-center)*k/4
                        q=p+(a-center)/4;r=p+(b-center)/4
                        rows.extend((vert(p),vert(q),vert(r)))
                        if j+k<3:
                            s=q+(b-center)/4
                            rows.extend((vert(q),vert(s),vert(r)))
        return Mesh(np.asarray(rows,dtype="f4"))
    pentagons=[[trunc(i,j) for j in range(12) if adjacent[i,j]] for i in range(12)]
    hexagons=[[trunc(i,j),trunc(j,i),trunc(j,k),trunc(k,j),trunc(k,i),trunc(i,k)] for i,j,k in faces]
    assert len(pentagons)==12 and len(hexagons)==20
    return surface(pentagons),surface(hexagons)
