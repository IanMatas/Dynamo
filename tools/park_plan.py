"""Render the Healing Garden plan, zoning diagram and 3D view; needs matplotlib + numpy.

Run from the repository root: python tools/park_plan.py
"""
import math
import os
import sys
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/healing-garden-matplotlib')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrow, PathPatch, Polygon
from matplotlib.path import Path as MPath
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import park_geometry as pg

OUT = Path(__file__).resolve().parents[1] / 'output'
COL = dict((m[0], '#%02x%02x%02x' % m[1]) for m in pg.MATERIALS)
NORTH = math.radians(90 + (pg.X_AXIS_BEARING_DEG - 90))  # true north in local axes


def outline(f):
    if 'poly' in f:
        return [f['poly']]
    if 'outer' in f:
        return [f['outer'], list(reversed(f['inner']))]  # reversed = hole
    if 'left' in f:
        return [list(f['right']) + list(reversed(f['left']))]
    if 'mound' in f:
        cx, cy, rx, ry, rot = f['mound']
        return [pg._ellipse(cx, cy, rx, ry, rot)]
    cx, cy, w, d = f['twist'][:4]
    return [pg._ellipse(cx, cy, w * 0.7, w * 0.7, n=5)]


def patch(loops, **kw):
    verts, codes = [], []
    for loop in loops:
        verts += list(loop) + [loop[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(loop) - 1) + [MPath.CLOSEPOLY]
    return PathPatch(MPath(verts, codes), **kw)


def context(ax, plan):
    hx, hy = plan['length'] / 2, plan['width'] / 2
    road = dict(color='#c9c9c4', zorder=0, lw=0)
    ax.add_patch(Polygon([(-hx - 40, hy + 4), (hx + 60, hy + 4), (hx + 60, hy + 16), (-hx - 40, hy + 16)], **road))
    ax.add_patch(Polygon([(-hx - 40, hy + 22), (hx + 60, hy + 22), (hx + 60, hy + 46), (-hx - 40, hy + 46)], **road))
    ax.add_patch(Polygon([(-hx - 40, -hy - 4), (hx + 60, -hy - 4), (hx + 60, -hy - 16), (-hx - 40, -hy - 16)], **road))
    ax.add_patch(Polygon([(-hx - 4, -hy - 40), (-hx - 16, -hy - 40), (-hx - 16, hy + 46), (-hx - 4, hy + 46)], **road))
    ax.add_patch(Polygon([(hx + 4, -hy - 40), (hx + 16, -hy - 40), (hx + 16, hy + 16), (hx + 4, hy + 16)], **road))
    ax.add_patch(Circle((-hx - 10, -hy - 10), 19, color='#c9c9c4', zorder=0))
    ax.add_patch(Circle((-hx - 10, -hy - 10), 10, color='#b9c9a0', zorder=0))
    t = dict(ha='center', va='center', fontsize=9, color='#6b6b66', zorder=1, style='italic')
    ax.text(0, hy + 34, 'Sheikh Mohammed bin Rashid Al Maktoum Road', **t)
    ax.text(0, hy + 10, 'Service / frontage road  (on-street parking)', **t)
    ax.text(0, -hy - 10, 'Local road  (on-street parking)', **t)
    ax.text(0, -hy - 30, 'Residential neighbourhood', **t)
    ax.text(-hx - 10, -hy - 10, 'Roundabout', fontsize=7, ha='center', va='center', color='#6b6b66')


def north_arrow(ax, x, y, size=12):
    dx, dy = size * math.cos(NORTH), size * math.sin(NORTH)
    ax.add_patch(FancyArrow(x - dx / 2, y - dy / 2, dx, dy, width=1.6, head_width=5, head_length=5,
                            color='#222', zorder=20))
    ax.text(x + 0.85 * dx, y + 0.85 * dy + 4, 'N', ha='center', fontsize=13, weight='bold', zorder=20)


def scale_bar(ax, x, y):
    for i, (a, b) in enumerate(((0, 10), (10, 25), (25, 50))):
        ax.add_patch(Polygon([(x + a, y), (x + b, y), (x + b, y + 2), (x + a, y + 2)],
                             color='#222' if i % 2 == 0 else '#fff', ec='#222', lw=0.8, zorder=20))
    for d in (0, 10, 25, 50):
        ax.text(x + d, y - 3.5, str(d), ha='center', fontsize=8, zorder=20)
    ax.text(x + 56, y - 3.5, 'm', fontsize=8, zorder=20)


def draw_plan(plan, path_png, path_pdf):
    fig = plt.figure(figsize=(24, 15), facecolor='#f6f3ec')
    ax = fig.add_axes([0.01, 0.06, 0.70, 0.86])
    ax.set_facecolor('#f6f3ec')
    hx, hy = plan['length'] / 2, plan['width'] / 2
    context(ax, plan)
    feats = sorted(enumerate(plan['features']), key=lambda t: (t[1]['material'] == 'Shade structure', t[1]['z1'], t[0]))
    for _, f in feats:
        m = f['material']
        shade = m == 'Shade structure'
        ax.add_patch(patch(outline(f), facecolor=COL[m], alpha=0.55 if shade else 1.0,
                           edgecolor='#7a7a72' if shade or m.startswith('Yang') else 'none',
                           lw=0.5, zorder=10 if shade else 2))
        if 'mound' in f:
            cx, cy, rx, ry, rot = f['mound']
            ax.add_patch(Polygon(pg._ellipse(cx, cy, rx * 0.6, ry * 0.6, rot), color='#ffffff', alpha=0.12, lw=0, zorder=3))
    for line in plan['lines']:
        xs, ys = zip(*line)
        ax.plot(xs, ys, color='white' if len(line) < 90 else '#555', lw=0.7, zorder=4)
    for x, y, name in sorted(plan['trees'], key=lambda t: pg.SPECIES[t[2]][2]):
        _, _, crown, _, palm = pg.SPECIES[name]
        if palm:
            pts = []
            for i in range(24):
                a = 2 * math.pi * i / 24
                r = crown * (1.0 if i % 2 == 0 else 0.45)
                pts.append((x + r * math.cos(a), y + r * math.sin(a)))
            ax.add_patch(Polygon(pts, fc=COL['Palm canopy'], ec='#4d6326', lw=0.5, alpha=0.95, zorder=8))
        else:
            shade_c = {'Ghaf': '#6f9150', 'Sidr': '#5c7f45', 'Samr': '#8ca05a', 'Athel': '#7c9a7a', 'Neem': '#4e7a3c'}[name]
            ax.add_patch(Circle((x + 1.2, y - 1.2), crown, color='#000', alpha=0.10, lw=0, zorder=7))
            ax.add_patch(Circle((x, y), crown, fc=shade_c, ec='#3d5a2c', lw=0.6, alpha=0.92, zorder=8))
            ax.add_patch(Circle((x - crown * 0.25, y + crown * 0.25), crown * 0.45, color='#ffffff', alpha=0.10, lw=0, zorder=9))
    for num, _, (x, y) in plan['labels']:
        ax.add_patch(Circle((x, y), 3.4, fc='#ffffff', ec='#222', lw=0.9, zorder=30))
        ax.text(x, y, str(num), ha='center', va='center', fontsize=8.5, weight='bold', zorder=31)
    north_arrow(ax, hx + 34, hy - 6)
    scale_bar(ax, hx - 50, -hy - 32)
    ax.set_xlim(-hx - 36, hx + 46)
    ax.set_ylim(-hy - 42, hy + 50)
    ax.set_aspect('equal')
    ax.axis('off')

    fig.text(0.015, 0.955, 'THE HEALING GARDEN', fontsize=30, weight='bold', color='#2f4a2a')
    fig.text(0.015, 0.93, 'Neighbourhood park, Ajman  |  Landscape master plan  |  where nature becomes art, '
             'and art becomes a way of connecting with oneself and others', fontsize=12, color='#555')
    side = fig.add_axes([0.72, 0.04, 0.27, 0.90])
    side.axis('off')
    y = 0.985
    side.text(0, y, 'KEY', fontsize=13, weight='bold')
    for num, text, _ in plan['labels']:
        y -= 0.022
        side.text(0.0, y, '%2d' % num, fontsize=10, weight='bold', family='monospace')
        side.text(0.08, y, text, fontsize=10)
    y -= 0.045
    side.text(0, y, 'MATERIALS', fontsize=13, weight='bold')
    swatches = [('Yang paving (white limestone)', 'Yang path: white limestone / light granite'),
                ('Yin paving (black basalt)', 'Yin path: black basalt / dark granite'),
                ('Running track', 'Running track: EPDM rubber'),
                ('Cycle & service lane', 'Cycle + cart lane: coloured asphalt'),
                ('Plaza paving', 'Plaza: permeable sand-tone pavers'),
                ('Play surface', 'Play: poured EPDM safety surface'),
                ('Site ground (sand & mulch)', 'Desert gravel / organic mulch'),
                ('Lawn', 'Lawn: seashore paspalum (TSE irrigated)'),
                ('Planting mound', 'Planted mounds: native shrubs + groundcover'),
                ('Water', 'Reflection pool (recirculating)')]
    for mat, text in swatches:
        y -= 0.023
        side.add_patch(Polygon([(0, y - 0.006), (0.05, y - 0.006), (0.05, y + 0.012), (0, y + 0.012)],
                               fc=COL[mat], ec='#777', lw=0.5, transform=side.transAxes))
        side.text(0.08, y, text, fontsize=10)
    y -= 0.045
    side.text(0, y, 'TREES', fontsize=13, weight='bold')
    counts = {}
    for t in plan['trees']:
        counts[t[2]] = counts.get(t[2], 0) + 1
    for name in sorted(counts, key=lambda n: -counts[n]):
        latin, role = pg.SPECIES[name][:2]
        y -= 0.021
        side.text(0, y, '%s (%s) x%d' % (name, latin, counts[name]), fontsize=9.5)
    y -= 0.04
    side.text(0, y, 'Plot approx. %.0f x %.0f m (estimated from map data;\nconfirm with the Ajman affection plan).'
              % (plan['length'], plan['width']), fontsize=9, color='#555', va='top')
    fig.savefig(path_png, dpi=150, facecolor=fig.get_facecolor())
    fig.savefig(path_pdf, facecolor=fig.get_facecolor())
    plt.close(fig)


def draw_zoning(plan, path_png):
    fig = plt.figure(figsize=(18, 12), facecolor='white')
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.86])
    hx, hy = plan['length'] / 2, plan['width'] / 2
    context(ax, plan)
    ax.add_patch(patch([plan['plot']], fc='#dfe9cf', ec='#5b7a3a', lw=1.2, zorder=1))
    for f in plan['features']:
        if f['material'] in ('Running track', 'Cycle & service lane'):
            ax.add_patch(patch(outline(f), fc=COL[f['material']], alpha=0.7, lw=0, zorder=2))
    centres = {}
    for name, poly in plan['zones'].items():
        c = pg.ZONE_COLOURS[name]
        ax.add_patch(Polygon(poly, fc=c, alpha=0.45, ec=c, lw=2.5, zorder=3))
        xs, ys = zip(*poly)
        centres[name] = (sum(xs) / len(xs), sum(ys) / len(ys))
    notes = {'Quiet': 'QUIET / HEALING\nsensory rooms, pool,\nmeditation, sculpture walk',
             'Activities': 'ACTIVITIES\ncourts, fitness,\nexpression wall',
             'Family': 'FAMILY\nHealing Heart, amphitheatre,\npicnic lawn, majlis',
             'Kids play': 'KIDS PLAY\nshaded play garden'}
    for name, (x, y) in centres.items():
        ax.text(x, y, notes[name], ha='center', va='center', fontsize=11, weight='bold', zorder=6)
    for key in ('yang south', 'yang west', 'yin north', 'yin east'):
        xs, ys = zip(*plan['paths'][key])
        ax.plot(xs, ys, color='#f5f2ea' if key.startswith('yang') else '#262626', lw=5, zorder=5,
                solid_capstyle='round')
    for name, (ex, ey), (dx, dy) in plan['gates']:
        ax.add_patch(FancyArrow(ex - dx * 16, ey - dy * 16, dx * 14, dy * 14, width=2.2, head_width=7,
                                head_length=5, color='#1f6f43', zorder=7))
    north_arrow(ax, hx + 30, hy - 6)
    wind = NORTH + math.radians(45)
    wx, wy = -hx + 10, hy + 24
    ax.add_patch(FancyArrow(wx, wy, -18 * math.cos(wind), -18 * math.sin(wind), width=1.2, head_width=5,
                            head_length=5, color='#4a78b5', zorder=7))
    ax.text(wx - 4, wy + 8, 'Shamal wind (NW)', color='#4a78b5', fontsize=10, weight='bold')
    ax.text(0, hy + 2.5, '))) traffic noise: planted berms + dense native screen on this edge )))', ha='center',
            fontsize=10, color='#b03030', weight='bold', zorder=7)
    sun = NORTH + math.pi
    ax.add_patch(Circle((hx + 30, -hy - 20), 5, color='#f2a900', zorder=7))
    ax.text(hx + 30, -hy - 30, 'sun: south / afternoon west\n-> shade on S + W faces', ha='center', fontsize=9,
            color='#a06d00')
    ax.set_xlim(-hx - 36, hx + 46)
    ax.set_ylim(-hy - 42, hy + 50)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.text(0.02, 0.94, 'THE HEALING GARDEN  |  Zoning + site analysis', fontsize=22, weight='bold', color='#2f4a2a')
    fig.text(0.02, 0.915, 'White = yang (active) spine to kids + activities.  Black = yin (calm) spine to the quiet garden.  '
             'They meet at the Healing Heart in the family zone. Green arrows = entrances.', fontsize=11, color='#444')
    fig.savefig(path_png, dpi=130)
    plt.close(fig)


