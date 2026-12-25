"""Dynamic targets, sports equipment, and camera motion in 3-D world space."""
from math import sin,cos,pi
import numpy as np
from argus_play.scenes3d import Builder,mat,WHITE,STEEL,RED,GOLD,BLACK,NET,PIN,PIN_BAND,DART
from argus_play.mesh3d import box,sphere,lathe,Mesh
from argus_play.ballistics import PINS,knocked_pins
from argus_play.arena import clamp

BALLS={
 "bowling":(.23,mat(25,67,122,4,.22)),
 "golf":(.15,mat(242,244,237,3,.4)),
 "tennis":(.18,mat(199,219,55,6,.8)),
 "table tennis":(.10,mat(250,244,226,0,.37)),
 "basketball":(.34,mat(194,91,33,5,.65)),
 "football":(.32,mat(231,233,222,5,.55)),
 "badminton":(.14,WHITE),
 "boxing":(.33,RED),
 "archery":(.10,GOLD),
 "darts":(.08,RED),
}
def world_x(scene,value):return (value-.5)*scene.width
def end_z(scene):return -scene.length*scene.target_depth

def ball_position(scene,aim,shot=None):
    size,_=BALLS[scene.sport]
    start_height={"table tennis":.88,"basketball":1.50,"archery":1.45,"darts":1.45,"boxing":1.35}.get(scene.sport,size/2+.015)
    if shot is None:return world_x(scene,aim)*.18,start_height,-.18
    t=shot.fraction
    x,_,height=shot.position
    y=start_height+(scene.target_height-start_height)*t
    flight={"golf":6.0,"basketball":3.0,"badminton":3.3,"football":1.9,"tennis":2.1,"table tennis":.9,"archery":.7,"darts":.45}.get(scene.sport,0.)
    y+=sin(pi*t)*flight*(.6+.55*shot.power)
    return world_x(scene,x),max(size/2,y),-.18+(end_z(scene)+.18)*t

def camera_pose(scene,shot):
    eye=np.array(scene.eye,dtype=float);focus=np.array(scene.focus,dtype=float)
    if shot is not None and scene.sport=="bowling":
        t=clamp(shot.fraction)
        ease=t*t*(3-2*t)
        eye[2]-=scene.length*.69*ease
        eye[1]+=.1*ease
        focus[2]=-scene.length*.94
        focus[1]=.32
    elif shot is not None and scene.sport=="golf":
        t=clamp(shot.fraction)
        eye[2]-=scene.length*.27*t
        eye[1]+=2.7*sin(pi*t)
        focus[2]=-scene.length*.70
        focus[1]=1.5+2*sin(pi*t)
    return tuple(eye),tuple(focus)

def disk(b,pos,r,material,thick=.025):
    b.cyl(pos,(r*2,thick,r*2),material,(pi/2,0,0))

def sector(radius0,radius1,a0,a1,steps=24):
    rows=[]
    for i in range(steps):
        a=a0+(a1-a0)*i/steps;b=a0+(a1-a0)*(i+1)/steps
        p=[(radius0*cos(a),radius0*sin(a),0),(radius1*cos(a),radius1*sin(a),0),(radius1*cos(b),radius1*sin(b),0),(radius0*cos(b),radius0*sin(b),0)]
        rows.extend((*p[k],0,0,1) for k in (0,1,2,0,2,3))
    return Mesh(np.array(rows,dtype="f4"))

def target_board(b,sport,x,z,height):
    if sport=="darts":
        disk(b,(x,height,z),.62,BLACK,.075)
        for i in range(20):
            a=i*pi/10;b_end=(i+1)*pi/10
            base=mat(218,205,171,3) if i%2 else BLACK
            accent=RED if i%2 else mat(32,106,72,5)
            for r0,r1,m in ((.045,.30,base),(.30,.34,accent),(.34,.50,base),(.50,.54,accent)):
                b.add(sector(r0,r1,a,b_end,3),(x,height,z+.045),(1,1,1),m)
        disk(b,(x,height,z+.05),.045,mat(36,117,71),.015)
        disk(b,(x,height,z+.064),.024,RED,.015)
    else:
        b.line((x-.65,0,z-.4),(x-.40,height,z),.055,STEEL)
        b.line((x+.65,0,z-.4),(x+.40,height,z),.055,STEEL)
        b.line((x,0,z-.85),(x,height,z),.055,STEEL)
        for i,(r,m) in enumerate(((.80,mat(188,169,125,3)),(.74,WHITE),(.59,BLACK),(.46,mat(36,99,157)),(.32,RED),(.15,GOLD))):
            disk(b,(x,height,z+i*.012),r,m,.03)

