# A small tree loses its red top. The smallest version of the reel: one file, no downloads.
#   blender -b --python starter.py            3 test pictures (about a minute)
#   blender -b --python starter.py -- all     every frame, then see README for the video
import bpy, math, os, random, sys
from mathutils import Matrix, Vector

# ---- things to change -------------------------------------------------------
YOURS    = (0.05, 0.22, 0.02)   # leaf colour of your work
TEAMMATE = (0.42, 0.03, 0.01)   # leaf colour of your teammate's work
BARK     = (0.09, 0.05, 0.03)
LEAVES   = 260                  # leaves per twig end: more = fuller tree
BEND     = 0.16                 # how much the trunk curves
SNAP     = 30                   # the frame where the top breaks off
SLOWMO   = 2                    # 1 = real speed, 2 = half speed
SEED     = 4                    # another number = another tree
FRAMES   = 120
# -----------------------------------------------------------------------------
R = random.Random(SEED); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

def material(name, color, rough, glow=0, bumpy=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = glow
    if bumpy:
        co = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (30, 30, 6)
        no = n.nodes.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value = 8; bu = n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .02
        n.links.new(co.outputs['Object'], mp.inputs[0]); n.links.new(mp.outputs[0], no.inputs[0]); n.links.new(no.outputs[0], bu.inputs['Height']); n.links.new(bu.outputs[0], b.inputs['Normal'])
    return m
bark = material('bark', BARK, .85, bumpy=True); green = material('green', YOURS, .5); red = material('red', TEAMMATE, .5); bead = material('bead', (1, .35, .05), .2, 3); floor_m = material('floor', (.006, .018, .02), .55)

class Shape:
    """a list of points and faces that becomes one object"""
    def __init__(s): s.v, s.f, s.m = [], [], []
    def tube(s, path, r0, r1, mat, sides=14):
        """a branch: rings along a path, thinner towards the end"""
        first = len(s.v); n = len(path)
        for i, p in enumerate(path):
            d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); a = d.cross(Vector((0, 1, .1))).normalized(); b = d.cross(a); r = r0 + (r1 - r0) * i / (n - 1)
            s.v += [p + (a * math.cos(6.2832 * k / sides) + b * math.sin(6.2832 * k / sides)) * r * (1 + .10 * math.sin(5 * 6.2832 * k / sides + i * .25)) for k in range(sides)]
        for i in range(n - 1): s.f += [[first + i * sides + k, first + i * sides + (k + 1) % sides, first + (i + 1) * sides + (k + 1) % sides, first + (i + 1) * sides + k] for k in range(sides)]; s.m += [mat] * sides
        s.f += [list(range(first, first + sides))[::-1], list(range(first + (n - 1) * sides, first + n * sides))]; s.m += [mat] * 2
    def leaf(s, at, size, mat):
        """a five pointed leaf, turned any way"""
        turn = Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(R.gauss(0, .7), 3, 'X') @ Matrix.Rotation(R.gauss(0, .7), 3, 'Y'); first = len(s.v); s.v.append(at.copy())
        for k in range(11): a = -2.4 + 4.8 * k / 10; r = size * ((1 - abs(a) * .18) if k % 2 == 0 else .42); s.v.append(at + turn @ Vector((math.sin(a) * r, math.cos(a) * r, -.25 * r * r / size)))
        for k in range(10): s.f.append([first, first + 1 + k, first + 2 + k]); s.m.append(mat)
    def crown(s, at, size, mat):
        for _ in range(LEAVES): d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .5))); s.leaf(at + d * size * .5, R.uniform(.035, .06), mat)
    def ball(s, at, r, mat):
        first = len(s.v); n = 16
        for i in range(n + 1): s.v += [at + Vector((math.sin(math.pi * i / n) * math.cos(6.2832 * k / n), math.sin(math.pi * i / n) * math.sin(6.2832 * k / n), math.cos(math.pi * i / n))) * r for k in range(n)]
        for i in range(n): s.f += [[first + i * n + k, first + (i + 1) * n + k, first + (i + 1) * n + (k + 1) % n, first + i * n + (k + 1) % n] for k in range(n)]; s.m += [mat] * n
    def done(s, name, origin=Vector((0, 0, 0))):
        me = bpy.data.meshes.new(name); me.from_pydata([p - origin for p in s.v], [], s.f)
        for m in (bark, green, red, bead): me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.validate(); me.update(); o = bpy.data.objects.new(name, me); o.location = origin; sc.collection.objects.link(o); return o
BARK_, GREEN, RED, BEAD = 0, 1, 2, 3
trunk = lambda t: Vector((BEND * math.sin(t * 5.2), .05 * math.sin(t * 4), 1.5 * t))         # t = 0 at the ground, 1 at the top
part = lambda a, b, n=40: [trunk(a + (b - a) * i / n) for i in range(n + 1)]
def limb(s, start, to, r, leaf, size):
    """a side branch: leaves the trunk, bends up, ends in leaves"""
    p = [start.lerp(to, i / 14) + Vector((0, 0, -.10 * math.sin(math.pi * i / 14))) for i in range(15)]; s.tube(p, r, r * .35, BARK_, 10)
    for k in range(4): q = p[8 + k * 2]; e = q + Vector((R.gauss(0, .12), R.gauss(0, .12), R.uniform(.05, .18))); s.tube([q.lerp(e, i / 5) for i in range(6)], r * .3, r * .12, BARK_, 6); s.crown(e, size, leaf)

