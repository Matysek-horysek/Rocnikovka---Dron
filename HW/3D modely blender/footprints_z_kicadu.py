# Vypise soucastky z .kicad_pcb do JSON pro build_pcb.py
# (ref, hodnota, poloha, natoceni, strana, footprint, 3D model, obrys z courtyardu).
# Pouziti:  python footprints_z_kicadu.py <deska.kicad_pcb> <vystup.json>
import json, math, re, sys


def parse(text):
    tok = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')
    stack, cur = [], []
    for m in tok.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append(cur); cur = []
        elif t == ')':
            done = cur; cur = stack.pop(); cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0]


def kids(node, name):
    return [n for n in node if isinstance(n, list) and n and n[0] == name]


def first(node, name):
    k = kids(node, name)
    return k[0] if k else None


pcb = parse(open(sys.argv[1], encoding='utf-8').read())
out = []
for fp in kids(pcb, 'footprint'):
    at = first(fp, 'at')
    x, y = float(at[1]), float(at[2])
    rot = float(at[3]) if len(at) > 3 else 0.0
    layer = first(fp, 'layer')[1]
    props = {p[1]: p[2] for p in kids(fp, 'property')}
    ref = props.get('Reference', '?')
    val = props.get('Value', '')
    attr = first(fp, 'attr')
    attrs = attr[1:] if attr else []
    models = [m[1] for m in kids(fp, 'model')
              if not first(m, 'hide') and 'hide' not in m]
    # obrys: courtyard, jinak fab, jinak pady (lokalni souradnice footprintu)
    pts = {}
    for kind in ('fp_line', 'fp_rect', 'fp_poly', 'fp_circle', 'fp_arc'):
        for g in kids(fp, kind):
            lay = first(g, 'layer')[1]
            p = []
            for key in ('start', 'end', 'mid', 'center'):
                n = first(g, key)
                if n:
                    p.append((float(n[1]), float(n[2])))
            pl = first(g, 'pts')
            if pl:
                p += [(float(q[1]), float(q[2])) for q in kids(pl, 'xy')]
            if kind == 'fp_circle' and len(p) == 2:
                (cx, cy), (ex, ey) = p
                r = math.hypot(ex - cx, ey - cy)
                p = [(cx - r, cy - r), (cx + r, cy + r)]
            pts.setdefault(lay.split('.')[1], []).extend(p)
    pads = []
    for pad in kids(fp, 'pad'):
        pa = first(pad, 'at'); sz = first(pad, 'size')
        px, py = float(pa[1]), float(pa[2])
        prot = (float(pa[3]) if len(pa) > 3 else 0.0) - rot
        sx, sy = float(sz[1]) / 2, float(sz[2]) / 2
        if abs(math.sin(math.radians(prot))) > 0.7:
            sx, sy = sy, sx
        pads += [(px - sx, py - sy), (px + sx, py + sy)]
    src = 'CrtYd' if pts.get('CrtYd') else ('Fab' if pts.get('Fab') else 'pady')
    P = pts.get(src) or pads
    bb = [min(p[0] for p in P), min(p[1] for p in P),
          max(p[0] for p in P), max(p[1] for p in P)] if P else None
    out.append(dict(ref=ref, val=val, x=x, y=y, rot=rot, layer=layer,
                    fp=first(fp, 'footprint')[1] if first(fp, 'footprint') else fp[1],
                    models=models, attrs=attrs, bbox=bb, bbox_src=src,
                    npads=len(kids(fp, 'pad'))))
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'footprintu')
