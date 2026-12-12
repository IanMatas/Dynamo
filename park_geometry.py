"""The Healing Garden: Ajman neighbourhood park concept geometry, in metres.

Standard library only. Shared by the Dynamo/Revit node and the offline plan renderer.
Local axes: +X runs along the plot's long side towards the eastern road; +Y points to the
Sheikh Mohammed bin Rashid Al Maktoum Road frontage (north side of the site plan).
On site, +X bears about 110.7 degrees: the plot is turned ~20.7 degrees clockwise from east.
The default plot size (~250 x 140 m) is estimated from map data around 25.420189, 55.534366;
confirm it against the official affection plan and adjust Length/Width.
"""
import math

DEFAULT_LENGTH = 250.0
DEFAULT_WIDTH = 140.0
X_AXIS_BEARING_DEG = 110.7
N_LOOP = 360

# Material name -> (RGB, transparency %). Order fixes the generated element order.
MATERIALS = [
    ('Buffer planting', (128, 160, 92), 0),
    ('Site ground (sand & mulch)', (226, 212, 182), 0),
    ('Running track', (196, 108, 82), 0),
    ('Cycle & service lane', (96, 124, 146), 0),
    ('Plaza paving', (214, 204, 184), 0),
    ('Yang paving (white limestone)', (243, 239, 229), 0),
    ('Yin paving (black basalt)', (46, 46, 48), 0),
    ('Lawn', (150, 190, 100), 0),
    ('Planting mound', (100, 142, 76), 0),
    ('Court', (63, 124, 140), 0),
    ('Court apron', (184, 178, 166), 0),
    ('Play surface', (240, 190, 70), 0),
    ('Play equipment', (226, 96, 70), 0),
    ('Fitness surface', (82, 120, 170), 0),
    ('Water', (110, 180, 205), 40),
    ('Building', (238, 232, 220), 0),
    ('Shade structure', (250, 250, 247), 0),
    ('Art wall', (180, 92, 138), 0),
    ('Sculpture', (192, 158, 98), 0),
    ('Amphitheatre seating', (200, 186, 160), 0),
    ('Signage', (52, 110, 64), 0),
    ('Tree trunk', (109, 83, 64), 0),
    ('Tree canopy', (88, 128, 68), 0),
    ('Palm canopy', (125, 154, 60), 0),
]

# Name -> (botanical name, role, crown radius m, height m, palm?)
SPECIES = {
    'Ghaf': ('Prosopis cineraria', 'UAE national tree; native, deep-rooted shade', 5.0, 8.0, False),
    'Sidr': ('Ziziphus spina-christi', 'native shade tree, salt tolerant', 4.0, 7.0, False),
    'Samr': ('Vachellia tortilis', 'native umbrella acacia', 4.5, 6.0, False),
    'Athel': ('Tamarix aphylla', 'native windbreak and noise screen', 3.5, 8.0, False),
    'Neem': ('Azadirachta indica', 'dense, thornless shade for play/family areas', 5.0, 9.0, False),
    'Date palm': ('Phoenix dactylifera', 'heritage palm for gateways and avenues', 3.5, 8.0, True),
}

ZONE_COLOURS = {'Quiet': '#d64545', 'Activities': '#3f7fd6',
                'Family': '#c86fb4', 'Kids play': '#f2c230'}