CUT = .66; low, top = Shape(), Shape()
low.tube(part(0, CUT), .105, .062, BARK_); top.tube(part(CUT, 1), .062, .03, BARK_)
for k in range(7): a = k * .9 + R.uniform(-.2, .2); e = Vector((math.cos(a) * .55, math.sin(a) * .55, -.02)); low.tube([Vector((0, 0, .16)).lerp(e, i / 12) + Vector((0, 0, .05 * math.sin(math.pi * i / 12))) for i in range(13)], .06, .008, BARK_, 8)
limb(low, trunk(.34), trunk(.34) + Vector((-.42, .05, .28)), .034, GREEN, .20); limb(low, trunk(.46), trunk(.46) + Vector((.40, .05, .28)), .034, GREEN, .20)
for d in ((-.42, .05, .22), (.42, .02, .20), (.05, -.20, .30), (0, .25, .28)): limb(top, trunk(.90), trunk(.90) + Vector(d), .024, RED, .20)
for t in (.16, .28, .40, .52): low.ball(trunk(t) + Vector((0, -.088 + t * .03, 0)), .02, BEAD)
for t in (.72, .80): top.ball(trunk(t) + Vector((0, -.056, 0)), .018, BEAD)
stump = low.done('yours'); MIDDLE = trunk(.93); crown = top.done('teammate', MIDDLE)       # a falling thing turns around its middle, so its centre goes there
post = Shape(); post.tube(part(0, CUT - .06), .10, .05, BARK_); post = post.done('post'); post.hide_render = True      # an invisible, simple trunk for the physics

# ---- physics: the top is held in place, then let go with a small push --------
bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.collection = bpy.data.collections.new('bodies'); w.substeps_per_frame = 20; w.time_scale = 1.25 / SLOWMO; w.point_cache.frame_end = FRAMES
def body(o, kind, shape):
    w.collection.objects.link(o); b = o.rigid_body; b.type = kind; b.collision_shape = shape; b.friction = .8; b.restitution = .05; b.use_margin = True; b.collision_margin = .001; return b
b = body(crown, 'ACTIVE', 'CONVEX_HULL'); b.mass = 2; b.linear_damping = .1; b.angular_damping = .35; b.kinematic = True; b.keyframe_insert('kinematic', frame=SNAP); b.kinematic = False; b.keyframe_insert('kinematic', frame=SNAP + 1)
def lean(frame, x, y):
    """tip the top over around the place where it breaks"""
    crown.rotation_euler = (x, y, 0); crown.location = trunk(CUT) + crown.rotation_euler.to_matrix() @ (MIDDLE - trunk(CUT)); crown.keyframe_insert('rotation_euler', frame=frame); crown.keyframe_insert('location', frame=frame)
lean(SNAP - 14, 0, 0); lean(SNAP - 5, .05, .05); lean(SNAP, .26, .22); body(post, 'PASSIVE', 'CONVEX_HULL')
f = Shape(); f.v = [Vector(p) for p in ((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0), (-9, -9, -.4), (9, -9, -.4), (9, 9, -.4), (-9, 9, -.4))]; f.f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]; f.m = [0] * 6; ground = f.done('floor'); ground.hide_render = True; body(ground, 'PASSIVE', 'BOX')
side = [(-9, 0), (2, 0)] + [(2 + 2.5 * math.sin(a * .0982), 2.5 - 2.5 * math.cos(a * .0982)) for a in range(1, 17)] + [(4.5, 9)]      # the floor bends up into the wall, so there is no line
f = Shape(); f.v = [Vector((x, y, z)) for y, z in side for x in (-12, 12)]; f.f = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(side) - 1)]; f.m = [0] * len(f.f); f.done('backdrop').data.materials[0] = floor_m

# ---- light, camera, render ---------------------------------------------------
def area(at, to, power, color, size):
    d = bpy.data.lights.new('l', 'AREA'); d.energy, d.color, d.size = power, color, size; o = bpy.data.objects.new('l', d); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-2.4, -2.2, 3.2), (0, 0, .9), 210, (1, .84, .66), 1.2); area((2.6, 1.8, 2.6), (0, 0, .9), 170, (.45, .85, .9), 1.6); area((0, 1.6, 2.6), (0, 4.6, 1.7), 150, (.2, .75, .68), 1.5)
d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', d); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (.35, -6.1, 1.2); cam.rotation_euler = (Vector((.02, 0, .84)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); d.sensor_fit = 'VERTICAL'; d.lens = 43
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.008, .028, .03, 1)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 50, 30; r.use_motion_blur = True; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.frame_end = FRAMES
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):                          # use the graphics card if there is one
    try: prefs.compute_device_type = kind; prefs.get_devices()
    except TypeError: continue
    if any(x.type == kind for x in prefs.devices):
        for x in prefs.devices: x.use = x.type == kind
        sc.cycles.device = 'GPU'; break
want = range(1, FRAMES + 1) if 'all' in sys.argv else (1, SNAP + 14, SNAP + 75)
os.makedirs('frames', exist_ok=True)
for f in range(1, FRAMES + 1):
    sc.frame_set(f)                                                                # the physics has to run through every frame
    if f in want: r.filepath = os.path.abspath(f'frames/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('T', f, flush=True)
