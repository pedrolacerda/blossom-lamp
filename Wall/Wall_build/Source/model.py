"""Blossom wall light. All dimensions in mm. CadQuery 2.7, Python 3.12.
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

# Front-view locations in mm. In the installed position, the shanks sit
# near the round tops of the narrow channels. The lamp drops onto the screws.
MOUNT_X = (-59.,81.)
SEATED_Y, DROP = 44.,9.
ENTRY_Y = SEATED_Y-DROP
HEAD_SLOT, NECK = 9.6,5.
BACK, RETAINER = 7.4,2.8
TIE_Y = -92.6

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

def keyhole(x):
    # The large opening is at the bottom. An enclosed pocket above the
    # retainer captures a pan head, isolated from the underside of the tray.
    mid=(x,(ENTRY_Y+SEATED_Y)/2)
    head=slot((x,mid[1]+.4),HEAD_SLOT+DROP+.8,HEAD_SLOT,90,-BACK+RETAINER,0)
    throat=slot(mid,NECK+DROP,NECK,90,-BACK-1,-BACK+RETAINER+.2)
    entry=Solid.makeCylinder(HEAD_SLOT/2,BACK+1,Vector(x,ENTRY_Y,-BACK-1))
    return head.fuse(throat,entry).clean()

def shell():
    # Keep all optical parts in the same coordinates as the desk version.
    body=full(RIM,-BACK,LIP).cut(full(-1.1,FLOOR,LIP+1)).cut(full(CLEAR,SEAT,LIP+1))
    for x in MOUNT_X:
        body=body.cut(keyhole(x))
    # Downward lead exit. A recessed lock prevents the tie touching the wall.
    exit_slot=Solid.makeBox(5.8,12,SEAT-FLOOR,Vector(-2.9,-105,FLOOR))
    lock=(cq.Workplane("XY",origin=(0,TIE_Y,-BACK-1)).rect(15,6.4)
          .extrude(6.2).edges("|Z").fillet(.8).val())
    body=body.cut(exit_slot).cut(lock)
    for x in [-3.,3.]:
        # At 0.20 mm layers, span the tie recess with two straight layers
        # before the short, round-ended holes begin. The long entry slots
        # extend past both edges of the recess to anchor each perimeter.
        relief=(cq.Workplane("XY",origin=(x,TIE_Y,-BACK-.2)).rect(2.2,8.2)
                .extrude(5.8).edges("|Z").fillet(.3).val())
        body=body.cut(relief)
        body=body.cut(slot((x,TIE_Y),4.6,2.2,90,-BACK,FLOOR+.15))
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

def orient(obj,i):
    if i==2:
        obj=obj.rotate((0,0,0),(1,0,0),180)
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
    return obj.intersect(up(w,-BACK-1,FRONT+1)).clean()

def mount_sample(body):
    # Only the back of the left keyhole is needed for the screw test.
    return body.intersect(Solid.makeBox(19,29,BACK+FLOOR,
                          Vector(MOUNT_X[0]-9.5,25,-BACK))).clean()

def lead_sample(body):
    # End the unrelated inner rim at a straight section so that the coupon
    # has no feather edge where the crop plane meets the curved wall.
    crop=Solid.makeBox(21,23,BACK+SEAT+2,Vector(-10.5,-105,-BACK))
    trim=Solid.makeBox(8,12,SEAT+3,Vector(-11.5,-91,FLOOR))
    return body.intersect(crop).cut(trim).clean()

def build():
    for f in ['CAD','STL','Fit_test']:
        (OUT/f).mkdir(exist_ok=True)
    asm=cq.Assembly(name="Blossom wall")
    parts=[]
    for i,fun in enumerate([shell,reflector,diffuser]):
        print('Building',fun.__name__,flush=True)
        obj=fun()
        name='01_wall_shell' if i==0 else f'{i+1:02}_{fun.__name__}'
        color=['#202126','#F5F4EA','#FAFBFC','#202126'][i]
        asm.add(obj,name=name,color=cq.Color(color))
        export(orient(obj,i),OUT/'STL'/(name+'.stl'))
        export(orient(fit_sample(obj),i),OUT/'Fit_test'/('test_'+name+'.stl'))
        if i==0:
            for fn,cut in [('screw',mount_sample),('cord',lead_sample)]:
                export(orient(cut(obj),i),OUT/'Fit_test'/('test_'+fn+'.stl'))
        parts.append(obj)
    asm.export(str(OUT/'CAD'/'Blossom_wall.step'))
    for i,obj in enumerate(parts):
        for j,other in enumerate(parts[:i]):
            common=obj.intersect(other).Volume()
            print('Collision volume',j+1,i+1,common,flush=True)
            assert abs(common)<1e-5
    print('Stack depth',FRONT+BACK,'mm. LED rail station length',LENGTH,flush=True)
if __name__=='__main__':
    build()
