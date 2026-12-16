# Sestaveni 3D modelu osazene desky (FC / ESC / GPS) v Blenderu z exportu KiCadu.
# Pouziti:
#   blender -b --factory-startup --python build_pcb.py -- <deska_kicad.glb> <footprints.json> <jmeno> <vystupni_slozka>
#   <jmeno> = Dron_FC | Dron_ESC | Dron_GPS   (urcuje, ktere chybejici modely se doplni)
# GLB z KiCadu:  kicad-cli pcb export glb --user-origin 0x0mm --subst-models --no-dnp
#   --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask
# JSON se soucastkami:  python footprints_z_kicadu.py <deska.kicad_pcb> <footprints.json>
# Souradnice: Blender X = KiCad x, Blender Y = -KiCad y (metry), horni strana desky z = 1,6 mm.

import bpy, sys, json, math, os
from mathutils import Vector

GLB, FP_JSON, NAME, OUT = sys.argv[-4:]
MM = 0.001
TOP = 1.6 * MM
BOT = -0.08 * MM

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'

bpy.ops.import_scene.gltf(filepath=GLB)
fps = json.load(open(FP_JSON, encoding='utf-8-sig'))
F = {f['ref']: f for f in fps}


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


# ------------------------------------------- vrstvy desky x soucastky
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
sizes = {o.name: bbox(o) for o in meshes}
maxw = max((b - a).x for a, b in sizes.values())
maxh = max((b - a).y for a, b in sizes.values())
comps, layers = [], []
for o in meshes:
    a, b = sizes[o.name]
    s = b - a
    if s.z < 1e-5 or s.x > 0.7 * maxw or s.y > 0.7 * maxh:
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


looks = {  # barva, alfa, drsnost, kovovost
    "Med_zlacena_ENIG": ((1.0, 0.78, 0.40), 1.0, 0.22, 1.0),
    "Med_pod_maskou":   ((0.10, 0.22, 0.10), 1.0, 0.45, 0.0),
    "Potisk":           ((0.92, 0.92, 0.90), 1.0, 0.60, 0.0),
    "Nepajiva_maska":   ((0.020, 0.090, 0.040), 1.0, 0.32, 0.0),
    "Deska_FR4_jadro":  ((0.30, 0.28, 0.16), 1.0, 0.60, 0.0),
}
kinds = {m: classify(m) for o in layers for m in o.data.materials[:1]}
done = set()
for o in layers:
    move_to(o, c_board)
    a, b = bbox(o)
    side = "_horni" if a.z > 0.5 * MM else ("_spodni" if b.z < 0.5 * MM else "")
    if not o.data.materials:
        continue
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
def mat(name, color, metallic=0.0, rough=0.5):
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
M_GREENPCB = mat("Modul_PCB_zelena", (0.02, 0.15, 0.05), 0.0, 0.4)
M_GOLD = mat("Zlato", (1.0, 0.76, 0.35), 1.0, 0.2)
M_COPPER = mat("Manganin_bocnik", (0.85, 0.55, 0.35), 1.0, 0.3)
M_CERAMIC = mat("Keramika_anteny", (0.85, 0.80, 0.65), 0.0, 0.5)
M_SILVER = mat("Stribro", (0.95, 0.95, 0.95), 1.0, 0.15)
M_MARK = mat("Oznaceni_pin1", (0.6, 0.6, 0.6), 0.0, 0.5)
M_RED = mat("Izolace_cervena", (0.6, 0.02, 0.02), 0.0, 0.4)
M_WIRE_BLK = mat("Izolace_cerna", (0.015, 0.015, 0.015), 0.0, 0.4)


def shade(o):
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    except Exception:
        bpy.ops.object.shade_smooth()


# Doplnene modely se kresli v lokalnich mm souradnicich footprintu (x vpravo,
# y dolu jako v KiCadu, z = 0 na povrchu desky smerem od desky).
def box(name, x0, x1, y0, y1, z0, z1, material, bevel=0.1):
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


