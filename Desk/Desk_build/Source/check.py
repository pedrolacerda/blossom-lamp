"""Optional QA. Run after model.py. Tests the files a slicer or CAD program will see."""
from functools import reduce
import numpy as np
import trimesh
from shapely import Polygon, LineString, Point
from math import degrees, asin
from shapely.affinity import rotate, scale
from model import (OUT, cq, LED_COUNT, START, PITCH, rot, station, ports,
                   SEAT, RAIL, CLEAR, LIP, TURN, LENGTH, WALL, R, A, C, WIDTH, RT3, polar)

def slice_at(mesh,z):
    section=mesh.section((0,0,1),(0,0,z))
    loops=[Polygon(x[:,:2]) for x in section.discrete]
    return reduce(lambda a,b:a^b,sorted(loops,key=lambda p:-p.area))

def jumper(i):
    """Nominal path behind the tray in front-view coordinates. Index 5 is the feed."""
    q=180+i*60
    p=ports()[1-i%2][0]
    path=[rot(p,q)] if i!=5 else []
    if i%2==0:
        path.append(rot((0,-(A+WIDTH/2)*2/RT3),q))
    else:
        angle=degrees(asin(R/2/(R-WIDTH/2)))
        start=45+degrees(START/(R-WALL))
        for a in np.linspace(start if i!=5 else 122,135+angle,100):
            path.append(rot(polar(C,R-WIDTH/2,a),q))
        for a in np.linspace(75-angle,start,30):
            path.append(rot(polar(C,R-WIDTH/2,a),q+60))
    return LineString(path+[rot(p,q+60)])

def verify():
    solids=cq.importers.importStep(str(OUT/'CAD'/'Blossom.step')).solids().vals()
    assert len(solids)==4 and all(s.isValid() for s in solids)
    print('STEP contains four valid solids.')
    for i,part in enumerate(solids):
        for other in solids[:i]:
            assert abs(part.intersect(other).Volume()) < .00001
    print('STEP solids have no volumetric overlaps.')
    parts=[]
    for folder,expected in [('STL',4),('Fit_test',3)]:
        files=sorted((OUT/folder).glob('*.stl'))
        assert len(files)==expected
        for i,f in enumerate(files):
            mesh=trimesh.load_mesh(f)
            assert mesh.is_volume and mesh.body_count==1 and mesh.is_watertight
            assert abs(mesh.bounds[0,2])<.001 and mesh.area_faces.min()>0
            if folder=='STL':
                assert abs(mesh.volume-solids[i].Volume())<.001*mesh.volume
                parts.append(mesh)
            print(f.name,'single watertight body',mesh.extents.round(3),'mm')
    base,tray,lens,foot=parts
    face=scale(slice_at(lens,.5),1,-1,origin=(0,0))
    floor=slice_at(tray,.5)
    ribs=slice_at(tray,5)
    lip=slice_at(base,LIP-.5)
    seat=slice_at(base,SEAT-.5)
    assert len(face.interiors)==7 and len(floor.interiors)==19
    assert face.distance(lip)>CLEAR-.01 and floor.distance(lip)>CLEAR-.01
    assert floor.difference(face).area<.01
    assert LED_COUNT*PITCH+START<LENGTH-8 and TURN>=20 and RAIL-SEAT-1.4>=10
    # Model 0.5 mm tape, measured 0.35 mm off nominal and 5 x 2.6 mm LED
    # footprints. The tape adhesive contacts the rail by design.
    for i in range(6):
        route=jumper(i)
        assert route.distance(seat)>4.4 and face.contains(route)
        print('Rear route',i+1 if i<5 else 'feed',round(route.length,1),'mm between ports')
        angle=180+60*i
        points=[rot(station(s,.35)[0],angle) for s in
                np.linspace(START,START+LED_COUNT*PITCH,900)]
        tape=LineString(points)
        assert tape.distance(ribs)>.33 and face.contains(tape)
        for j in range(LED_COUNT):
            p,a=station(START+PITCH*(j+.5),1.9)
            rect=Polygon([(p[0]+u,p[1]+v) for u in [-2.5,2.5] for v in [-1.3,1.3]]).convex_hull
            led=rotate(rotate(rect,a,origin=p),angle,origin=(0,0))
            assert led.disjoint(ribs) and face.contains(led)
        for p,a in ports():
            center=Point(rot(p,angle))
            for shape in [floor,seat,ribs]:
                assert center.distance(shape)>2.48
    print('Seven through-openings, twelve clear feedthroughs and',6*LED_COUNT,
          'LED envelopes verified in XY sections.')
    print('Digital checks only. Print a sample and test with your hardware.')

if __name__=='__main__':
    verify()
