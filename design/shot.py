import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
for f in ('kit.py', 'body.py', 'limbs.py'): exec(open(os.path.join(HERE, f), encoding='utf8').read())
args = sys.argv[sys.argv.index('--')+1:]; scale = float(args[0]); which = args[1:]
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48 if scale < 1 else 160; sc.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: pr.compute_device_type = t; pr.get_devices(); break
        except Exception: pass
    for d in pr.devices: d.use = d.type != 'CPU'
    if any(d.type != 'CPU' for d in pr.devices): sc.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = (.55, .6, .68, 1); bg.inputs[1].default_value = .45
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print(e)
LIGHTS = []
def area(loc, size, e, c):
    l = bpy.data.lights.new('lamp', 'AREA'); l.energy = e; l.size = size; l.color = c
    o = bpy.data.objects.new('lamp', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V((0, 0, 95))-V(loc)).to_track_quat('-Z', 'Y').to_euler(); LIGHTS.append(o)
me = bpy.data.meshes.new('f'); q = 3000
cy = [(-900, 0), (350, 0)]+[(350+400*math.sin(rad(a)), 400-400*math.cos(rad(a))) for a in range(6, 91, 6)]+[(750, 2500)]
me.from_pydata([(x, y, z) for y, z in cy for x in (-q, q)], [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(cy)-1)]); me.shade_smooth()
FL = bpy.data.objects.new('FLOOR', me); sc.collection.objects.link(FL); mat('floor', (.32, .34, .37), .7); me.materials.append(MAT['floor'])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 9000; cam.data.sensor_fit = 'VERTICAL'
def look(az, el, dist, tgt, lens):
    a, e = rad(az), rad(el); FL.rotation_euler.z = a; t = V(tgt)
    cam.location = t+V((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))*dist
    cam.rotation_euler = (t-cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    while LIGHTS: bpy.data.objects.remove(LIGHTS.pop())
    for da, z, d, s, en, c in ((-45, 330, 330, 160, 1.5e6, (1, .96, .9)), (60, 170, 360, 220, .45e6, (.8, .88, 1)), (160, 280, 320, 120, 2.2e6, (.75, .85, 1)), (-140, 200, 330, 90, 1.2e6, (1, .8, .6))):
        q = a+rad(da); area((math.sin(q)*d, -math.cos(q)*d, z), s, en, c)
def low():
    bpy.context.view_layer.update()
    zs = [min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('sole')]
    FL.location.z = min(zs); print('sole z', zs, 'butt', min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.name == 'lance_butt' for v in o.data.vertices))
C = (0, 0, 96)
S = {'front': (NEUTRAL, 0, 3, 900, C, 85, 1000, 1200), 'side': (NEUTRAL, 90, 3, 900, C, 85, 1000, 1200), 'back': (NEUTRAL, 180, 3, 900, C, 85, 1000, 1200),
     'hero': (HERO, 24, 4, 900, (0, 0, 116), 76, 1200, 1500), 'heroback': (HERO, 205, 12, 900, (0, 0, 116), 76, 1200, 1500),
     'bust': (HERO, 20, 2, 420, (0, -4, 146), 95, 1300, 1200), 'legs': (HERO, 28, 6, 480, (0, 0, 44), 85, 1300, 1200)}
for n in which:
    p, az, el, d, t, l, W, H = S[n]; pose(p); low(); look(az, el, d, t, l)
    sc.render.resolution_x = int(W*scale); sc.render.resolution_y = int(H*scale)
    sc.render.filepath = os.path.join(HERE, n+'.png'); bpy.ops.render.render(write_still=True)

def ext(n):
    return [(o.matrix_world @ v.co).z for o in bpy.data.objects if o.name.split('.')[0] == n for v in o.data.vertices]
pose(NEUTRAL); low(); f0 = FL.location.z
print('SIZE helmet', max(ext('brow'))-f0, 'crest', max(ext('crest_plume'))-f0)
if scale >= 1:
    pose(HERO); low()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'knight.blend'))
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name[:3] != 'CUT' and o.name != 'FLOOR': o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'knight.glb'), use_selection=True, export_apply=True, export_animations=False)
