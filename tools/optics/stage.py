"""Cycles radiance passes for the assembled parts. Run inside Blender 4.3."""
from pathlib import Path
import sys
import math
import bpy
from mathutils import Vector
import numpy as np

out, build, size, samples = sys.argv[sys.argv.index('--') + 1:]
out, size = Path(out).resolve(), int(size)
wall = build == 'wall'
root = Path(__file__).resolve().parents[2]
parts = root / build.title() / (build.title() + '_build') / 'STL'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x = size
scene.render.resolution_y = size * 5 // 6
scene.render.resolution_percentage = 100
scene.cycles.samples = int(samples)
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.sample_clamp_indirect = 3
scene.world = bpy.data.worlds.new('Ambient')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes['Background']
sky.inputs[0].default_value = (.32, .36, .44, 1)
sky.inputs[1].default_value = .085


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def area(position, power, size, height, tint):
    light = bpy.data.lights.new('Softbox', 'AREA')
    light.energy, light.shape = power, 'RECTANGLE'
    light.size, light.size_y, light.color = size, height, tint
    o = bpy.data.objects.new('Softbox', light)
    scene.collection.objects.link(o)
    o.location = position
    aim(o, (0, 0, .1))


def material(name, color, rough, grain=0, wood=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bs = nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    if grain:
        pos = nodes.new('ShaderNodeTexCoord')
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Detail'].default_value = 4.
        vec = pos.outputs['Object']
        if wood:
            axis = nodes.new('ShaderNodeVectorMath')
            axis.operation = 'MULTIPLY'
            axis.inputs[1].default_value = (.06, 1, 1)
            links.new(vec, axis.inputs[0])
            vec = axis.outputs[0]
            ramp = nodes.new('ShaderNodeValToRGB')
            for el, v, value in zip(ramp.color_ramp.elements, (.22, .78), (.035, .165)):
                el.position = v
                el.color = (value, value, value, 1)
            links.new(noise.outputs['Fac'], ramp.inputs[0])
            links.new(ramp.outputs[0], bs.inputs['Base Color'])
        links.new(vec, noise.inputs[0])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .37
        bump.inputs['Distance'].default_value = .000073 if grain > 1000 else .00035
        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs[0], bs.inputs['Normal'])
    return mat


def part(name, mat, y, z, angle):
    bpy.ops.wm.stl_import(filepath=str(parts / name), global_scale=.001)
    obj = bpy.context.object
    obj.location = (0, y * .001, z * .001)
    obj.rotation_euler.x = math.radians(angle)
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    obj.data.set_sharp_from_angle(angle=math.radians(35))
    bevel = obj.modifiers.new('Printed edges', 'BEVEL')
    bevel.width = .000105
    bevel.segments = 3
    bevel.angle_limit = .74
    bevel.use_clamp_overlap = False
    bevel.harden_normals = True
    obj.modifiers.new('Normals', 'WEIGHTED_NORMAL').keep_sharp = True
    return obj


def cord(points):
    curve = bpy.data.curves.new('Cord', 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = .0016 if wall else .00206
    curve.bevel_resolution = 5
    curve.resolution_u = 32
    spline = curve.splines.new('BEZIER')
    spline.bezier_points.add(len(points) - 1)
    for p, pos in zip(spline.bezier_points, points):
        p.co = Vector(pos) * .001
        p.handle_left_type = p.handle_right_type = 'AUTO'
    scene.collection.objects.link(bpy.data.objects.new('Cord', curve))
    curve.materials.append(material('Cord', (.032,)*3, .52))


black = material('Graphite PLA', (.022,)*3, .36, 3700)
diffuser = material('Milky PLA', (.74,)*3, .51, 3400)
recess = 7.4 if wall else 0
part('01_wall_shell.stl' if wall else '01_shell.stl', black, 0, 108, 90)
part('02_reflector.stl', material('White PLA', (.84,)*3, .59), -6.6-recess, 108, 90)
face = part('03_diffuser.stl', diffuser, -27.2-recess, 108, -90)
# In print orientation the front is down. Generated UVs therefore run top to bottom.
nt = diffuser.node_tree
uv = nt.nodes.new('ShaderNodeTexCoord')
tex = nt.nodes.new('ShaderNodeTexImage')
nt.links.new(uv.outputs['Generated'], tex.inputs['Vector'])
bsdf = nt.nodes['Principled BSDF']
nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value = 1
field = np.load(out / 'irradiance.npy')
n = field.shape[1]
img = bpy.data.images.new('Unit radiance', n, n, float_buffer=True)
img.colorspace_settings.name = 'Non-Color'
tex.image = img
tex.extension = 'EXTEND'

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, .00006 if wall else .185, .108),
                                 rotation=(math.pi/2, 0, 0))
bpy.context.object.data.materials.append(material('Plaster', (.25,)*3, .91, 620))
if wall:
    cord([(0,-11.6,12), (0,-11.6,6), (0,-11.3,-8), (0,-5.5,-160)])
    area((-.29,-.26,.52), 1.55, .17, .41, (1,.90,.76))
    area((.42,-.19,.26), .42, .14, .38, (.65,.80,1))
else:
    part('04_stand.stl', black, -12, 0, 0)
    cord([(-57,-2,32.2),(-57,13,32.2),(-65,35,18),(-95,46,2.2),(-179,57,2.2),(-425,120,2.2)])
    bpy.ops.mesh.primitive_plane_add(size=4)
    bpy.context.object.data.materials.append(material('Dark ash', (.1,)*3, .34, 420, True))
    area((-.40,-.26,.46), .94, .21, .42, (1,.87,.69))
    area((.25,.10,.31), 1.32, .11, .25, (.58,.76,1))
    area((-.34,.065,.24), .63, .105, .2, (1,.66,.42))

bpy.ops.object.camera_add()
camera = bpy.context.object
scene.camera = camera
camera.location = (-.133,-.79,.148) if wall else (.232,-.735,.23)
camera.data.lens = 81 if wall else 79
aim(camera, (0, -.018, .103))
# Separate the unlit room and six unit responses. Neutral surfaces let independent
# light sources share the R, G and B channels of one path-traced pass.
for shift, suffix in [(-1, 'room'), (0, 'abc'), (3, 'def')]:
    if shift == 0:
        sky.inputs[1].default_value = 0
        for lamp in bpy.data.lights:
            lamp.energy = 0
    data = np.ones((n, n, 4), np.float32)
    data[:, :, :3] = 0 if shift < 0 else field[shift:shift+3].transpose(1, 2, 0)
    img.pixels.foreach_set(data.ravel())
    img.update()
    file = out / f'{build}-{suffix}.exr'
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '32'
    scene.render.filepath = str(file)
    bpy.ops.render.render(write_still=True)
    result = bpy.data.images.load(str(file), check_existing=False)
    pixels = np.empty(size * scene.render.resolution_y * 4, np.float32)
    result.pixels.foreach_get(pixels)
    np.save(file.with_suffix('.npy'), pixels.reshape(-1, size, 4)[::-1, :, :3])
    bpy.data.images.remove(result)
