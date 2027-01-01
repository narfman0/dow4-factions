"""Run with /usr/bin/python3 -B tools/test_dow2_paint.py. No game data needed."""
import gzip
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from PIL import Image
import numpy as np

import dow2_glb as dg


class PaintTest(unittest.TestCase):
    def test_collapsed_parent(self):
        # Havok omits a clavicle. Its local transformation must not be applied twice.
        clav = np.eye(4)
        clav[:2,:2] = [[0,-1],[1,0]]
        clav[:3,3] = [2.,0.,0.]
        values = np.zeros((2,2,12))
        values[:,:,7] = 1
        values[:,:,8:11] = 1
        values[:,1,:3] = [[2.,3.,0.],[2.,4.,0.]]
        output = dg.expand_parents(['chest','arm'], [-1,0], values,
            [('chest',-1,np.eye(4),np.eye(4)), ('clav',0,clav,clav), ('arm',1,clav,np.eye(4))])
        np.testing.assert_allclose(output[:,1,:3], [[3,0,0],[4,0,0]],atol=1e-6)
        self.assertAlmostEqual(abs(output[0,1,6]), np.sqrt(.5))
        self.assertLess(output[0,1,6]*output[0,1,7],0)
        self.assertEqual(values[0,1,0],2)

    def test_small_atlas_all_parts_have_room(self):
        from types import SimpleNamespace
        parts = [SimpleNamespace(variables={'diffusetex': str(i)}, parts=[('mesh', None)],
                                 uv=np.array([[.05,-.95],[.95,-.05]])) for i in range(6)]

        def pictures(game, var, *args, **kw):
            im = Image.new('RGB', (16, 16), (int(var['diffusetex']) * 32, 128, 0))
            return {'color': im, 'paint': im}

        unit = SimpleNamespace(game=None, meshes=parts, pictures=pictures)
        atlas, share = dg.painted_unit(unit, [], {}, 1, 16, 0, ())
        self.assertEqual(share.size, (16, 16))
        for i, part in enumerate(atlas.meshes):
            self.assertTrue(np.all(part.uv[0] < part.uv[1]))
            xy = (part.uv.mean(0) * 16).astype(int)
            self.assertEqual(share.getpixel(tuple(xy))[0], i * 32)

    def room(self, sizes, limit=2048):
        """every picture has at least its own size, none lies on another and all lie on the square"""
        rects, side = dg.lay_out(dict(enumerate(sizes)), limit)
        used = np.zeros((side, side), int)
        for k, size in enumerate(sizes):
            (x, y), (w, h) = rects[k]
            self.assertTrue(w >= size[0] and h >= size[1], f'{size} got {w}x{h} in {sizes}')
            used[y:y + h, x:x + w] += 1
        self.assertEqual((used.min(), used.max()), (1, 1))
        return rects, side

    def test_no_picture_smaller_than_its_source(self):
        # the sizes of Old One Eye, HQ, Ravener, Carnifex, Hive Tyrant, Swarmlord, Warrior, Lictor; then one that needs a larger square than its area says
        for sizes, side in [([(1024, 512), (512, 256), (256, 256), (1024, 1024), (512, 512), (1024, 1024)], 2048),
                            ([(1024, 512), (2048, 1024)], 2048),
                            ([(512, 512), (512, 256), (256, 256), (512, 256)], 1024),
                            ([(1024, 1024), (512, 256), (1024, 512), (512, 512)], 2048),
                            ([(512, 256), (1024, 1024), (512, 512)], 2048),
                            ([(512, 256), (256, 256), (256, 512), (512, 512)], 1024),
                            ([(256, 256), (256, 512), (512, 256), (256, 256)], 1024),
                            ([(1024, 128), (128, 1024)], 2048)]:
            self.assertEqual(self.room(sizes)[1], side)
        # no room at the limit: smaller, but everybody has a place
        rects, side = dg.lay_out({0: (128, 128), 1: (128, 64), 2: (64, 128)}, 128)
        self.assertEqual((side, len(rects)), (128, 3))

    def test_atlas_keeps_all_maps_of_wide_pictures(self):
        # thin stripes across the width are what is lost when a wide picture is squeezed: HQ and Old One Eye
        from types import SimpleNamespace
        sizes = [(256, 128), (128, 64)]
        parts = [SimpleNamespace(variables={'diffusetex': str(i)}, parts=[('mesh', None)], uv=np.array([[0., 0.], [1., 1.]])) for i in range(2)]

        def pictures(game, var, tint, gain, maxtex, maxmap, *args, **kw):
            w, h = sizes[int(var['diffusetex'])]
            im = Image.fromarray(np.repeat((np.indices((h, w))[1] // 2 % 2 * 255).astype(np.uint8)[..., None], 3, 2))
            return {'color': im, 'paint': im, 'orm': dg.shrink(im, maxmap), 'normal': dg.shrink(im, maxmap)}

        unit = SimpleNamespace(game=None, meshes=parts, pictures=pictures)
        atlas, share = dg.painted_unit(unit, [], {}, 1, 256, 256, ())
        maps = [np.asarray(Image.open(io.BytesIO(b)).convert('L'), float) for _, b in atlas.pictures().values()] + [np.asarray(share.convert('L'), float)]
        self.assertEqual(len(maps), 4)
        for m in maps:
            self.assertEqual(m.shape, (256, 256))
            for part, (w, h) in zip(atlas.meshes, sizes):
                lo, hi = np.round(part.uv * 256).astype(int)
                self.assertTrue(np.all(hi - lo >= np.array([w, h]) - 4), f'{w}x{h} got {hi - lo}')  # two points of border on each side
                self.assertGreater(m[lo[1]:hi[1], lo[0]:hi[0]].std(), 80)

    def test_one_conversion_equals_the_installer(self):
        import re
        import retribution
        from unittest import mock
        code = (Path(dg.HERE) / 'pack_dow2.py').read_text()
        size = dict(re.findall(r'"--(maxtex|maxmap)", type=int, default=(\d+)', code))
        installer = re.search(r'"--maxtex", type=int, default=(\d+)', (Path(dg.HERE) / 'better_models.py').read_text())[1]
        self.assertEqual(size, {'maxtex': installer, 'maxmap': installer})
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(retribution.subprocess, 'run', side_effect=StopIteration) as run:
            (Path(tmp) / 'pack').mkdir()
            with self.assertRaises(StopIteration):
                retribution.build(Path(tmp), 'game', 'dow4', 'python', 2048, [], False)
        args = run.call_args[0][0]
        self.assertEqual(args[args.index('--maxmap') + 1], args[args.index('--maxtex') + 1])

    def test_missing_and_blank_teamtex_are_errors(self):
        class Game:
            files = {'unit_dif.dds', 'unit_tem.dds'}

            def read(self, name):
                c = (120, 110, 100, 255) if name == 'unit_dif.dds' else (0, 0, 0, 0)
                return dg.png(Image.new('RGBA', (8, 8), c))

        for team, error in [('not_here', 'missing teamtex'), ('unit_tem', 'no paintable pixels')]:
            with self.assertRaisesRegex(ValueError, error):
                dg.Unit.pictures(Game(), dict(diffusetex='unit_dif', teamtex=team),
                                 dict(b='cdbb98', g='5e3070', r='4a2358', a='2a1a30'), 1, 128, 0, paint=True)

    def test_invalid_tint_cannot_make_incomplete_painted_in(self):
        with self.assertRaisesRegex(ValueError, 'tint'):
            dg.painted_in(dict(b='cdbb98', g='5e3070', r='4a2358', a='2a1a'))

    def test_teamtex_flesh_shell_edges_and_unpainted(self):
        # A block in each source channel, plus untouched diffuse. The two
        # shell shades must follow the same colour, not two different paints.
        tint = dict(b='cdbb98', g='5e3070', r='4a2358', a='2a1a30')
        zones = np.array([[[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0],
                           [0, 0, 0, 1], [0, 0, 0, 0]]], np.float32)
        colour = np.array([[[205,187,152], [94,48,112], [74,35,88],
                            [42,26,48], [124,43,79]]], np.float32) / 255
        own = dg.painted_in(tint)
        self.assertEqual(own, [205,187,152,94,48,112,42,26,48])
        share = dg.paint_shares(zones, colour, own)
        np.testing.assert_allclose(share[0], [[1,0,0],[0,1,0],[0,.75,0],[0,0,1],[0,0,0]], atol=.05)
        # Paint.cs / Recolour.cs: add differences to the *baked* sRGB colour.
        new = np.array([[.2,.4,.5],[.3,.6,.5],[.6,.2,.1]])
        mixed = colour + share @ (new - np.reshape(own, (3,3))/255)
        np.testing.assert_allclose(mixed[0,[0,1,3]], new, atol=.01)
        np.testing.assert_equal(mixed[0,4], colour[0,4])


@unittest.skipUnless(os.getenv('DOW2_GAME') and os.getenv('DOW2_REPO'), 'set DOW2_GAME and DOW2_REPO for local integration')
class ConversionTest(unittest.TestCase):
    def test_every_model_keeps_its_pictures(self):
        """the sizes of the real pictures of every model in dow2.json, at the installer's limit"""
        game, n = dg.d2.Game(os.environ['DOW2_GAME']), 0
        for name, t in json.loads((Path(dg.HERE) / 'dow2.json').read_text())['tyr']['models'].items():
            if 'sculpt' in t:
                continue
            sizes = {}
            for m in dg.Unit(game, t['skeleton'], t['meshes']).meshes:
                if any(part not in t.get('hide', []) for part, _ in m.parts):
                    file = m.variables['diffusetex'].lower() + '.dds'
                    sizes[file] = Image.open(io.BytesIO(game.read(file))).size
            if len(sizes) > 1:
                n += 1
                with self.subTest(name):
                    PaintTest.room(self, list(sizes.values()))
        self.assertGreater(n, 10)

    def test_overrides(self):
        import shutil
        from paint_check import tyrm_picture
        def glb_json(path):
            data = path.read_bytes()
            return json.loads(data[20:20 + struct.unpack_from('<I', data, 12)[0]])
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(Path(os.environ['DOW2_REPO']) / 'pack', repo / 'pack')
            names = ['broodlord', 'ripper_swarm', 'bld_heavyhive', 'bld_elitehive']
            cmd = [sys.executable, '-B', str(Path(dg.HERE) / 'pack_dow2.py'), tmp, os.environ['DOW2_GAME'],
                   *names, '--maxtex', '128', '--maxmap', '64']
            result = subprocess.run(cmd, check=True, text=True, capture_output=True)
            for name in names:
                base = repo / 'out/override/models' / name
                self.assertTrue(base.with_suffix('.paint').exists(), name)
                p = gzip.decompress(base.with_suffix('.paint').read_bytes())
                self.assertEqual(p[:8], b'PNT2' + struct.pack('<I', len(p)-8))
                self.assertEqual(p[8+84:8+88], b'DXT1')
                colour = tyrm_picture(base.with_suffix('.tyrm'))
                self.assertEqual(p[8+12:8+20], colour[12:20])
                self.assertEqual(p[8+28:8+32], colour[28:32])
                shares = np.asarray(Image.open(io.BytesIO(p[8:])).convert('RGB'))
                self.assertEqual(shares.shape[:2], (128,64) if name == 'ripper_swarm' else (128,128))
                self.assertGreater((shares.max(-1)>25).mean(), .01)
                own = json.loads(base.with_suffix('.json').read_text())['paintedIn']
                self.assertEqual(own, [183,159,174,65,32,79,216,205,176] if name == 'broodlord'
                                 else [205,187,152,94,48,112,42,26,48])
                j = glb_json(repo / 'out/dow2' / (name + '.glb'))
                self.assertEqual(len(j['materials']), 1)  # Paint.With only replaces Subs[0].tex
            self.assertIn('tyranid_burrow_02_dif', result.stdout)

    def test_no_maps_or_glb_custom_out_and_odd_limit(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(Path(os.environ['DOW2_REPO']) / 'pack', repo / 'pack')
            out = repo / 'custom'
            result = subprocess.run([sys.executable, '-B', str(Path(dg.HERE) / 'pack_dow2.py'), tmp,
                                     os.environ['DOW2_GAME'], 'termagant', '--maxtex', '201', '--maxmap', '0',
                                     '--drop-glb', '--out', str(out)], capture_output=True, text=True, check=True)
            self.assertEqual({f.suffix for f in out.iterdir()}, {'.paint', '.tyrm', '.json'})
            self.assertFalse((repo / 'out/dow2/termagant.glb').exists())
            self.assertIn('termagant.paint', result.stdout)
            self.assertIn('128x128', result.stdout)


if __name__ == '__main__':
    unittest.main()