def cyl(name, x, y, r, z0, z1, material, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r * MM, depth=(z1 - z0) * MM, vertices=verts,
                                        location=(x * MM, -y * MM, (z0 + z1) / 2 * MM))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    shade(o)
    return o


def part(ref, label, parts):
    """Seskupi dily pod prazdny objekt umisteny a natoceny podle footprintu."""
    f = F[ref]
    bottom = f['layer'] == 'B.Cu'
    e = bpy.data.objects.new(f"{ref} {label}", None)
    e.empty_display_size = 3 * MM
    (c_bot if bottom else c_extra).objects.link(e)
    e.location = (f['x'] * MM, -f['y'] * MM, BOT if bottom else TOP)
    e.rotation_euler = (math.pi if bottom else 0.0, 0.0, math.radians(f['rot']) * (-1 if bottom else 1))
    for p in parts:
        p.name = f"{ref}_{p.name}"
        move_to(p, c_bot if bottom else c_extra)
        p.parent = e
    return e


# ---------------------------------------------- typicke pouzdra
def ic_body(w, l, h, pin1=(None, None)):
    p = [box("pouzdro", -w / 2, w / 2, -l / 2, l / 2, 0.02, h, M_BLACK, 0.08)]
    if pin1[0] is not None:
        p.append(cyl("pin1", pin1[0], pin1[1], 0.25, h, h + 0.01, M_MARK, 16))
    return p


def qfn(ref, label, w, l, h, npins_side, pitch):
    p = ic_body(w, l, h, (-w / 2 + 0.6, -l / 2 + 0.6))
    for i in range(npins_side):
        o = (i - (npins_side - 1) / 2) * pitch
        p.append(box(f"pad_L{i}", -w / 2 - 0.02, -w / 2 + 0.35, o - 0.12, o + 0.12, 0, 0.2, M_METAL, 0))
        p.append(box(f"pad_P{i}", w / 2 - 0.35, w / 2 + 0.02, o - 0.12, o + 0.12, 0, 0.2, M_METAL, 0))
        p.append(box(f"pad_H{i}", o - 0.12, o + 0.12, -l / 2 - 0.02, -l / 2 + 0.35, 0, 0.2, M_METAL, 0))
        p.append(box(f"pad_D{i}", o - 0.12, o + 0.12, l / 2 - 0.35, l / 2 + 0.02, 0, 0.2, M_METAL, 0))
    return part(ref, label, p)


def gull(ref, label, w, l, h, pins_left, pins_right, pitch, span, lead_w=0.42):
    """Pouzdro s vyvody do stran (SOIC, SOT-23). w = sirka tela ve smeru vyvodu."""
    p = ic_body(w, l, h, (-w / 2 + 0.5, -l / 2 + 0.5))
    for side, n in ((-1, pins_left), (1, pins_right)):
        for i in range(n):
            o = (i - (n - 1) / 2) * pitch
            x_in, x_out = side * w / 2, side * span / 2
            p.append(box(f"vyvod_{'LP'[side > 0]}{i}", min(x_in, x_out), max(x_in, x_out),
                         o - lead_w / 2, o + lead_w / 2, 0, 0.2, M_METAL, 0))
            x_mid = side * (w / 2 + 0.25)
            p.append(box(f"vyvod_ohyb_{'LP'[side > 0]}{i}", min(x_in, x_mid), max(x_in, x_mid),
                         o - lead_w / 2, o + lead_w / 2, 0.0, h * 0.55, M_METAL, 0))
    return part(ref, label, p)


def sot23_5(ref, label):
    # 3 vyvody na jedne strane, 2 na druhe (piny 1-3 vlevo, 4-5 vpravo)
    p = ic_body(1.6, 2.9, 1.1, (-0.4, -1.0))
    for i, o in enumerate((-0.95, 0, 0.95)):
        p.append(box(f"vyvod_L{i}", -1.4, -0.8, o - 0.2, o + 0.2, 0, 0.15, M_METAL, 0))
    for i, o in enumerate((-0.95, 0.95)):
        p.append(box(f"vyvod_P{i}", 0.8, 1.4, o - 0.2, o + 0.2, 0, 0.15, M_METAL, 0))
    return part(ref, label, p)


