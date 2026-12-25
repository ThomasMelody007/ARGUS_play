"""Original perspective sports arenas, drawn using pygame primitives."""
from argus_play.arena import SPORTS
import math

BALL_COLORS={"bowling":(43,112,185),"golf":(245,246,239),"tennis":(214,239,72),"table tennis":(247,239,223),"basketball":(231,130,51),"football":(246,247,239),"badminton":(244,239,216),"archery":(234,185,102),"darts":(225,78,102),"boxing":(219,64,82)}

def draw_equipment(pg,surface,sport,px,py,r):
    color=BALL_COLORS[sport]
    if sport in ("archery","darts"):
        pg.draw.line(surface,color,(px-r*2,py+r),(px+r*2,py-r),max(2,r//3))
        pg.draw.polygon(surface,(242,245,244),[(px+r*2,py-r),(px+r,py-r),(px+r*2,py)])
        pg.draw.polygon(surface,(220,73,78),[(px-r*2,py+r),(px-r*2,py),(px-r,py+r)])
        return
    if sport=="badminton":
        pg.draw.polygon(surface,(231,239,243),[(px-r,py-r),(px+r,py-r),(px+r//2,py+r//2),(px-r//2,py+r//2)])
        pg.draw.circle(surface,(241,225,178),(px,py+r//2),max(2,r//2));return
    pg.draw.circle(surface,color,(px,py),r)
    if sport=="bowling":
        for dx,dy in [(-.3,-.3),(.15,-.4),(0,.1)]:pg.draw.circle(surface,(15,36,67),(px+int(dx*r),py+int(dy*r)),max(1,r//6))
    elif sport=="basketball":
        pg.draw.line(surface,(91,48,34),(px-r,py),(px+r,py),max(1,r//7));pg.draw.line(surface,(91,48,34),(px,py-r),(px,py+r),max(1,r//7))
        pg.draw.arc(surface,(91,48,34),(px-r//2,py-r,r,r*2),0,math.pi*2,max(1,r//8))
    elif sport=="football":
        pg.draw.polygon(surface,(42,48,55),[(px+int(r*.5*math.cos(i*math.tau/5)),py+int(r*.5*math.sin(i*math.tau/5))) for i in range(5)])
    elif sport=="tennis":
        pg.draw.arc(surface,(245,248,219),(px-r,py-r,r*2,r*2),.3,2.6,max(1,r//7))
    elif sport=="golf":
        for dx,dy in [(-.3,-.3),(.3,-.3),(0,.3)]:pg.draw.circle(surface,(193,203,208),(px+int(dx*r),py+int(dy*r)),max(1,r//8))
    elif sport=="boxing":
        pg.draw.rect(surface,(159,40,58),(px-r//2,py+r//2,r,r),border_radius=3)
    pg.draw.circle(surface,(255,255,255),(px-r//3,py-r//3),max(1,r//5))
from argus_play.ballistics import PINS,knocked_pins

def draw_arena(pg,surface,rect,sport,target,aim,shot=None,clock=0.):
    x,y,w,h=rect
    kind=SPORTS[sport].kind
    color=SPORTS[sport].palette
    old=surface.get_clip()
    surface.set_clip(rect)
    pg.draw.rect(surface,(26,40,60),rect)
    def p(a,b,z=0):
        scale=1-.68*b
        return (int(x+w/2+(a-.5)*w*.88*scale),int(y+h*.86-b*h*.63-z*h*.65*scale))
    def line(a,b,c=(230,240,247),th=2):
        pg.draw.line(surface,c,p(*a),p(*b),th)
    def poly(points,c):
        pg.draw.polygon(surface,c,[p(*a) for a in points])
    pg.draw.rect(surface,(74,116,147),(x,y,w,int(h*.36)))
    for i in range(10):
        bx=x+i*w//10
        pg.draw.rect(surface,(37,62,78),(bx,y+h//4-(i%3)*12,w//12,h//7))
    poly([(0,0),(1,0),(1,1),(0,1)],color)
    for i in range(1,10):
        d=i/10
        line((0,d),(1,d),tuple(max(0,v-12) for v in color),1)
    if kind=="lane":
        for i in range(1,10):
            line((i/10,0),(i/10,1),(125,83,53),1)
        line((.08,0),(.08,1));line((.92,0),(.92,1))
        for i,(a,depth) in enumerate(PINS):
                px,py=p(a,depth)
                if shot and shot.fraction>.8 and i in knocked_pins(shot.aim,shot.power):
                    pg.draw.ellipse(surface,(235,230,216),(px-10,py-4,20,7))
                    continue
                pg.draw.ellipse(surface,(60,65,71),(px-7,py-3,14,6))
                pg.draw.rect(surface,(243,239,219),(px-4,py-19,8,18),border_radius=4)
                pg.draw.line(surface,(204,58,64),(px-4,py-12),(px+4,py-12),2)
    elif kind=="court":
        for a in (.05,.25,.75,.95):
            line((a,0),(a,1))
        for d in (.05,.33,.67,.95):
            line((.05,d),(.95,d))
        for a in (.05,.95):
            line((a,.5),(a,.5,.22),(218,230,239),3)
        for j in range(1,8):
            line((.05,.5,j*.027),(.95,.5,j*.027),(166,195,208),1)
        line((.05,.5,.22),(.95,.5,.22))
        px,py=p(target,.8)
        pg.draw.circle(surface,(244,210,92),(px,py),10,2)
    elif kind=="green":
        px,py=p(target,.82)
        for radius in (24,16,8):
            pg.draw.ellipse(surface,(147,225,145),(px-radius,py-radius//3,radius*2,radius//2+3),2)
        line((target,.82),(target,.82,.45),(248,248,230),2)
        a=p(target,.82,.45);b=(a[0]+23,a[1]+7);c=(a[0],a[1]+14)
        pg.draw.polygon(surface,(234,84,72),[a,b,c])
    elif kind in ("goal","hoop"):
        if kind=="goal":
            for a in (.08,.92):
                line((a,.88),(a,.88,.55),th=4)
            for i in range(1,8):
                line((i/9,.88),(i/9,.88,.55),(186,211,207),1)
            for z in (.1,.2,.3,.4,.5):
                line((.08,.88,z),(.92,.88,z),(186,211,207),1)
            line((.08,.88,.55),(.92,.88,.55),th=4)
        else:
            line((target,.85),(target,.85,.75),th=4)
            px,py=p(target,.85,.75)
            pg.draw.rect(surface,(238,239,230),(px-42,py-10,84,43),border_radius=3)
            pg.draw.rect(surface,(209,80,47),(px-17,py+6,34,20),2)
            pg.draw.ellipse(surface,(233,106,50),(px-25,py+27,50,13),4)
            for i in range(-2,3):
                pg.draw.line(surface,(240,240,240),(px+i*8,py+38),(px+i*4,py+61),1)
    else:
        px,py=p(target,.82,.5)
        if kind=="ring":
            for z in (.1,.24,.38):
                line((.02,.65,z),(.98,.65,z),(222,61,76),3)
            pg.draw.circle(surface,(234,179,95),(px,py-29),19)
            pg.draw.rect(surface,(63,77,104),(px-23,py-10,46,75),border_radius=18)
            pg.draw.circle(surface,(226,72,84),(px-29,py+12),14)
            pg.draw.circle(surface,(226,72,84),(px+29,py+12),14)
        else:
            for radius,c in [(48,(226,230,218)),(38,(41,49,57)),(28,(59,139,183)),(18,(230,71,78)),(8,(242,211,85))]:
                pg.draw.circle(surface,c,(px,py),radius)
    if not shot and w>=180:
        for d in (.12,.24,.36,.48,.60):
            ax=.5+(aim-.5)*d
            pg.draw.circle(surface,(238,232,181),p(ax,d),max(1,int(4*(1-d))))
    if shot and w>=180:
        for k in range(9,0,-1):
            f=shot.fraction-k*.035
            if f<0:continue
            tx,ty,tz=shot.position_at(f)
            cx,cy=p(tx,ty,tz)
            pg.draw.circle(surface,tuple((c+75)//2 for c in BALL_COLORS[sport]),(cx,cy-4),max(1,5-k//2))
    a,b,z=shot.position if shot else (aim,0,0)
    px,py=p(a,b,z)
    sx,sy=p(a,b)
    rad=max(4,int(13*(1-.68*b)))
    pg.draw.ellipse(surface,(29,48,52),(sx-rad,sy-rad//3,rad*2,rad//2+2))
    draw_equipment(pg,surface,sport,px,py-rad,rad)
    surface.set_clip(old)
