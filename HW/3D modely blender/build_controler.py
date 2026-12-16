# Sestaveni 3D modelu osazeneho ovladace (Dron_Controler) v Blenderu.
# Pouziti (z PowerShellu / Git Bash):
#   blender -b --factory-startup --python build_controler.py -- <Dron_Controler_kicad.glb> <footprints.json> <vystupni_slozka>
# GLB vyexportovany z KiCadu:  kicad-cli pcb export glb --user-origin 0x0mm --subst-models --no-dnp
#   --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask
# Souradnice: Blender X = KiCad x, Blender Y = -KiCad y (jednotky metry), horni strana desky z = 1,6 mm.

import bpy, sys, json, math, os
from mathutils import Vector

GLB, FP_JSON, OUT = sys.argv[-3], sys.argv[-2], sys.argv[-1]
MM = 0.001
TOP = 1.6 * MM          # horni plocha desky
BOT = -0.08 * MM        # spodni plocha desky (vcetne masky)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'

bpy.ops.import_scene.gltf(filepath=GLB)
fps = json.load(open(FP_JSON, encoding='utf-8-sig'))

# ---------------------------------------------------------------- kolekce
def coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

c_board = coll("Deska")
c_top = coll("Soucastky_horni")
c_bot = coll("Soucastky_spodni")
c_extra = coll("Doplnene_modely")

def move_to(o, c):
    for uc in list(o.users_collection):
        uc.objects.unlink(o)
    c.objects.link(o)

def bbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector([min(c[i] for c in cs) for i in range(3)]),
            Vector([max(c[i] for c in cs) for i in range(3)]))

# ------------------------------------------- pojmenovani podle oznaceni z KiCadu
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
comps, layers = [], []
for o in meshes:
    a, b = bbox(o)
    s = b - a
    # vrstvy desky (deska, maska, med, potisk): pres celou desku, nebo velke a ploche
    if s.x > 0.1 or (s.x > 0.02 and s.z < 1e-5):
        layers.append(o)
    else:
        comps.append((o, (a + b) / 2))

pairs = []
for f in fps:
    bot = f['layer'] == 'B.Cu'
    for o, c in comps:
        if bot != (c.z < 0):
            continue
        d = math.hypot(c.x / MM - f['x'], c.y / MM + f['y'])
        if d < 8:
            pairs.append((d, f['ref'], f['val'], o))
pairs.sort(key=lambda p: p[0])
used_o, used_f = set(), set()
for d, ref, val, o in pairs:
    if o.name in used_o or ref in used_f:
        continue
    used_o.add(o.name); used_f.add(ref)
    o.name = f"{ref} {val}"
for o, c in comps:
    move_to(o, c_bot if c.z < 0 else c_top)

def bsdf_of(m):
    return m.node_tree.nodes.get("Principled BSDF")

def classify(m):
    p = bsdf_of(m)
    col = p.inputs["Base Color"].default_value
    if p.inputs["Metallic"].default_value > 0.5:
        return "Med_zlacena_ENIG" if col[2] < 0.1 else "Med_pod_maskou"
    if col[0] > 0.9 and col[1] > 0.9:
        return "Potisk"
    if p.inputs["Alpha"].default_value < 1.0:
        return "Nepajiva_maska"
    return "Deska_FR4_jadro"

kinds = {m: classify(m) for o in layers for m in o.data.materials[:1]}
looks = {  # barva, alfa, drsnost, kovovost
    "Med_zlacena_ENIG": ((1.0, 0.78, 0.40), 1.0, 0.22, 1.0),
    "Med_pod_maskou":   ((0.10, 0.22, 0.10), 1.0, 0.45, 0.0),
    "Potisk":           ((0.92, 0.92, 0.90), 1.0, 0.60, 0.0),
    "Nepajiva_maska":   ((0.020, 0.090, 0.040), 1.0, 0.32, 0.0),
    "Deska_FR4_jadro":  ((0.30, 0.28, 0.16), 1.0, 0.60, 0.0),
}
done = set()
for o in layers:
    move_to(o, c_board)
    a, b = bbox(o)
    side = "_horni" if a.z > 0.5 * MM else ("_spodni" if b.z < 0.5 * MM else "")
    m = o.data.materials[0]
    k = kinds[m]
    o.name = k + side
    if m in done:
        continue
    col, alpha, rough, metal = looks[k]
    p = bsdf_of(m)
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Alpha"].default_value = alpha
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = 'DITHERED'
    m.name = "Mat_" + k + side
    done.add(m)

