"""Original, world-space sports venues with shared materials and mesh geometry."""
from dataclasses import dataclass,field
from functools import lru_cache
from math import pi,sin,cos
from random import Random
import numpy as np
from argus_play.mesh3d import box,sphere,cylinder,torus,lathe,transformed,beam,Mesh
from argus_play.ballistics import PINS,knocked_pins
from argus_play.arena import SPORTS

@dataclass(frozen=True)
class Material:
    color: tuple
    pattern: int=0 # 1 grass, 2 wood, 3 aggregate, 4 metal, 5 rubber, 6 foliage
    roughness: float=.65

def mat(r,g,b,pattern=0,roughness=.65):return Material((r/255,g/255,b/255),pattern,roughness)
WHITE=mat(235,239,231,0,.45); STEEL=mat(134,151,158,4,.28); DARK=mat(32,43,48,5)
GRASS=mat(65,118,55,1); DEEP_GRASS=mat(41,91,46,1); WOOD=mat(181,138,88,2,.25)
CONCRETE=mat(120,131,136,3); BLUE=mat(30,83,114,3); NET=mat(202,211,207,0,.9)
RED=mat(168,42,36,0,.45); GOLD=mat(232,173,50); BLACK=mat(25,29,31,5)
LEAVES=(mat(38,88,43,6),mat(50,106,49,6),mat(73,123,52,6)); BARK=mat(91,65,44,2)
FENCE=mat(54,73,79,4); LIGHT=mat(245,245,224,8,.2)
PIN=lathe(((0,0),(0,.075),(.045,.092),(.12,.103),(.23,.087),(.31,.045),(.39,.034),(.45,.053),(.49,.047),(.51,0)),24)
PIN_BAND=lathe(((.335,.046),(.355,.044)),24)
DART=lathe(((-.5,0),(-.45,.035),(.20,.035),(.3,.085),(.38,.085),(.5,0)),16)

class Builder:
    def __init__(self):self.parts={}
    def add(self,mesh,position,scale,material,angles=(0,0,0)):
        self.parts.setdefault(material,[]).append(transformed(mesh,position,scale,angles))
    def cube(self,p,s,m,angles=(0,0,0)):self.add(box(),p,s,m,angles)
    def ball(self,p,s,m):self.add(sphere(),p,s,m)
    def cyl(self,p,s,m,angles=(0,0,0)):self.add(cylinder(),p,s,m,angles)
    def ring(self,p,s,m,angles=(0,0,0)):self.add(torus(),p,s,m,angles)
    def line(self,a,b,r,m):self.parts.setdefault(m,[]).append(beam(a,b,r))
    def batches(self):return {m:np.concatenate(v) for m,v in self.parts.items()}

@dataclass
class Scene:
    sport: str
    width: float
    length: float
    indoor: bool
    eye: tuple
    focus: tuple
    fov: float
    geometry: dict
    target_depth: float=.88
    target_height: float=.05

def floor(b,w,l,material,y=-.1):
    b.cube((0,y,-l/2),(w,.18,l),material)
def stripe(b,x,z,w,l,material=WHITE,y=.008):
    b.cube((x,y,z),(w,.016,l),material)
@lru_cache(maxsize=4)
def foliage_mesh(seed):
    v=sphere(18,12).vertices.copy()
    n=v[:,3:]
    # Deform the canopy without discontinuities at the UV seam.
    radial=1+.10*np.sin(n[:,0]*13+seed)*np.cos(n[:,1]*11)*np.sin(n[:,2]*8+seed)
    v[:,:3]*=radial[:,None]
    return Mesh(v)

def trees(b,positions):
    rng=Random(24)
    for x,z in positions:
        h=rng.uniform(2.8,5.4)
        b.cyl((x,h*.38,z),(.32,h*.76,.32),BARK)
        for j in range(5):
            a=j*2.4+rng.uniform(-.35,.35)
            dx,dz=cos(a)*h*.19,sin(a)*h*.19
            y=h*rng.uniform(.57,.85)
            b.line((x,h*.40,z),(x+dx,y,z+dz),.075,BARK)
            sc=h*rng.uniform(.33,.45)
            b.add(foliage_mesh(j%4),(x+dx,y,z+dz),(sc*1.4,sc*1.25,sc*1.4),rng.choice(LEAVES))
        b.add(foliage_mesh(2),(x,h*.94,z),(h*.53,h*.54,h*.53),LEAVES[1])