def draw_3d(length, width, path_png):
    """Painter's-order preview: flat layers drawn bottom-up, then raised objects depth-sorted."""
    plan = pg.build_plan(length, width)
    colours = dict((m[0], np.array(m[1]) / 255.0) for m in pg.MATERIALS)
    light = np.array([-0.4, -0.6, 0.7])
    light /= np.linalg.norm(light)

    def shaded(mesh):
        v = np.array(mesh['vertices'])
        t = v[np.array(mesh['faces'])]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-12)
        keep = n[:, 2] > -0.2                      # bottoms are never seen from above
        k = 0.62 + 0.38 * np.clip(n[keep] @ light, 0, 1)
        return t[keep], np.clip(k[:, None] * colours[mesh['material']], 0, 1)

    fig = plt.figure(figsize=(18, 11), facecolor='#eef0ea')
    ax = fig.add_axes([-0.12, -0.2, 1.24, 1.3], projection='3d', computed_zorder=False)
    ax.set_facecolor('#eef0ea')
    flat = sorted((f for f in plan['features'] if f['z1'] <= 0.2 and 'mound' not in f), key=lambda f: f['z1'])
    for f in flat:
        m = pg._Mesh(f['material'])
        if 'poly' in f:
            m.prism(f['poly'], f['z0'], f['z1'])
        elif 'outer' in f:
            m.ring(f['outer'], f['inner'], f['z0'], f['z1'])
        else:
            m.strip(f['left'], f['right'], f['z0'], f['z1'])
        t, c = shaded(m.data)
        ax.add_collection3d(Poly3DCollection(t, facecolors=c, edgecolors='none', linewidths=0))
    flat_ids = set(id(f) for f in flat)
    raised = dict(plan, features=[f for f in plan['features'] if id(f) not in flat_ids])
    tris, cols = [], []
    for mesh in pg.meshes_from_plan(raised):
        t, c = shaded(mesh)
        tris.extend(t)
        cols.extend(c)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cols, edgecolors='none', linewidths=0))
    hx, hy = length / 2, width / 2
    ax.set_xlim(-hx, hx)
    ax.set_ylim(-hy, hy)
    ax.set_zlim(0, 30)
    ax.set_box_aspect((length, width, 30), zoom=1.0)
    ax.view_init(elev=36, azim=-58)
    ax.axis('off')
    fig.text(0.03, 0.95, 'THE HEALING GARDEN  |  3D massing preview (same geometry as the Revit graph)',
             fontsize=18, weight='bold', color='#2f4a2a')
    fig.savefig(path_png, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    plan = pg.build_plan()
    draw_plan(plan, OUT / 'Healing_Garden_Landscape_Plan.png', OUT / 'Healing_Garden_Landscape_Plan.pdf')
    draw_zoning(plan, OUT / 'Healing_Garden_Zoning.png')
    draw_3d(plan['length'], plan['width'], OUT / 'Healing_Garden_3D_View.png')
    print('written to', OUT)
