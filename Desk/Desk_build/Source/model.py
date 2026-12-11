"""Blossom desk light. All dimensions in mm. CadQuery 2.7, Python 3.12.
Coordinates are the FRONT VIEW, +Y up, +Z toward the viewer.
Run from anywhere. Writes STL in print orientation and STEP in assembly orientation.
See the build guide before changing any dimensions.
"""
from math import pi, sqrt, sin, cos, asin, atan2, radians, degrees
from pathlib import Path
import cadquery as cq
from cadquery import Vector, Wire, Solid, Edge

OUT = Path(__file__).resolve().parents[1]
# Optical face. Analytic construction fitted to the 2026 OpenAI Blossom SVG.
SPAN = 200.
CLEAR = .35                    # per flank, for both inserts
RIM = 2.0                      # black outline, including clearance
LED_COUNT = 13                 # per run
PITCH = 1000/60
START = 9.                     # station along backing, from 45 degree datum
TURN = 20.                     # minimum backing bend radius
WALL = 1.2                     # white liner / light guide
FLOOR, SEAT = 1.8, 6.6
BED, RAIL, LENS, FRONT, LIP = 8., 19.4, 26., 27.2, 26.4
RT3 = sqrt(3)
R = SPAN/2/(1+cos(pi/12))
X, Y = R*(1+sin(pi/12)), R*cos(pi/12)
A = R*RT3*sin(pi/12)            # hexagon apothem
WIDTH = R*20.50/90.195
B = A+WIDTH
F, G = WIDTH/2, WIDTH*.32
C = (R-X, Y)
T = WALL
J = (X-2*B+T+TURN)/RT3
ELBOW = (-X+T+TURN,J)
ARC_END = (R-T)*pi*.75
BEND = ARC_END + Y-J
TAIL = BEND + TURN*pi/3
LENGTH = TAIL + (X-T-TURN/2)*2/RT3

def polar(c,r,deg):
    q=radians(deg)
    return c[0]+r*cos(q),c[1]+r*sin(q)

def rot(p,q):
    x,y=p
    u=radians(q)
    return x*cos(u)-y*sin(u),x*sin(u)+y*cos(u)

def turn(part,q):
    return part.rotate((0,0,0),(0,0,1),q)

def line(p,q):
    return Edge.makeLine(Vector(*p),Vector(*q))

def arc(c,r,a,b):
    return Edge.makeThreePointArc(*[Vector(*polar(c,r,q)) for q in (a,(a+b)/2,b)])

def closed(*edges):
    w=Wire.assembleEdges(edges)
    assert w.IsClosed()
    return w

def outside(d):
    # Intersection of consecutive equal circles, spaced by one radius.
    h=R*RT3/2+sqrt((R+d)**2-R**2/4)
    return closed(*[Edge.makeThreePointArc(*[Vector(*polar((0,0),r,a+i*60))
                   for r,a in [(h,75),(2*R+d,105),(h,135)]]) for i in range(6)])

def petal(d):
    # Positive d grows the material and shrinks the opening.
    c1=(-B+F,(2*X-B-F)/RT3)
    c2=(-X+WIDTH+G,(X-WIDTH-2*A+G)/RT3)
    radius=R-WIDTH-d
    angle=30+degrees(asin((X+d-(Y*RT3/2-C[0]/2))/radius))
    p=polar(C,radius,angle)
    q=(-B-d,(B+d-2*(A-d))/RT3)
    return closed(arc(C,radius,180,angle),line(p,polar(c1,F+d,120)),
                  arc(c1,F+d,120,180),line(polar(c1,F+d,180),q),
                  line(q,polar(c2,G-d,240)),arc(c2,G-d,240,180),
                  line(polar(c2,G-d,180),polar(C,radius,180)))

def contours(d):
    h=Wire.makePolygon([Vector(*polar((0,0),(A-d)*2/RT3,30+60*i)) for i in range(6)],close=True)
    one=petal(d)
    return [outside(d),h]+[turn(one,i*60) for i in range(6)]

def up(w,z0,z1,holes=()):
    return Solid.extrudeLinear(w,list(holes),Vector(0,0,z1-z0)).translate((0,0,z0))

def full(d,z0,z1):
    e,*holes=contours(d)
    return up(e,z0,z1,holes)

def slot(p,l,w,angle,z0,z1):
    return cq.Workplane("XY",origin=(*p,z0)).slot2D(l,w,angle).extrude(z1-z0).val()

def shell():
    # Recessed ledge leaves an unobstructed raceway below the reflector.
    body=full(RIM,0,LIP).cut(full(-1.1,FLOOR,LIP+1)).cut(full(CLEAR,SEAT,LIP+1))
    # Cord exit and tie-down for a 2.5 mm miniature cable tie.
    c=rot(C,120)
    for a,r,l,w in [(-118,R-WIDTH/2,8.4,5.8),(-102,R-WIDTH/2-2.85,3.6,1.7),
                    (-102,R-WIDTH/2+2.85,3.6,1.7)]:
        body=body.cut(slot(polar(c,r,a),l,w,a+90,-1,FLOOR+1))
    return body.clean()