def soic8(ref, label):
    # telo 3,9 x 4,9 mm, rozteč 1,27 mm, vyvody pres 6,0 mm (osa x = smer vyvodu)
    return gull(ref, label, 3.9, 4.9, 1.65, 4, 4, 1.27, 6.0)


def srp7028(ref, label):
    p = [box("telo", -3.65, 3.65, -3.3, 3.3, 0, 2.8, M_FERRITE, 0.3)]
    p.append(cyl("cívka_odrazka", 0, 0, 2.3, 2.8, 2.82, M_DGRAY, 48))
    p.append(box("vyvod_1", -3.7, -2.2, -2.6, 2.6, 0, 0.12, M_METAL, 0))
    p.append(box("vyvod_2", 2.2, 3.7, -2.6, 2.6, 0, 0.12, M_METAL, 0))
    return part(ref, label, p)


def e28(ref):
    """Ebyte E28-2G4M12SX – stejny modul jako na ovladaci."""
    p = []
    p.append(box("pcb", -0.3, 14.7, -2.69, 15.11, 0, 0.8, M_BLUEPCB, 0.05))
    p.append(box("stineni", 1.6, 12.8, -1.6, 9.5, 0.8, 2.6, M_METAL, 0.2))
    p.append(cyl("ipex", 11.5, 12.6, 1.0, 0.8, 2.0, M_GOLD))
    for i in range(7):
        p.append(box(f"kast_L{i}", -0.4, 0.6, i * 1.27 - 0.4, i * 1.27 + 0.4, 0, 0.82, M_GOLD, 0))
        p.append(box(f"kast_P{i}", 13.8, 14.8, i * 1.27 - 0.42, i * 1.27 + 0.38, 0, 0.82, M_GOLD, 0))
    return part(ref, "E28-2G4M12SX (radio SX1280)", p)


def sam_m10q(ref):
    """u-blox SAM-M10Q: 15,5 x 15,5 x 6,3 mm, keramicka patch anténa nahore."""
    p = []
    p.append(box("pcb", -7.75, 7.75, -7.75, 7.75, 0, 0.9, M_GREENPCB, 0.05))
    p.append(box("stineni", -7.6, 7.6, -7.6, 7.6, 0.9, 2.5, M_METAL, 0.15))
    p.append(box("anténa_keramika", -7.5, 7.5, -7.5, 7.5, 2.5, 6.2, M_CERAMIC, 0.3))
    p.append(box("anténa_stribro", -5.5, 5.5, -5.5, 5.5, 6.2, 6.3, M_SILVER, 0.05))
    p.append(cyl("anténa_napajeni", 1.2, 1.2, 0.5, 6.3, 6.35, M_SILVER, 16))
    return part(ref, "SAM-M10Q (GPS)", p)


def bvr_shunt(ref, label):
    """Bocnik Isabellenhuette BVR 4026 – kovovy pasek s ohnutymi konci."""
    p = [box("pasek", -5.1, 5.1, -3.25, 3.25, 0.6, 1.1, M_COPPER, 0.1)]
    p.append(box("konec_1", -5.1, -3.8, -3.25, 3.25, 0, 1.1, M_METAL, 0.1))
    p.append(box("konec_2", 3.8, 5.1, -3.25, 3.25, 0, 1.1, M_METAL, 0.1))
    return part(ref, label, p)


def battery_wires(ref):
    """Napajeci draty 12 AWG: pad 1 = +BATT (cerveny), pad 2 = GND (cerny)."""
    p = []
    for i, (x, m) in enumerate(((0.0, M_RED), (12.0, M_WIRE_BLK))):
        p.append(cyl(f"cin_{i + 1}", x, 0, 2.2, 0, 0.8, M_METAL))
        p.append(cyl(f"drat_{i + 1}", x, 0, 1.6, 0.8, 9.0, m))
    return part(ref, "XT60 kabel (+BATT / GND)", p)


