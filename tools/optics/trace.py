"""Estimate relative irradiance inside the shared Blossom optic. Units are mm."""
import sys
from pathlib import Path

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from scipy.ndimage import gaussian_filter, rotate

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "Desk" / "Desk_build"
sys.path.insert(0, str(PARTS / "Source"))
from model import LED_COUNT, START, PITCH, SEAT, FRONT, LENS, BED, RAIL, rot, station

RES = 800
SCALE = RES / 200
rng = np.random.default_rng(4967)


def triangles(name):
    """Read the binary STL in the repository without changing triangle order."""
    dtype = np.dtype([("normal", "<3f4"), ("points", "<9f4"), ("flags", "<u2")])
    return np.fromfile(PARTS / "STL" / name, dtype=dtype, offset=84)["points"].reshape(-1, 3, 3).copy()


def cavity():
    tray = triangles("02_reflector.stl")
    tray[:, :, 2] += SEAT
    cap = triangles("03_diffuser.stl")
    cap[:, :, 1:] *= -1
    cap[:, :, 2] += FRONT
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, np.concatenate((tray, cap)))
    return scene, mesh, len(tray)


def unit(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def cosine_lobe(normals):
    # Adding a uniformly distributed point on the sphere to the normal
    # gives a cosine-weighted hemisphere after normalization.
    return unit(normals + unit(rng.standard_normal(normals.shape, dtype=np.float32)))


def sources():
    # One reference run represents the sixfold symmetry of the optical parts.
    # The emitting surface is 3.2 mm inward from the tape, centered on the rail.
    points, axes = [], []
    for j in range(LED_COUNT):
        xy, a = station(START + (j + .5) * PITCH, 3.2)
        points.append((*rot(xy, 180), (BED + RAIL) / 2))
        axes.append((*rot((1, 0), a + 270), 0))
    return np.array(points, np.float32), np.array(axes, np.float32)


def trace(batches):
    scene, mesh, count = cavity()
    points, axes = sources()
    energy = np.zeros(RES * RES)
    for _ in range(batches):
        ix = rng.integers(LED_COUNT, size=120000)
        pos = points[ix]
        direction = cosine_lobe(axes[ix])
        for bounce in range(18):
            hit = scene.run(pos, direction, output=1)
            valid = (hit["primID"] >= 0) & (hit["tfar"] < 200)
            pos = pos[valid] + direction[valid] * hit["tfar"][valid, None]
            lens = hit["primID"][valid] >= count
            face = lens & (np.abs(pos[:, 2] - LENS) < .003)
            xy = ((pos[face, :2] * [1, -1] + 100) * SCALE).astype(int)
            np.add.at(energy, np.clip(xy[:, 1], 0, RES-1) * RES + np.clip(xy[:, 0], 0, RES-1), 1.)
            # Russian roulette samples diffuse reflection. Light escaping through
            # the side skirts and lead slots is not counted as front emission.
            keep = rng.random(len(pos)) < np.where(lens, .50, .84)
            normals = unit(hit["Ng"][valid][keep])
            pos = pos[keep] + .002 * normals
            direction = cosine_lobe(normals)
    return energy.reshape(RES, RES)


def main():
    raw = trace(int(sys.argv[2]))
    # Account for lateral spreading inside the opal face. The small edge
    # correction continues light into the 1.2 mm skirt above the black rim.
    sigma = 1.15 * SCALE
    light = gaussian_filter(raw, sigma)
    light += .19 * gaussian_filter(raw, 2.8 * SCALE)
    light /= np.percentile(light[light > light.max() * .2], 60)
    layers = np.stack([rotate(light, i * 60, reshape=False, order=1) for i in range(6)])
    print("Total hits", int(raw.sum()), "peak by petal", layers.max(axis=(1, 2)))
    print("Relative face brightness", np.percentile(layers.sum(axis=0), [60, 70, 80, 90, 98, 100]))
    np.save(Path(sys.argv[1]) / "irradiance.npy", layers.astype(np.float32))


if __name__ == "__main__":
    main()