def bridge():
    # Continue a mounting wall across two T junctions. The front follows
    # the true tape path. At the elbow the back fills to the small fillet.
    r=R-T
    endx=-6.
    s1=polar(C,r,158)
    p1=polar(C,r,180)
    p2=polar(ELBOW,TURN,180)
    p3=polar(ELBOW,TURN,240)
    p4=(endx,(-endx-2*(B-T))/RT3)
    inset=.25
    small=(-X+F,(X-2*B+F)/RT3)
    p5=(endx,(-endx-2*(B-inset))/RT3)
    p6=polar(small,F-inset,240)
    p7=polar(small,F-inset,180)
    p8=polar(C,R-inset,180)
    p9=polar(C,R-inset,158)
    return closed(arc(C,r,158,180),line(p1,p2),arc(ELBOW,TURN,180,240),
                  line(p3,p4),line(p4,p5),line(p5,p6),arc(small,F-inset,240,180),
                  line(p7,p8),arc(C,R-inset,180,158),line(p9,s1))

def station(s,inward=0):
    """Point on tape adhesive and travel angle in degrees, outer to inner."""
    if s<ARC_END:
        a=45+degrees(s/(R-T))
        return polar(C,R-T-inward,a),a+90
    if s<BEND:
        return (-X+T+inward,Y-(s-ARC_END)),270
    if s<TAIL:
        a=180+degrees((s-BEND)/TURN)
        return polar(ELBOW,TURN-inward,a),a+90
    return ((s-LENGTH)*RT3/2+inward/2,-2*(B-T)/RT3-(s-LENGTH)/2+inward*RT3/2),330

def ports():
    return station(START,4.7),station(START+LED_COUNT*PITCH+3,4.7)

def reflector():
    tray=full(0,SEAT,RAIL).cut(full(-T,BED,RAIL+1))
    rib=up(bridge(),BED-.2,RAIL)
    tray=tray.fuse(*[turn(rib,i*60) for i in range(6)]).clean()
    return tray.cut(*[turn(slot(p,7.4,5.0,a,SEAT-1,BED+.15),60*i)
                      for p,a in ports() for i in range(6)]).clean()

def diffuser():
    return full(0,RAIL,FRONT).cut(full(-T,RAIL-1,LENS)).clean()

def stand():
    # Negative of the two lowest lobes. Wider rear lip, desk is y=-108.
    y=-SPAN/2-RIM-6
    foot=(cq.Workplane('XZ',origin=(0,y,12)).rect(112,74).extrude(-5.6)
          .edges('|Y').fillet(17).faces('>Y').edges().fillet(1.5)
          .faces('<Y').edges().chamfer(.6).val())
    def saddle(z0,z1,delta):
        s=Solid.makeBox(82,42,z1-z0,Vector(-41,y+4,z0))
        for q in (120,180):
            s=s.cut(Solid.makeCylinder(R+RIM+delta,z1-z0+2,Vector(*rot(C,q),z0-1)))
        return s
    return foot.fuse(saddle(-.4,FRONT+.4,0),
                     saddle(-6,-.4,-10),saddle(FRONT+.4,FRONT+4,-3.5)).clean()

def orient(obj,i):
    if i==2:
        obj=obj.rotate((0,0,0),(1,0,0),180)
    if i==3:
        obj=obj.rotate((0,0,0),(1,0,0),90)
    b=obj.BoundingBox()
    return obj.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))

def export(obj,fn):
    assert obj.isValid() and len(obj.Solids())==1
    b=obj.BoundingBox()
    print(fn.name, [round(x,2) for x in [b.xlen,b.ylen,b.zlen]], round(obj.Volume()/1000,2),'cc',flush=True)
    obj.exportStl(str(fn),tolerance=.015,angularTolerance=.045,relative=False)

def fit_sample(obj):
    # Small, matching cross-sections from the top arc. Excludes all ports.
    mid=45+degrees((START+2*PITCH)/(R-T))
    half=degrees((PITCH+2)/(R-T))
    w=Wire.makePolygon([Vector(*polar(C,r,mid+q)) for r,q in
                        [(R-16,-half),(R+12,-half),(R+12,half),(R-16,half)]],close=True)
    return obj.intersect(up(w,-1,FRONT+1)).clean()

def build():
    for f in ['CAD','STL','Fit_test']:
        (OUT/f).mkdir(exist_ok=True)
    asm=cq.Assembly(name="Blossom")
    parts=[]
    for i,fun in enumerate([shell,reflector,diffuser,stand]):
        print('Building',fun.__name__,flush=True)
        obj=fun()
        name=f'{i+1:02}_{fun.__name__}'
        color=['#202126','#F5F4EA','#FAFBFC','#202126'][i]
        asm.add(obj,name=name,color=cq.Color(color))
        export(orient(obj,i),OUT/'STL'/(name+'.stl'))
        if i<3:
            export(orient(fit_sample(obj),i),OUT/'Fit_test'/('test_'+name+'.stl'))
        parts.append(obj)
    asm.export(str(OUT/'CAD'/'Blossom.step'))
    for i,obj in enumerate(parts):
        for j,other in enumerate(parts[:i]):
            common=obj.intersect(other).Volume()
            print('Collision volume',j+1,i+1,common,flush=True)
            assert abs(common)<1e-5
    print('Stack depth',FRONT,'mm. LED rail station length',LENGTH,flush=True)
if __name__=='__main__':
    build()