def hall(b,w,l,height=6):
    floor(b,w+12,l+15,mat(46,55,62,3),-.23)
    b.cube((0,height/2,-l-4),(w+12,height,.4),mat(42,59,67,3))
    b.cube((0,height+.12,-l/2),(w+12,.20,l+13),mat(55,66,74,9))
    # Acoustic wall panels, base trim and warm architectural details.
    for i in range(9):
        xx=(i-4)*(w+10)/9
        b.cube((xx,height*.64,-l-3.77),((w+10)/10,height*.46,.13),mat(49+i%2*6,66+i%2*5,73+i%2*4,3))
    b.cube((0,.20,-l-3.74),(w+11,.16,.10),mat(92,113,119,4))
    for side in (-1,1):
        b.cube((side*(w/2+5),height/2,-l/2),( .35,height,l+13),mat(54,67,74,3))
        b.cube((side*(w/2+4.78),height*.42,-l/2),(.09,.12,l+12),mat(117,126,119,4))
        for i in range(5):
            z=3-i*(l+5)/4
            b.cube((side*(w/2+4.8),height/2,z),(.28,height,.32),STEEL)
    # Ceiling trusses and strip lights are actual overhead geometry.
    for i in range(5):
        z=2-i*(l+3)/4
        b.cube((0,height-.15,z),(w+10,.22,.25),STEEL)
        for x in (-w*.32,w*.32):
            b.cube((x,height-.31,z),(max(1,w*.25),.1,.22),LIGHT)
def bleachers(b,w,l,side=1):
    for i in range(4):
        x=side*(w/2+1.25+i*.68)
        b.cube((x,.24+i*.37,-l*.50),(.65,.48+i*.74,l*.85),CONCRETE)
        for j in range(13):
            z=-l*.11-j*l*.065
            b.cube((x,.53+i*.74,z),(.48,.13,.45),mat(40,73,92,5))
            b.cube((x+side*.18,.68+i*.74,z),(.11,.25,.45),mat(40,73,92,5))
def net(b,w,z,height,bottom=.01,depth=0):
    # Thin individual mesh strands so background remains visible through net.
    for i in range(25):
        x=-w/2+w*i/24
        b.line((x,bottom,z+depth),(x,height,z),.009,NET)
    for i in range(1,9):
        y=bottom+(height-bottom)*i/9
        zz=z+depth*(1-i/9)
        b.line((-w/2,y,zz),(w/2,y,zz),.009,NET)
    for x in (-w/2,w/2):
        b.line((x,bottom,z),(x,height,z),.045,STEEL)
    b.line((-w/2,height,z),(w/2,height,z),.022,WHITE)

def outdoor(b,w,l):
    floor(b,w+65,l+60,DEEP_GRASS,-.28)
    trees(b,[(s*(w/2+3+i%2*3),-5-i*l/7) for s in (-1,1) for i in range(6)]+[(x,-l-7) for x in range(-int(w),int(w)+1,5)])
    for i in range(5):
        b.ball(((i-2)*17,-1.7,-l-23),(23,9,18),mat(53+i*3,97+i*2,66,6))

def bowl_scene():
    b=Builder();w,l=2.15,19.;hall(b,8,l,4.7)
    for side in (-1,0,1):
        x=side*3.0
        b.cube((x,-.07,-l/2),(w,.14,l),WOOD)
        for s in (-1,1):
            b.cube((x+s*(w/2+.14),-.09,-l/2),(.26,.14,l),DARK)
            b.cube((x+s*(w/2+.30),.02,-l/2),(.06,.1,l),STEEL)
        stripe(b,x,-.10,w,.075,BLACK)
        for i in range(7):
            xx=x+(i-3)*.22
            b.cube((xx,.012,-3.4-abs(i-3)*.13),(.042,.014,.21),mat(103,70,40))
        b.cube((x,.27,-l-.38),(w+.36,.54,.55),BLACK)
        b.cube((x,1.12,-l-.55),(w+.6,.90,.34),mat(28,36,44,3))
        b.cube((x,1.57,-l-.34),(w+.60,.065,.08),LIGHT)
        if side:
            for a,d in PINS:b.add(PIN,(x+(a-.5)*w,0,-l*(.95+(d-.95)*.5)),(1,1,1),WHITE)
    b.cube((0,-.08,1.45),(8,.15,3.0),WOOD)
    return Scene("bowling",w,l,True,(0,1.55,3.8),(0,.34,-10),47,b.batches(),.95,.105)

def turf_patch(b,x,z,rx,rz,material,height=.018,seed=0):
    rows=[];n=48
    def p(i):
        a=2*pi*i/n
        irregular=1+.08*sin(a*3+seed)+.035*cos(a*5-seed)
        return (x+rx*cos(a)*irregular,height,z+rz*sin(a)*irregular,0,1,0)
    for i in range(n):rows.extend(((x,height,z,0,1,0),p(i),p(i+1)))
    b.parts.setdefault(material,[]).append(np.asarray(rows,dtype="f4"))

