import ast
import json
import math
import unittest
from collections import Counter
from pathlib import Path

import park_geometry as pg

ROOT = Path(__file__).resolve().parents[1]


def inside_plot(p, hx, hy, r=18.0, tol=1e-6):
    x, y = abs(p[0]), abs(p[1])
    if x > hx + tol or y > hy + tol:
        return False
    if x > hx - r and y > hy - r:
        return math.hypot(x - (hx - r), y - (hy - r)) <= r + tol
    return True


class HealingGardenChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = pg.build_plan()
        cls.meshes = pg.build_model()

    def test_closed_oriented_nondegenerate_meshes(self):
        for m in self.meshes:
            directed, undirected = Counter(), Counter()
            for face in m['faces']:
                self.assertEqual(len(set(face)), 3, m['name'])
                a, b, c = [m['vertices'][i] for i in face]
                u = [b[i] - a[i] for i in range(3)]
                v = [c[i] - a[i] for i in range(3)]
                cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                self.assertGreater(sum(t * t for t in cross), 1e-12, m['name'])
                for e in ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])):
                    directed[e] += 1
                    undirected[tuple(sorted(e))] += 1
            self.assertTrue(all(n == 2 for n in undirected.values()), m['name'])
            for a, b in directed:
                self.assertEqual(directed[a, b], directed[b, a], m['name'])
            self.assertTrue(all(math.isfinite(x) for p in m['vertices'] for x in p), m['name'])

    def test_built_elements_stay_inside_the_plot(self):
        for length, width in ((250.0, 140.0), (220.0, 120.0), (300.0, 170.0)):
            for m in pg.build_model(length, width, trees=False):
                for p in m['vertices']:
                    self.assertTrue(inside_plot(p, length / 2, width / 2), (m['name'], p))

    def test_programme_and_zones(self):
        self.assertEqual(set(self.plan['zones']), {'Quiet', 'Activities', 'Family', 'Kids play'})
        materials = {f['material'] for f in self.plan['features']}
        for needed in ('Running track', 'Cycle & service lane', 'Yin paving (black basalt)',
                       'Yang paving (white limestone)', 'Play surface', 'Court', 'Water'):
            self.assertIn(needed, materials)
        self.assertEqual(len(self.plan['gates']), 4)
        self.assertEqual([n for n, _, _ in self.plan['labels']], list(range(1, 22)))

    def test_trees_are_uae_palette_and_clear_of_paths(self):
        self.assertGreater(len(self.plan['trees']), 80)
        for x, y, name in self.plan['trees']:
            self.assertIn(name, pg.SPECIES)
        core = self.plan['core']
        for x, y, name in self.plan['trees']:
            if pg._inside((x, y), core):
                for key in ('yin east', 'yang west', 'family loop'):
                    d = min(math.hypot(x - q[0], y - q[1]) for q in self.plan['paths'][key])
                    self.assertGreater(d, 2.0, (name, x, y, key))

    def test_reproducible_and_invalid_inputs(self):
        self.assertEqual(self.meshes, pg.build_model())
        for args in ((float('nan'), 140), (250, 0), (200, 140), (250, 180), ('250', 140)):
            with self.assertRaises(ValueError):
                pg.build_plan(*args)

    def test_graph_wiring_and_embedded_code(self):
        g = json.loads((ROOT / 'Healing_Garden_Revit2026.dyn').read_text())
        self.assertEqual(g['View']['Dynamo']['RunType'], 'Manual')
        node = g['Nodes'][-1]
        self.assertEqual(node['Engine'], 'CPython3')
        ast.parse(node['Code'])
        self.assertEqual(node['Code'], (ROOT / 'park_geometry.py').read_text() + '\n\n'
                         + (ROOT / 'park_revit_node.py').read_text())
        self.assertEqual(len(g['Nodes']), 4)
        outputs = {p['Id'] for n in g['Nodes'] for p in n['Outputs']}
        inputs = {p['Id'] for n in g['Nodes'] for p in n['Inputs']}
        self.assertEqual({c['End'] for c in g['Connectors']}, inputs)
        for c in g['Connectors']:
            self.assertIn(c['Start'], outputs)


if __name__ == '__main__':
    unittest.main()