# ---------------------------------------------------------------- 2D helpers
def _resample(pts, count, closed=True):
    loop = list(pts) + [pts[0]] if closed else list(pts)
    cum = [0.0]
    for a, b in zip(loop, loop[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total, out, j = cum[-1], [], 0
    for i in range(count):
        s = total * i / count if closed else total * i / (count - 1)
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = (s - cum[j]) / seg if seg else 0.0
        a, b = loop[j], loop[j + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _catmull(points, closed=False, step=0.5):
    pts, out = list(points), []
    n = len(pts)
    for i in range(n if closed else n - 1):
        p0 = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        p1, p2 = pts[i % n], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed else pts[min(i + 2, n - 1)]
        k = max(2, int(math.ceil(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step)))
        for j in range(k):
            t = j / float(k)
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t
                                    + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3)
                             for a in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def _normals(pts, closed):
    """Unit left normals (inward for a counter-clockwise loop)."""
    n, res = len(pts), []
    for i in range(n):
        a = pts[i - 1] if closed else pts[max(i - 1, 0)]
        b = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        d = math.hypot(tx, ty)
        res.append((-ty / d, tx / d))
    return res


def _offset(pts, normals, d):
    return [(p[0] + nx * d, p[1] + ny * d) for p, (nx, ny) in zip(pts, normals)]


def _rounded_rect(hx, hy, r, count):
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (r - hx, hy - r, 90),
                       (r - hx, r - hy, 180), (hx - r, r - hy, 270)):
        for k in range(17):
            a = math.radians(a0 + 90.0 * k / 16)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return _resample(pts, count)


def _superellipse(a, b, n, count):
    raw = []
    for i in range(2000):
        t = 2 * math.pi * i / 2000
        c, s = math.cos(t), math.sin(t)
        raw.append((a * math.copysign(abs(c) ** (2.0 / n), c),
                    b * math.copysign(abs(s) ** (2.0 / n), s)))
    return _resample(raw, count)


def _ellipse(cx, cy, rx, ry, rot=0.0, n=48):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def _rect(cx, cy, w, d):
    return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2),
            (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]


def _arc_band(cx, cy, r0, r1, a0, a1, n=24):
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return ([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)) for a in angs]
            + [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)) for a in reversed(angs)])


def _area(poly):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def _inside(p, poly):
    x, y, hit = p[0], p[1], False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            hit = not hit
    return hit


def _yin_yang_half(cx, cy, radius, rot_deg):
    """Light half of a yin-yang disc (rotate 180 degrees for the dark half), CCW."""
    r, h, pts = radius, radius / 2.0, []
    for i in range(48):                      # big arc, right side, top -> bottom
        a = math.radians(90 - 180.0 * i / 48)
        pts.append((r * math.cos(a), r * math.sin(a)))
    for i in range(24):                      # lower small circle, right side, up to centre
        a = math.radians(-90 + 180.0 * i / 24)
        pts.append((h * math.cos(a), -h + h * math.sin(a)))
    for i in range(24):                      # upper small circle, left side, up to top
        a = math.radians(-90 - 180.0 * i / 24)
        pts.append((h * math.cos(a), h + h * math.sin(a)))
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
    return pts[::-1] if _area(pts) < 0 else pts