# ------------------------------------------------------------ materialy
def mat(name, color, metallic=0.0, rough=0.5, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return m

M_METAL = mat("Kov_cin", (0.80, 0.80, 0.82), 1.0, 0.25)
M_BLACK = mat("Plast_cerny", (0.02, 0.02, 0.02), 0.0, 0.45)
M_DGRAY = mat("Plast_tmave_sedy", (0.06, 0.06, 0.065), 0.0, 0.5)
M_FERRITE = mat("Ferit", (0.10, 0.10, 0.10), 0.2, 0.6)
M_BLUEPCB = mat("Modul_PCB_modra", (0.02, 0.12, 0.45), 0.0, 0.4)
M_GOLD = mat("Zlato", (1.0, 0.76, 0.35), 1.0, 0.2)
M_CAP = mat("Klobouk_joysticku", (0.015, 0.015, 0.015), 0.0, 0.7)

def shade(o):
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    except Exception:
        bpy.ops.object.shade_smooth()

# ----------------------------------------------------- doplnene modely
def place(o, ref_x, ref_y, c=c_extra, parent=None):
    o.location.x += ref_x * MM
    o.location.y += -ref_y * MM
    move_to(o, c)
    if parent:
        o.parent = parent
    return o

def box(name, x0, x1, y0, y1, z0, z1, material, bevel=0.15):
    """Kvadr v lokalnich mm souradnicich footprintu (y jako v KiCadu = dolu)."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.scale = ((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM)
    o.location = ((x0 + x1) / 2 * MM, -(y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel * MM
        mod.segments = 3
    o.data.materials.append(material)
    shade(o)
    return o

def cyl(name, x, y, r, z0, z1, material, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r * MM, depth=(z1 - z0) * MM, vertices=verts,
                                        location=(x * MM, -y * MM, (z0 + z1) / 2 * MM))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    shade(o)
    return o

def group(name, x, y, parts, c):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 5 * MM
    c.objects.link(e)
    e.location = (x * MM, -y * MM, 0)
    for p in parts:
        move_to(p, c)
        p.parent = e
    return e

z0 = 1.6   # mm, horni plocha desky

def joystick(ref, x, y):
    """SparkFun COM-09032 (PS2 thumb joystick) – podle footprintu."""
    p = []
    p.append(box("ramecek", -8.3, 8.3, -8.3, 8.3, z0, z0 + 11.0, M_METAL, 0.3))
    p.append(box("pot_V", -11.4, -7.95, -4.9, 4.9, z0, z0 + 9.5, M_DGRAY))
    p.append(box("pot_H", -6.0, 6.0, 7.9, 11.1, z0, z0 + 9.5, M_DGRAY))
    p.append(box("tlacitko", -5.45, 5.45, -14.3, -8.0, z0, z0 + 4.0, M_BLACK))
    p.append(cyl("pot_V_osa", -9.7, 0, 1.2, z0 + 9.5, z0 + 10.5, M_METAL))
    dome = cyl("kopule", 0, 0, 6.0, z0 + 11.0, z0 + 13.0, M_BLACK)
    p.append(dome)
    p.append(cyl("packa", 0, 0, 2.0, z0 + 13.0, z0 + 24.0, M_BLACK))
    cap = cyl("klobouk", 0, 0, 11.0, z0 + 24.0, z0 + 28.5, M_CAP, 64)
    m = cap.modifiers.new("Bevel", 'BEVEL'); m.width = 1.5 * MM; m.segments = 5
    p.append(cap)
    for o in p:
        o.name = f"{ref}_{o.name}"
    return group(f"{ref} COM-09032 (joystick)", x, y, p, c_extra)

def e28(ref, x, y):
    """Ebyte E28-2G4M12SX – rozmery podle obrysu ve footprintu."""
    p = []
    p.append(box("pcb", -0.3, 14.7, -2.69, 15.11, z0, z0 + 0.8, M_BLUEPCB, 0.05))
    p.append(box("stineni", 1.6, 12.8, -1.6, 9.5, z0 + 0.8, z0 + 2.6, M_METAL, 0.2))
    p.append(cyl("ipex", 11.5, 12.6, 1.0, z0 + 0.8, z0 + 2.0, M_GOLD))
    for i in range(7):
        p.append(box(f"kast_L{i}", -0.4, 0.6, i * 1.27 - 0.4, i * 1.27 + 0.4, z0, z0 + 0.82, M_GOLD, 0))
        p.append(box(f"kast_P{i}", 13.8, 14.8, i * 1.27 - 0.42, i * 1.27 + 0.38, z0, z0 + 0.82, M_GOLD, 0))
    for o in p:
        o.name = f"{ref}_{o.name}"
    return group(f"{ref} E28-2G4M12SX (radio SX1280)", x, y, p, c_extra)

def slide(ref, x, y):
    """Posuvny vypinac SK12D07VG4 (packa smerem k okraji desky)."""
    p = []
    p.append(box("telo", -4.3, 4.3, -1.8, 1.8, z0, z0 + 3.6, M_BLACK))
    p.append(box("plech", -4.4, 4.4, 1.8, 2.2, z0, z0 + 3.8, M_METAL, 0.05))
    p.append(box("packa", -0.75, 0.75, 2.2, 6.2, z0 + 1.0, z0 + 2.5, M_BLACK, 0.2))
    for o in p:
        o.name = f"{ref}_{o.name}"
    return group(f"{ref} SK12D07VG4 (vypinac)", x, y, p, c_extra)

def bottom_box(name, x, y, sx, sy, h, material, c=c_bot):
    o = box(name, -sx / 2, sx / 2, -sy / 2, sy / 2, BOT / MM - h, BOT / MM, material, 0.1)
    return group(name, x, y, [o], c)

f = {d['ref']: d for d in fps}
joystick("U7", f['U7']['x'], f['U7']['y'])
joystick("U8", f['U8']['x'], f['U8']['y'])
e28("U6", f['U6']['x'], f['U6']['y'])
slide("U3", f['U3']['x'], f['U3']['y'])
bottom_box("L1 2.2uH (NR4018)", f['L1']['x'], f['L1']['y'], 4.0, 4.0, 1.8, M_FERRITE)
bottom_box("U1 BQ24072RGT (VQFN-16)", f['U1']['x'], f['U1']['y'], 3.0, 3.0, 0.9, M_BLACK)

# ------------------------------------------------ vycentrovani na pocatek
deska = bpy.data.objects["Deska_FR4_jadro"]
a, b = bbox(deska)
center = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, 0))
for o in bpy.data.objects:
    if o.parent is None and o.type in ('MESH', 'EMPTY'):
        o.location -= center

# ------------------------------------------------------ svetla, kamera
world = bpy.data.worlds.new("Svet")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.57, 0.65, 1)
bg.inputs["Strength"].default_value = 0.35

def light(name, kind, loc, energy, size=None, rot=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    if size and kind == 'AREA':
        d.size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    return o

key = light("Svetlo_hlavni", 'AREA', (0.10, -0.12, 0.25), 3.0, 0.25)
fill = light("Svetlo_doplnkove", 'AREA', (-0.20, 0.05, 0.15), 1.0, 0.3)
rim = light("Svetlo_zadni", 'AREA', (0.0, 0.25, 0.12), 1.5, 0.2)
for l in (key, fill, rim):
    t = l.constraints.new('TRACK_TO')
    tgt = bpy.data.objects.new("cil_" + l.name, None)
    scene.collection.objects.link(tgt)
    t.target = tgt

cam_d = bpy.data.cameras.new("Kamera")
cam_d.lens = 50
cam_d.clip_start = 0.001
cam = bpy.data.objects.new("Kamera", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam
target = bpy.data.objects.new("Kamera_cil", None)
scene.collection.objects.link(target)
tc = cam.constraints.new('TRACK_TO')
tc.target = target

try:
    scene.render.engine = 'BLENDER_EEVEE'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'

views = {
    "iso": (0.13, -0.17, 0.14),
    "horni": (0.0, -0.001, 0.32),
    "spodni": (0.0, 0.001, -0.32),
    "detail": (0.05, -0.10, 0.07),
}
os.makedirs(OUT, exist_ok=True)
for name, loc in views.items():
    cam.location = loc
    target.location = (0.0, 0.0, 0.0) if name != "detail" else (0.0, -0.01, 0.0)
    if name == "spodni":
        key.location = (0.10, 0.12, -0.25); fill.location = (-0.2, -0.05, -0.15); rim.location = (0, -0.25, -0.12)
    else:
        key.location = (0.10, -0.12, 0.25); fill.location = (-0.2, 0.05, 0.15); rim.location = (0, 0.25, 0.12)
    scene.render.filepath = os.path.join(OUT, f"Dron_Controler_{name}.png")
    bpy.ops.render.render(write_still=True)

cam.location = views["iso"]; target.location = (0, 0, 0)
key.location = (0.10, -0.12, 0.25); fill.location = (-0.2, 0.05, 0.15); rim.location = (0, 0.25, 0.12)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Dron_Controler.blend"))
print("HOTOVO", len(bpy.data.objects), "objektu")