def dynamic_geometry(scene,target,aim,shot=None):
    b=Builder();sport=scene.sport;tx=world_x(scene,target);z=end_z(scene)
    if sport=="bowling":
        hits=knocked_pins(shot.aim,shot.power) if shot and shot.fraction>.79 else set()
        for i,(a,d) in enumerate(PINS):
            x=world_x(scene,a);pz=-scene.length*(.95+(d-.95)*.5)
            fall=clamp((shot.fraction-.79)/.20) if i in hits else 0.
            angle=fall*(pi*.48)*(1 if i%2 else -1)
            loc=(x+.14*fall*(1 if i%2 else -1),.037*fall,pz-.22*fall)
            b.add(PIN,loc,(1,1,1),WHITE,(0,0,angle));b.add(PIN_BAND,loc,(1,1,1),RED,(0,0,angle))
    elif sport=="golf":
        b.cyl((tx,.018,z),(.32,.025,.32),BLACK)
        b.line((tx,.03,z),(tx,2.35,z),.025,WHITE)
        frows=np.array(((0,0,0,0,0,1),(1,0,0,0,0,1),(0,-.55,0,0,0,1),(1,0,0,0,0,1),(1,-.55,0,0,0,1),(0,-.55,0,0,0,1)),dtype="f4")
        b.add(Mesh(frows),(tx,2.35,z),(1,1,1),RED)
    elif sport in ("archery","darts"):
        target_board(b,sport,tx,z,scene.target_height)
    elif sport=="boxing":
        # Suspended training bag, not a flat sprite.
        hit=sin(shot.fraction*pi)*.22 if shot else 0.
        b.line((tx,3.55,z),(tx+hit,2.28,z),.025,STEEL)
        b.cyl((tx+hit,1.47,z),(.60,1.65,.60),mat(63,67,75,5,.4))
        b.ball((tx+hit,2.29,z),(.60,.18,.60),BLACK)
        b.ball((tx+hit,.65,z),(.60,.20,.60),BLACK)
        b.ring((tx+hit,1.49,z),(.67,.05,.67),RED)
    elif sport not in ("basketball",):
        y=.835 if sport=="table tennis" else .025
        b.ring((tx,y,z),(.66,.05,.66),GOLD)
    p=ball_position(scene,aim,shot);size,material=BALLS[sport]
    if sport in ("darts","archery"):
        b.add(DART,p,(size*2,max(.35,size*5),size*2),material,(-pi/2,0,0))
        b.cube((p[0],p[1],p[2]+.18),(.10,.018,.14),RED)
    elif sport=="badminton":
        b.add(lathe(((-.4,.18),(-.25,.32),(.2,.5),(.4,.57)),16),p,(size,size*2,size),WHITE,(pi/2,0,0))
        b.ball((p[0],p[1],p[2]-.06),(size*.65,size*.65,size*.65),GOLD)
    else:
        b.ball(p,(size,size,size),material)
        if sport=="basketball":
            for angles in ((0,0,0),(pi/2,0,0),(0,0,pi/2)):
                b.ring(p,(size*1.01,size*.16,size*1.01),mat(79,40,23,5),angles)
        elif sport=="football":
            for angle in range(0,360,72):
                a=angle*pi/180
                b.ball((p[0]+cos(a)*size*.39,p[1]+size*.17,p[2]+sin(a)*size*.39),(size*.26,size*.22,size*.26),BLACK)
        elif sport=="bowling":
            for dx,dy in ((-.048,.05),(.035,.063),(.005,-.025)):
                b.ball((p[0]+dx,p[1]+dy,p[2]+size*.43),(.039,.039,.018),BLACK)
    # Subtle physical aiming dots remain on the ground, not floating 2-D sprites.
    if shot is None and sport not in ("boxing","archery","darts"):
        for i in range(1,8):
            t=i/11
            xx=world_x(scene,aim)*t
            yy=.835 if sport=="table tennis" else .012
            b.cyl((xx,yy,end_z(scene)*t),(.035,.012,.035),GOLD)
    return b.batches()