def golf_scene():
    b=Builder();w,l=24.,48.;outdoor(b,w,l)
    floor(b,w+5,l,DEEP_GRASS)
    # Mown fairway curves and narrows naturally towards the green.
    rows=[]
    def edges(i):
        t=i/48
        z=-l*t
        mid=1.8*sin(t*pi*1.45)
        half=5.5+5.0*sin(t*pi)+1.8*t
        return (mid-half,.012,z,0,1,0),(mid+half,.012,z,0,1,0)
    for i in range(48):
        a,c=edges(i);d,e=edges(i+1)
        rows.extend((a,c,e,a,e,d))
    b.parts.setdefault(GRASS,[]).append(np.asarray(rows,dtype="f4"))
    turf_patch(b,0,-l*.85,7.4,6.0,mat(83,142,64,1),.021,1)
    for i,(x,z,sx,sz) in enumerate(((-8,-32,3.3,4.1),(8,-39,3.8,3.1),(-6,-16,2.2,2.9))):
        turf_patch(b,x,z,sx*1.14,sz*1.12,mat(125,127,76,1),.022,i)
        turf_patch(b,x,z,sx,sz,mat(211,190,141,3),.025,i)
    for side in (-1,1):
        for i in range(4):b.ball((side*(w*.60+2+i%2),-.65,-8-i*12),(7,2.2,10),DEEP_GRASS)
    b.cube((0,.03,-.6),(3,.035,2.2),mat(71,133,53,1))
    for x in (-.9,.9):b.cube((x,.09,-.3),(.24,.12,.24),BLUE)
    return Scene("golf",w,l,False,(0,2.7,5.5),(0,1,-23),49,b.batches(),.85,.07)

def fence(b,w,z,height=2.8):
    for i in range(9):
        x=-w/2+w*i/8
        b.line((x,0,z),(x,height,z),.045,FENCE)
    for j in range(13):
        y=.12+j*(height-.12)/12
        b.line((-w/2,y,z),(w/2,y,z),.010,FENCE)
    for i in range(int(w*5)+1):
        x=-w/2+i*.20
        b.line((x,.12,z),(x,height,z),.008,FENCE)

def court_scene(sport):
    b=Builder()
    if sport=="table tennis":
        w,l=4.0,7.0;hall(b,9,11,5.5)
        b.cube((0,.76,-l/2),(w,.10,l),mat(26,80,124,3))
        for x in (-1.6,1.6):
            for z in (-1.2,-5.8):b.cube((x,.37,z),(.12,.74,.12),STEEL)
        for x in (-w/2+.06,w/2-.06):stripe(b,x,-l/2,.045,l,WHITE,.82)
        stripe(b,0,-l/2,.04,l,WHITE,.82)
        for z in (-.08,-l+.08):stripe(b,0,z,w,.045,WHITE,.82)
        net(b,w+.10,-l/2,1.16,.82)
        return Scene(sport,w,l,True,(0,2.2,3.8),(0,1,-3.7),47,b.batches(),.90,.86)
    w,l=(9.5,18.) if sport=="tennis" else (7.,14.)
    indoor=sport=="badminton"
    if indoor:hall(b,w,l)
    else:
        outdoor(b,w,l)
        fence(b,w+3,-l-1.6,3.0)
    floor(b,w+2,l+3,mat(50,108,91,3))
    floor(b,w,l,mat(42,88,123,3) if sport=="tennis" else mat(38,118,91,3),-.075)
    for x in (-w/2+.10,w/2-.10,-w*.38,w*.38):stripe(b,x,-l/2,.065,l)
    for z in (-.12,-l+.12,-l*.26,-l*.74,-l*.5):stripe(b,0,z,w,.065)
    stripe(b,0,-l/2,.06,l*.48)
    net(b,w+.16,-l/2,1.02 if sport=="tennis" else 1.55)
    bleachers(b,w,l)
    return Scene(sport,w,l,indoor,(0,2.8,4.1),(0,.55,-l*.53),48,b.batches(),.91,.06)