# ---------------------------------------------------------------- the plan
def build_plan(length=DEFAULT_LENGTH, width=DEFAULT_WIDTH):
    """Return the 2D landscape plan: features, trees, markings, labels, zones, gates."""
    for v in (length, width):
        if not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError('Length and width must be finite numbers.')
    if not 220 <= length <= 300:
        raise ValueError('Plot length must be 220 to 300 m.')
    if not 120 <= width <= 170:
        raise ValueError('Plot width must be 120 to 170 m.')
    hx, hy = length / 2.0, width / 2.0
    sx, sy = length / DEFAULT_LENGTH, width / DEFAULT_WIDTH

    def S(x, y):
        return (x * sx, y * sy)

    features, obstacles, lines, labels, paths = [], [], [], [], {}

    def add(material, z0, z1, **shape):
        shape.update(material=material, z0=z0, z1=z1)
        features.append(shape)

    # Perimeter: native tree buffer, wavy running track, cycling + service-cart lane.
    plot = _rounded_rect(hx, hy, 18.0, N_LOOP)
    base0 = _superellipse(hx - 9.5, hy - 9.5, 5.0, N_LOOP)
    wave = [1.5 * math.sin(2 * math.pi * 7 * i / N_LOOP) for i in range(N_LOOP)]
    base = [(p[0] + n[0] * w, p[1] + n[1] * w)
            for p, n, w in zip(base0, _normals(base0, True), wave)]
    nb = _normals(base, True)
    core = _offset(base, nb, 7.25)
    add('Buffer planting', -0.30, 0.0, poly=plot)
    add('Site ground (sand & mulch)', 0.0, 0.02, poly=core)
    add('Running track', 0.0, 0.06, outer=_offset(base, nb, -1.25), inner=_offset(base, nb, 1.25))
    add('Cycle & service lane', 0.0, 0.06, outer=_offset(base, nb, 2.75), inner=_offset(base, nb, 6.25))

    # Gateways (Ajman Parks totem + date palm pair at each).
    gates = [('Main entrance (south)', (S(8, 0)[0], -hy), (0.0, 1.0)),
             ('North entrance', (S(58, 0)[0], hy), (0.0, -1.0)),
             ('West entrance (roundabout)', (-hx, S(0, -30)[1]), (1.0, 0.0)),
             ('East entrance', (hx, S(0, -10)[1]), (-1.0, 0.0))]
    gate_trees = []

    def gp(g, u, v):
        (ex, ey), (dx, dy) = g[1], g[2]
        return (ex + dx * u - dy * v, ey + dy * u + dx * v)

    for g in gates:
        uv = [(0, -5), (13, -5)] + [(13 + 5 * math.cos(math.radians(a)), 5 * math.sin(math.radians(a)))
                                    for a in range(-75, 90, 15)] + [(13, 5), (0, 5)]
        add('Plaza paving', 0.0, 0.10, poly=[gp(g, u, v) for u, v in uv])
        add('Signage', 0.10, 3.2, poly=_rect(gp(g, 3, 7)[0], gp(g, 3, 7)[1], 0.9, 0.9))
        gate_trees += [gp(g, 4, 8.5), gp(g, 4, -8.5)]
    entry = [gp(g, 10, 0) for g in gates]

    # The Healing Heart: yin-yang art plaza where the two spines meet.
    H, R = S(10, 6), 15.0

    def hp(deg, r=17.0):
        return (H[0] + r * math.cos(math.radians(deg)), H[1] + r * math.sin(math.radians(deg)))

    rot = 210.0
    light = _yin_yang_half(H[0], H[1], R, rot)
    dark = [(2 * H[0] - x, 2 * H[1] - y) for x, y in light]
    add('Plaza paving', 0.0, 0.10, poly=_ellipse(H[0], H[1], R + 2.5, R + 2.5, n=72))
    add('Yang paving (white limestone)', 0.10, 0.13, poly=light)
    add('Yin paving (black basalt)', 0.10, 0.13, poly=dark)
    eye_l = (H[0] + R / 2 * math.cos(math.radians(rot + 90)), H[1] + R / 2 * math.sin(math.radians(rot + 90)))
    eye_d = (2 * H[0] - eye_l[0], 2 * H[1] - eye_l[1])
    add('Yin paving (black basalt)', 0.10, 0.16, poly=_ellipse(eye_l[0], eye_l[1], 2.2, 2.2, n=24))
    add('Yang paving (white limestone)', 0.10, 0.16, poly=_ellipse(eye_d[0], eye_d[1], 2.2, 2.2, n=24))
    add('Sculpture', 0.16, 5.5, twist=(eye_d[0], eye_d[1], 1.3, 0.5, 5.34, 150.0))
    lines.append(_ellipse(H[0], H[1], R, R, n=96) + [_ellipse(H[0], H[1], R, R, n=96)[0]])
    obstacles.append(('circle', H[0], H[1], R + 2.5))

    def add_path(name, material, ctrl, width):
        raw = _catmull(ctrl, False, 0.5)
        centre = _resample(raw, max(2, int(_length(raw)) + 1), closed=False)
        nrm = _normals(centre, False)
        add(material, 0.0, 0.08, left=_offset(centre, nrm, width / 2), right=_offset(centre, nrm, -width / 2))
        obstacles.append(('path', centre, width / 2))
        paths[name] = centre

    yang, yin = 'Yang paving (white limestone)', 'Yin paving (black basalt)'
    # Yang (light, active) spine: south gate -> Heart -> kids/activities -> west gate.
    add_path('yang south', yang, [entry[0], S(6, -46), S(-2, -28), hp(-112)], 4.0)
    add_path('yang west', yang, [hp(180), S(-25, 12), S(-48, 4), S(-62, -14), S(-85, -28),
                                 S(-104, -32), entry[2]], 4.0)
    # Yin (dark, calm) spine: north gate -> Heart -> quiet garden -> east gate.
    add_path('yin north', yin, [entry[1], S(52, 46), S(38, 30), hp(42)], 4.0)
    add_path('yin east', yin, [hp(-28), S(40, -12), S(62, -22), S(85, -28), S(102, -16), entry[3]], 4.0)

    # Quiet garden: sensory rooms, reflection pool, meditation pods, sculpture walk.
    R1, R2 = S(68, 22), S(95, 30)
    add_path('quiet 1', yin, [S(62, -22), S(58, -2), S(64, 12), (R1[0], R1[1] - 10)], 2.2)
    add_path('quiet 2', yin, [(R1[0] + 10, R1[1]), (R2[0] - 9, R2[1])], 2.2)
    add_path('quiet 3', yin, [(R2[0], R2[1] - 9), S(100, 8), S(104, -14)], 2.2)
    for (cx, cy), r, gaps in ((R1, 10.0, (270, 0)), (R2, 9.0, (180, 270))):
        add('Plaza paving', 0.0, 0.10, poly=_ellipse(cx, cy, r, r, n=48))
        add('Planting mound', 0.10, 0.9, mound=(cx, cy, 3.2, 3.2, 0.0))
        g = sorted(gaps)
        for a0, a1 in ((g[0] + 15, g[1] - 15), (g[1] + 15, g[0] + 345)):
            add('Art wall', 0.10, 1.4, poly=_arc_band(cx, cy, r - 0.4, r, a0, a1))
        obstacles.append(('circle', cx, cy, r))
    P = S(82, -6)
    add('Plaza paving', 0.0, 0.05, poly=_ellipse(P[0], P[1], 17.2, 8.2, -8))
    add('Water', 0.0, 0.08, poly=_ellipse(P[0], P[1], 16.0, 7.0, -8))
    obstacles.append(('ellipse', P[0], P[1], 17.2, 8.2))
    for c in (S(68, -4), S(100, 1)):
        add('Plaza paving', 0.0, 0.10, poly=_ellipse(c[0], c[1], 3.2, 3.2, n=24))
        add('Shade structure', 2.6, 2.75, poly=_ellipse(c[0], c[1], 2.8, 2.8, n=24))
        add('Tree trunk', 0.10, 2.6, poly=_ellipse(c[0], c[1], 0.12, 0.12, n=6))
        obstacles.append(('circle', c[0], c[1], 3.2))
    for c in (S(54, -38), S(-56, 28)):
        add('Plaza paving', 0.0, 0.10, poly=_ellipse(c[0], c[1], 2.5, 2.5, n=24))
        add('Sculpture', 0.10, 4.5, twist=(c[0], c[1], 1.6, 0.6, 4.4, 120.0))
        obstacles.append(('circle', c[0], c[1], 2.5))
    add('Planting mound', 0.0, 1.6, mound=S(80, 44) + (24.0, 6.0, -4.0))

    # Family: amphitheatre facing the Heart, picnic lawn, shaded majlis pergolas.
    for i, (r0, r1) in enumerate(((21, 23), (24, 26), (27, 29))):
        add('Amphitheatre seating', 0.0, 0.45 * (i + 1), poly=_arc_band(H[0], H[1], r0, r1, 55, 125))
    obstacles.append(('circle', H[0], H[1], 29.0))
    add_path('family loop', yang, [S(-44, 6), S(-50, 28), S(-40, 46), S(-12, 44), hp(125, 30)], 2.2)
    L = S(-28, 30)
    add('Lawn', 0.0, 0.05, poly=_ellipse(L[0], L[1], 16, 10, 8))
    for c in (S(36, 5), S(44, 20)):
        add('Plaza paving', 0.0, 0.10, poly=_rect(c[0], c[1], 10, 6))
        add('Shade structure', 2.8, 3.0, poly=_rect(c[0], c[1], 9, 5))
        for ox in (-4, 4):
            for oy in (-2, 2):
                add('Tree trunk', 0.10, 2.8, poly=_rect(c[0] + ox, c[1] + oy, 0.2, 0.2))
        obstacles.append(('rect', c[0] - 5, c[1] - 3, c[0] + 5, c[1] + 3))
    add('Planting mound', 0.0, 0.6, mound=S(26, 44) + (9.0, 3.5, 0.0))
    add('Planting mound', 0.0, 0.5, mound=S(28, -26) + (9.0, 5.0, 30.0))
    B = S(30, -44)
    add_path('services', yang, [S(6, -46), (B[0] - 10, B[1])], 2.2)
    add('Plaza paving', 0.0, 0.10, poly=_rect(B[0], B[1], 23, 12))
    add('Building', 0.10, 4.0, poly=_rect(B[0], B[1], 20, 9))
    obstacles.append(('rect', B[0] - 11.5, B[1] - 6, B[0] + 11.5, B[1] + 6))

    # Kids play garden: yellow rubber surface, shaded equipment, play domes.
    kids = _catmull([S(-46, -48), S(-14, -48), S(-8, -34), S(-12, -16), S(-30, -12), S(-44, -22)], True, 1.0)
    add('Play surface', 0.0, 0.06, poly=kids)
    for c, w, d in ((S(-32, -36), 14, 10), (S(-18, -24), 9, 8)):
        add('Shade structure', 3.2, 3.35, poly=_rect(c[0], c[1], w, d))
        for ox in (-w / 2, w / 2):
            for oy in (-d / 2, d / 2):
                add('Tree trunk', 0.06, 3.2, poly=_rect(c[0] + ox, c[1] + oy, 0.2, 0.2))
        obstacles.append(('rect', c[0] - w / 2, c[1] - d / 2, c[0] + w / 2, c[1] + d / 2))
    c = S(-32, -38)
    add('Play equipment', 0.06, 3.0, poly=_rect(c[0], c[1], 4, 4))
    for c in (S(-40, -26), S(-17, -25), S(-24, -44)):
        add('Play equipment', 0.06, 1.4, mound=c + (2.8, 2.8, 0.0))
    add('Planting mound', 0.0, 0.5, mound=S(-62, -40) + (8.0, 6.0, 0.0))

    # Activities: two multi-use courts, fitness pod, expression art wall + screening berm.
    courts = [S(-92, 4), S(-72, 4)]
    x0, x1 = courts[0][0] - 10.5, courts[1][0] + 10.5
    yc = courts[0][1]
    add('Court apron', 0.0, 0.10, poly=[(x0, yc - 17), (x1, yc - 17), (x1, yc + 17), (x0, yc + 17)])
    obstacles.append(('rect', x0, yc - 17, x1, yc + 17))
    for cx, cy in courts:
        add('Court', 0.10, 0.14, poly=_rect(cx, cy, 15, 28))
        lines.append(_rect(cx, cy, 15, 28) + [_rect(cx, cy, 15, 28)[0]])
        lines.append([(cx - 7.5, cy), (cx + 7.5, cy)])
        lines.append(_ellipse(cx, cy, 1.8, 1.8, n=32) + [_ellipse(cx, cy, 1.8, 1.8, n=32)[0]])
        for sgn in (-1, 1):
            key = [(cx - 2.45, cy + sgn * 14), (cx - 2.45, cy + sgn * 8.2),
                   (cx + 2.45, cy + sgn * 8.2), (cx + 2.45, cy + sgn * 14)]
            lines.append(key)
            lines.append([(cx + 6.6 * math.cos(math.radians(a)), cy + sgn * (12.4 - 6.6 * math.sin(math.radians(a))))
                          for a in range(0, 181, 10)])
    F = S(-88, -44)
    add('Fitness surface', 0.0, 0.08, poly=_ellipse(F[0], F[1], 7, 7, n=40))
    for a in range(0, 360, 72):
        p = (F[0] + 4.5 * math.cos(math.radians(a)), F[1] + 4.5 * math.sin(math.radians(a)))
        add('Play equipment', 0.08, 1.8, poly=_rect(p[0], p[1], 0.8, 1.6))
    obstacles.append(('circle', F[0], F[1], 7))
    W = S(-82, 0)
    add('Art wall', 0.0, 2.4, poly=_arc_band(W[0], W[1], 33.7, 34.0, 62, 118))
    add('Planting mound', 0.0, 1.2, mound=S(-82, 44) + (18.0, 5.0, 0.0))

    # Trees: native perimeter buffer, gateway/avenue palms, zone groves.
    trees = []
    tree_line = _offset(base, nb, -4.6)
    acc, k_n, k_o = 0.0, 0, 0
    for a, b in zip(tree_line, tree_line[1:] + tree_line[:1]):
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        north = b[1] > 0.55 * hy
        if acc >= (8.0 if north else 11.0):
            acc = 0.0
            if min(math.hypot(b[0] - g[1][0], b[1] - g[1][1]) for g in gates) < 13:
                continue
            if north:
                trees.append((b[0], b[1], ('Athel', 'Ghaf')[k_n % 2]))
                k_n += 1
            else:
                trees.append((b[0], b[1], ('Ghaf', 'Sidr', 'Samr')[k_o % 3]))
                k_o += 1
    trees += [(x, y, 'Date palm') for x, y in gate_trees]
    trees += [hp(a, 19.5) + ('Date palm',) for a in (0, 80, 110, 145, 215, 290)]
    avenue = paths['yang south']
    for i in range(8, len(avenue) - 8, 9):
        nx, ny = _normals(avenue, False)[i]
        for sgn in (-1, 1):
            trees.append((avenue[i][0] + sgn * 4.5 * nx, avenue[i][1] + sgn * 4.5 * ny, 'Date palm'))

    groves = [
        (('Ghaf', 'Samr', 'Sidr'), [(60, -46), (72, -50), (90, -47), (104, -40), (106, -24), (66, -32),
                                    (108, 10), (104, 30), (84, 14), (56, 8), (54, 36), (66, 44), (92, 46)]),
        (('Neem', 'Ghaf'), [(-52, 16), (-34, 48), (30, 40), (48, -34), (16, -30), (-6, 46),
                            (40, -30), (-4, -48), (52, 0), (20, 30)]),
        (('Neem',), [(-48, -46), (-8, -50), (-44, -12), (-26, -8), (-4, -14)]),
        (('Ghaf', 'Sidr'), [(-104, -48), (-70, -48), (-56, -46), (-104, 40), (-60, 40),
                            (-52, -24), (-108, 24), (-100, -20)]),
    ]
    safe = _offset(base, nb, 9.0)
    for species, pts in groves:
        for i, (x, y) in enumerate(pts):
            p = S(x, y)
            if _inside(p, safe) and _clear(p, obstacles, 1.5):
                trees.append((p[0], p[1], species[i % len(species)]))

    zones = {
        'Activities': _catmull([S(-108, -50), S(-70, -52), S(-55, -30), S(-52, 0), S(-58, 35),
                                S(-80, 50), S(-106, 40), S(-110, 0)], True, 1.0),
        'Kids play': _catmull([S(-48, -52), S(-10, -52), S(0, -35), S(-4, -12), S(-25, -6),
                               S(-46, -18)], True, 1.0),
        'Family': _catmull([S(-46, -2), S(-52, 40), S(-20, 52), S(20, 52), S(46, 40), S(50, 0),
                            S(46, -50), S(12, -54), S(6, -36), S(2, -12), S(-20, -2)], True, 1.0),
        'Quiet': _catmull([S(54, -52), S(108, -50), S(110, 0), S(106, 50), S(60, 52), S(50, 20),
                           S(56, -20)], True, 1.0),
    }
    labels = [
        (1, 'Main entrance + Ajman Parks gateway', gp(gates[0], 6, 0)),
        (2, 'North entrance (road frontage)', gp(gates[1], 6, 0)),
        (3, 'West entrance (roundabout)', gp(gates[2], 6, 0)),
        (4, 'East entrance', gp(gates[3], 6, 0)),
        (5, 'The Healing Heart: yin-yang art plaza', (H[0], H[1] - 21)),
        (6, 'Community art amphitheatre', hp(90, 25)),
        (7, 'Family picnic lawn', L),
        (8, 'Shaded majlis pergolas', S(40, 12)),
        (9, "Children's play garden (shaded)", S(-28, -30)),
        (10, 'Multi-use sport courts', (courts[0][0], courts[0][1] + 20)),
        (11, 'Outdoor fitness pod', F),
        (12, 'Expression art wall', (W[0], W[1] + 37)),
        (13, 'Scent garden room', R1),
        (14, 'Touch & sound garden room', R2),
        (15, 'Reflection pool + meditation pods', P),
        (16, 'Sculpture walk', S(54, -38)),
        (17, 'Noise-screen planted berms', S(80, 44)),
        (18, 'Prayer room, WC, kiosk, guard', B),
        (19, 'Running track 2.5 m (rubber)', _offset(base, nb, 0)[N_LOOP // 4]),
        (20, 'Cycling + service-cart lane 3.5 m', _offset(base, nb, 4.5)[N_LOOP // 4 + 12]),
        (21, 'Native tree buffer', _offset(base, nb, -4.6)[N_LOOP // 4 + 24]),
    ]
    return {'length': length, 'width': width, 'plot': plot, 'core': core, 'features': features,
            'trees': trees, 'lines': lines, 'labels': labels, 'zones': zones, 'gates': gates,
            'paths': paths}


def _clear(p, obstacles, margin):
    x, y = p
    for ob in obstacles:
        kind = ob[0]
        if kind == 'circle' and math.hypot(x - ob[1], y - ob[2]) < ob[3] + margin:
            return False
        if kind == 'rect' and ob[1] - margin < x < ob[3] + margin and ob[2] - margin < y < ob[4] + margin:
            return False
        if kind == 'ellipse' and ((x - ob[1]) / (ob[3] + margin)) ** 2 + ((y - ob[2]) / (ob[4] + margin)) ** 2 < 1:
            return False
        if kind == 'path' and min(math.hypot(x - q[0], y - q[1]) for q in ob[1]) < ob[2] + margin:
            return False
    return True


# ---------------------------------------------------------------- 3D meshes
def _triangulate(poly):
    idx, tris = list(range(len(poly))), []

    def inside_tri(p, a, b, c):
        d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
        d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
        return d1 >= -1e-12 and d2 >= -1e-12 and d3 >= -1e-12

    while len(idx) > 3:
        n = len(idx)
        for k in range(n):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9:
                continue
            if any(inside_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            del idx[k]
            break
        else:
            raise ValueError('Polygon could not be triangulated.')
    tris.append(tuple(idx))
    return tris


def _clean(poly):
    out = []
    for p in poly:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 1e-6:
        out.pop()
    changed = True
    while changed:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-9:
                del out[i]
                changed = True
                break
    return out[::-1] if _area(out) < 0 else out


class _Mesh(object):
    def __init__(self, name):
        self.data = {'name': name, 'material': name, 'vertices': [], 'faces': []}

    def v(self, x, y, z):
        self.data['vertices'].append((x, y, z))
        return len(self.data['vertices']) - 1

    def tri(self, a, b, c):
        self.data['faces'].append((a, b, c))

    def quad(self, a, b, c, d):
        self.tri(a, b, c)
        self.tri(a, c, d)

    def prism(self, poly, z0, z1):
        poly = _clean(poly)
        lo = [self.v(x, y, z0) for x, y in poly]
        hi = [self.v(x, y, z1) for x, y in poly]
        for a, b, c in _triangulate(poly):
            self.tri(hi[a], hi[b], hi[c])
            self.tri(lo[a], lo[c], lo[b])
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            self.quad(lo[i], lo[j], hi[j], hi[i])

    def loft(self, rings, closed_ends=True):
        """Stack of CCW rings (lists of xyz) joined bottom to top, capped by fans."""
        ids = [[self.v(*p) for p in ring] for ring in rings]
        n = len(rings[0])
        for lo, hi in zip(ids, ids[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.quad(lo[i], lo[j], hi[j], hi[i])
        for ring, top in ((rings[0], False), (rings[-1], True)):
            cx = sum(p[0] for p in ring) / n
            cy = sum(p[1] for p in ring) / n
            c = self.v(cx, cy, ring[0][2])
            r = ids[-1] if top else ids[0]
            for i in range(n):
                j = (i + 1) % n
                if top:
                    self.tri(r[i], r[j], c)
                else:
                    self.tri(c, r[j], r[i])

    def ring(self, outer, inner, z0, z1):
        o0 = [self.v(x, y, z0) for x, y in outer]
        o1 = [self.v(x, y, z1) for x, y in outer]
        i0 = [self.v(x, y, z0) for x, y in inner]
        i1 = [self.v(x, y, z1) for x, y in inner]
        n = len(outer)
        for i in range(n):
            j = (i + 1) % n
            self.quad(o1[i], o1[j], i1[j], i1[i])
            self.quad(o0[j], o0[i], i0[i], i0[j])
            self.quad(o0[i], o0[j], o1[j], o1[i])
            self.quad(i0[j], i0[i], i1[i], i1[j])

    def strip(self, left, right, z0, z1):
        L0 = [self.v(x, y, z0) for x, y in left]
        L1 = [self.v(x, y, z1) for x, y in left]
        R0 = [self.v(x, y, z0) for x, y in right]
        R1 = [self.v(x, y, z1) for x, y in right]
        for i in range(len(left) - 1):
            j = i + 1
            self.quad(R1[i], R1[j], L1[j], L1[i])
            self.quad(R0[j], R0[i], L0[i], L0[j])
            self.quad(R0[i], R0[j], R1[j], R1[i])
            self.quad(L0[j], L0[i], L1[i], L1[j])
        self.quad(L0[0], R0[0], R1[0], L1[0])
        e = len(left) - 1
        self.quad(R0[e], L0[e], L1[e], R1[e])


def _dome_rings(cx, cy, rx, ry, rot, z0, h, steps=5, n=32):
    rings = []
    for k in range(steps):
        t = (math.pi / 2) * k / steps
        rings.append([(x, y, z0 + h * math.sin(t))
                      for x, y in _ellipse(cx, cy, rx * math.cos(t), ry * math.cos(t), rot, n)])
    return rings


def build_model(length=DEFAULT_LENGTH, width=DEFAULT_WIDTH, trees=True):
    """Closed triangle meshes grouped by material, for Revit DirectShapes and previews."""
    return meshes_from_plan(build_plan(length, width), trees)


def meshes_from_plan(plan, trees=True):
    meshes = dict((m[0], _Mesh(m[0])) for m in MATERIALS)
    for f in plan['features']:
        m, z0, z1 = meshes[f['material']], f['z0'], f['z1']
        if 'poly' in f:
            m.prism(f['poly'], z0, z1)
        elif 'outer' in f:
            m.ring(f['outer'], f['inner'], z0, z1)
        elif 'left' in f:
            m.strip(f['left'], f['right'], z0, z1)
        elif 'mound' in f:
            cx, cy, rx, ry, rot = f['mound']
            m.loft(_dome_rings(cx, cy, rx, ry, rot, z0, z1 - z0))
        elif 'twist' in f:
            cx, cy, w, d, h, turn = f['twist']
            rings = []
            for k in range(13):
                s, a = 1.0 - 0.45 * k / 12, math.radians(turn * k / 12)
                c, sn = math.cos(a), math.sin(a)
                rings.append([(cx + (x * c - y * sn) * s, cy + (x * sn + y * c) * s, z0 + h * k / 12)
                              for x, y in _rect(0, 0, w, d)])
            m.loft(rings)
    if trees:
        for x, y, name in plan['trees']:
            _, _, crown, height, palm = SPECIES[name]
            trunk_top = height - (0.6 if palm else crown * 0.9)
            meshes['Tree trunk'].prism(_ellipse(x, y, 0.22 if palm else 0.28, 0.22 if palm else 0.28, n=6),
                                       0.0, trunk_top + 0.4)
            rz, n, rings = (0.8 if palm else crown * 0.7), 12, []
            cz = height - rz
            for k in range(1, 6):
                t = -math.pi / 2 + math.pi * k / 6
                r = math.cos(t)
                ring = []
                for i in range(n):
                    a = 2 * math.pi * i / n
                    rr = crown * r * ((0.55 + 0.45 * abs(math.cos(3 * a))) if palm else 1.0)
                    ring.append((x + rr * math.cos(a), y + rr * math.sin(a), cz + rz * math.sin(t)))
                rings.append(ring)
            meshes['Palm canopy' if palm else 'Tree canopy'].loft(rings)
    return [meshes[m[0]].data for m in MATERIALS if meshes[m[0]].data['faces']]