EXTRA = {
    "Dron_FC": lambda: [
        e28("U7"),
        qfn("U5", "ICM-42688-P (LGA-14, 2,5x3 mm)", 2.5, 3.0, 0.97, 0, 0.5),
        sot23_5("IC1", "RT9080-33GJ5 (SOT-23-5)"),
        soic8("U1", "TPS54331D (SOIC-8)"),
        srp7028("L1", "6.8uH SRP7028A"),
    ],
    "Dron_ESC": lambda: [
        *[qfn(r, "FD6288Q (QFN-24 4x4)", 4.0, 4.0, 0.9, 6, 0.5) for r in ("U5", "U7", "U10", "U12")],
        soic8("U2", "TPS54331D (SOIC-8)"),
        srp7028("L1", "22uH SRP7028A"),
        bvr_shunt("R3", "0.25m BVR4026 (bocnik)"),
        battery_wires("J2"),
    ],
    "Dron_GPS": lambda: [
        sam_m10q("U1"),
        sot23_5("IC1", "RT9080-33GJ5 (SOT-23-5)"),
    ],
}
EXTRA[NAME]()

# ------------------------------------------------ vycentrovani na pocatek
core = [o for o in c_board.objects if o.name.startswith("Deska_FR4_jadro")]
a, b = bbox(core[0] if core else max(layers, key=lambda o: (bbox(o)[1] - bbox(o)[0]).x))
center = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, 0))
size = max(b.x - a.x, b.y - a.y)
for o in bpy.data.objects:
    if o.parent is None and o.type in ('MESH', 'EMPTY'):
        o.location -= center

# ------------------------------------------------------ svetla, kamera
k = size / 0.125      # meritko vuci ovladaci (~125 mm)
world = bpy.data.worlds.new("Svet")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.57, 0.65, 1)
bg.inputs["Strength"].default_value = 0.35


def light(name, energy, lsize):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy * k * k
    d.size = lsize * k
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    t = o.constraints.new('TRACK_TO')
    tgt = bpy.data.objects.new("cil_" + name, None)
    scene.collection.objects.link(tgt)
    t.target = tgt
    return o


key = light("Svetlo_hlavni", 3.0, 0.25)
fill = light("Svetlo_doplnkove", 1.0, 0.3)
rim = light("Svetlo_zadni", 1.5, 0.2)


def lights(sign):
    key.location = Vector((0.10, -0.12 * sign, 0.25 * sign)) * k
    fill.location = Vector((-0.20, 0.05 * sign, 0.15 * sign)) * k
    rim.location = Vector((0.0, 0.25 * sign, 0.12 * sign)) * k


cam_d = bpy.data.cameras.new("Kamera")
cam_d.lens = 50
cam_d.clip_start = 0.001
cam = bpy.data.objects.new("Kamera", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam
target = bpy.data.objects.new("Kamera_cil", None)
scene.collection.objects.link(target)
cam.constraints.new('TRACK_TO').target = target

try:
    scene.render.engine = 'BLENDER_EEVEE'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
vts = [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items]
scene.view_settings.view_transform = 'AgX' if 'AgX' in vts else 'Filmic'

views = {
    "iso": ((0.13, -0.17, 0.14), 1),
    "horni": ((0.0, -0.001, 0.32), 1),
    "spodni": ((0.0, 0.001, -0.32), -1),
    "detail": ((0.05, -0.10, 0.07), 1),
}
os.makedirs(OUT, exist_ok=True)
for name, (loc, sign) in views.items():
    cam.location = Vector(loc) * k
    target.location = (0, 0, 0) if name != "detail" else (0, -0.01 * k, 0)
    lights(sign)
    scene.render.filepath = os.path.join(OUT, f"{NAME}_{name}.png")
    bpy.ops.render.render(write_still=True)

cam.location = Vector(views["iso"][0]) * k
target.location = (0, 0, 0)
lights(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{NAME}.blend"))
print("HOTOVO", NAME, len(bpy.data.objects), "objektu, deska", round(size * 1000, 1), "mm")