def football_scene():
    b=Builder();w,l=14.,23.;outdoor(b,w,l)
    floor(b,w,l,GRASS)
    for x in (-w/2+.1,w/2-.1):stripe(b,x,-l/2,.08,l)
    for z in (-.1,-l+.1,-l+5):stripe(b,0,z,w,.08)
    stripe(b,0,-l*.5,.08,l*.03)
    b.ring((0,.012,-l*.5),(5,.11,5),WHITE)
    gw,gh=7.0,2.45;z=-l*.91
    for x in (-gw/2,gw/2):
        b.line((x,0,z),(x,gh,z),.075,WHITE)
        b.line((x,gh,z),(x,0,z-2.0),.04,WHITE)
        for j in range(8):
            h=gh*j/8
            b.line((x,h,z),(x,h,z-2*(1-h/gh)),.011,NET)
    b.line((-gw/2,gh,z),(gw/2,gh,z),.075,WHITE)
    net(b,gw,z-2,gh,0,-.01)
    for j in range(19):
        x=-gw/2+j*gw/18
        b.line((x,gh,z),(x,gh,z-2),.009,NET)
    bleachers(b,w,l);bleachers(b,w,l,-1)
    return Scene("football",w,l,False,(0,3.05,5.1),(0,.7,-l*.58),49,b.batches(),.91,.18)

def basketball_scene():
    b=Builder();w,l=12.,20.;hall(b,w,l,8)
    floor(b,w,l,WOOD)
    for x in (-w/2+.10,w/2-.10):stripe(b,x,-l/2,.07,l)
    for z in (-.12,-l+.12,-l*.52):stripe(b,0,z,w,.07)
    b.ring((0,.016,-l*.52),(4,.12,4),WHITE)
    stripe(b,0,-l*.79,4.2,.07)
    for x in (-2.1,2.1):stripe(b,x,-l*.89,.07,l*.20)
    b.cyl((0,1.76,-l*.98),(.23,3.5,.23),STEEL)
    b.line((0,3.5,-l*.98),(0,3.5,-l*.90),.10,STEEL)
    b.cube((0,3.40,-l*.89),(2.1,1.2,.09),WHITE)
    b.cube((0,3.33,-l*.89+.06),(.79,.55,.02),RED)
    b.cube((0,3.33,-l*.89+.075),(.64,.41,.018),WHITE)
    z=-l*.86
    b.ring((0,3.05,z),(.59,.59,.59),RED)
    for i in range(12):
        a=i*pi/6
        b.line((.27*cos(a),3.05,z+.27*sin(a)),(.17*cos(a+.25),2.61,z+.17*sin(a+.25)),.012,NET)
    b.ring((0,2.61,z),(.38,.09,.38),NET)
    bleachers(b,w,l);bleachers(b,w,l,-1)
    return Scene("basketball",w,l,True,(0,2.8,4.3),(0,1.75,-l*.58),50,b.batches(),.86,2.67)

def target_scene(sport):
    b=Builder()
    if sport=="darts":
        w,l=4.5,4.0;hall(b,w,l,3.6)
        floor(b,w,l,mat(95,67,46,2));stripe(b,0,-.3,w,.05,WHITE)
        b.cube((0,1.7,-l+.2),(3.4,3.4,.14),mat(54,45,40,2))
        return Scene(sport,w,l,True,(0,1.70,1.8),(0,1.58,-l),46,b.batches(),.93,1.72)
    w,l=9.,17.;outdoor(b,w,l)
    floor(b,w,l,GRASS)
    for x in (-w*.32,w*.32):stripe(b,x,-l/2,.05,l)
    stripe(b,0,-.4,w,.09)
    return Scene(sport,w,l,False,(0,2.05,3.4),(0,1.32,-l*.59),47,b.batches(),.88,1.43)

def boxing_scene():
    b=Builder();w,l=6.,6.;hall(b,w,l,5.8)
    b.cube((0,.17,-l/2),(w+.65,.35,l+.65),DARK)
    b.cube((0,.37,-l/2),(w,.07,l),mat(35,74,100,3))
    for x in (-w/2,w/2):
        for z in (-.05,-l):
            b.cube((x,1.05,z),(.20,1.44,.20),RED if x<0 else BLUE)
    for y in (.73,1.05,1.35):
        for x in (-w/2,w/2):b.line((x,y,0),(x,y,-l),.044,WHITE)
        b.line((-w/2,y,-l),(w/2,y,-l),.044,RED)
    bleachers(b,w,l);bleachers(b,w,l,-1)
    return Scene("boxing",w,l,True,(0,1.95,2.6),(0,1.25,-l*.67),48,b.batches(),.82,1.35)

@lru_cache(maxsize=10)
def build_scene(sport):
    if sport=="bowling":return bowl_scene()
    if sport=="golf":return golf_scene()
    if sport in ("tennis","table tennis","badminton"):return court_scene(sport)
    if sport=="football":return football_scene()
    if sport=="basketball":return basketball_scene()
    if sport in ("archery","darts"):return target_scene(sport)
    if sport=="boxing":return boxing_scene()
    raise ValueError(sport)
