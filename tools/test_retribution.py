"""Run with a Tyranids checkout; never writes to it or a game folder."""
import json
from pathlib import Path
import os, sys, tempfile, unittest
import package_pack

HERE = Path(__file__).resolve().parent
repo = Path(sys.argv.pop(1)).resolve()
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def pack(name): return load(repo / 'pack' / (name + '.json'))

class Tyranids(unittest.TestCase):
    @unittest.skipUnless(os.getenv('TYR_MATCH'), 'set TYR_MATCH to a completed AI run')
    def test_match(self):
        folder = Path(os.environ['TYR_MATCH'])
        report = (folder/'match.md').read_text()
        log = (folder/'factions/factions.log').read_text()
        self.assertIn('match decided: **yes**', report)
        self.check_ai(log)
        for unit in ('unit_tyr_gargoyle','unit_tyr_deffkopta_rokkit_default'):
            self.assertIn('no longer offers '+unit, log)
        self.assertNotRegex((folder/'spawns.tsv').read_text(), r'unit_tyr_(stormboy|deffkopta|gargoyle)')
        self.assertRegex(log, r'voices tyr: lines played [1-9]')
        self.assertIn('distinct first takes and advisor clips', log)
        self.assertFalse([line for line in report.splitlines() if 'its lines are still being decoded' in line])

    @unittest.skipUnless(os.getenv('TYR_FILM'), 'set TYR_FILM to a completed combat run')
    def test_film(self):
        log = (Path(os.environ['TYR_FILM'])/'factions/factions.log').read_text()
        self.assertIn('unit film: all scenes done', log)
        self.check_ai(log)

    def check_ai(self, log):
        tyr = [s for s in log.splitlines() if 'ai tyr: phase ' in s]
        self.assertTrue(any('unit upgrades [' in line for line in tyr), 'need Census=true for AI checks')
        self.assertFalse([s[:135] for s in tyr if 'stormboy' in s.lower() or 'deffkopta' in s.lower()])

    def test_roster(self):
        units, mapping = pack('units'), pack('mapping')
        cuts = {'unit_ork_stormboy_choppa_default', 'unit_ork_deffkopta_rokkit_default'}
        self.assertEqual(set(units.get('dropUnits', [])), cuts)
        self.assertIn('comp_ork_t2_stormBoyz', units.get('dropAiCompositions', []))
        self.assertEqual(set(units.get('dropAiUpgrades', [])), {
            'upg_ork_'+u+'_moremodels'+v for u in ('stormboy','deffkopta') for v in ('','2')})
        self.assertEqual(units['abilities']['abi_tyr_shrill_cry']['give'], ['unit_ork_deffkopta'])   # for saved games too, on a unit nobody can buy
        self.assertIn('abi_tyr_leaping_assault', units['abilities'])
        # unit_tyr_gargoyle is known for saved games of 0.6.0 (without it they do not load) and, being in dropUnits, sold nowhere
        self.assertEqual([x['id'] for x in units['units'] if x['donor'] in cuts], ['unit_tyr_gargoyle'])
        self.assertNotRegex(json.dumps(pack('ai')), 'harpies|gargoyle|stormboy|deffkopta')
        names=set(load(HERE/'dow2.json')['tyr']['models'])
        self.assertEqual(set(mapping['models']), names)
        self.assertEqual(set(mapping['units'].values()), names)
        self.assertFalse(set(mapping['cards'].values())-names)
        self.assertNotIn('gargoyle',json.dumps(load(HERE/'dow2_voices.json')))
        self.assertNotRegex(json.dumps(pack('names')), 'Gargoyle|Harpy|Harpies|Norn(?! Emissary)|Trygon|Biovore')
        self.assertEqual(mapping['units']['tyr_norn_emissary*'], 'norn_emissary')   # `norn` stays the Tyrant Guard: older saves have it
        self.assertEqual(mapping['units']['tyr_deffdread_melee*'], 'carnifex_claws')   # the Carnifex' melee upgrade; up to 0.8.0 it made him a Tyrant Guard
        self.assertEqual(mapping['units']['tyr_tyrant_guard*'], 'norn')
        self.assertEqual(mapping['units']['tyr_warrior_talons*'], 'warrior_talons')
        self.assertTrue('Ids("dropUnits", n.DropUnits)' in (HERE.parent/'plugin/Native.cs').read_text())

    def test_meter(self):
        import pack_check
        cfg = pack('pack')
        self.assertEqual(cfg['hud']['word'], 'BIOMASS')
        for slot, letter in zip(pack_check.hud_names.SLOTS, 'BIOMASS'):
            self.assertTrue((HERE/'hud_letters'/f'{slot}-{letter}.png').exists(), 'a player has no font to draw it from')
        self.assertTrue(pack_check.meter_problems(str(repo), {**cfg, 'hud': {}}))
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp)/'out/override/models').mkdir(parents=True)
            self.assertTrue(pack_check.meter_problems(temp, cfg))

    def test_validate_wants_the_meter(self):
        import retribution as rt
        import shutil
        if not (repo/'out/override/hud').exists(): self.skipTest('convert locally first')
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp)/'src'
            shutil.copytree(repo/'out/override', src)
            rt.validate(src)
            (src/'hud/WAAAGH_LetterFill_W.png').unlink()
            with self.assertRaisesRegex(ValueError, 'Biomass meter'): rt.validate(src)

    def test_packaging(self):
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            shutil.copytree(repo/'pack', tmp/'pack')
            for f in ('README.md', 'CREDITS.md'): shutil.copy(repo/f, tmp/f)
            for kind, file in [('models','old.tyrm'),('audio','sfx/old.ogg'),('cards','old.png'),('hud','tyr/a.png')]:
                old = tmp/'out'/kind/file
                old.parent.mkdir(parents=True)
                old.touch()
            with self.assertRaisesRegex(SystemExit, 'no out/override'): package_pack.pack_files(temp, False)  # old art alone: nothing to pack
            if not (repo/'out/override/hud').exists(): self.skipTest('convert locally first')
            (tmp/'out/override').symlink_to(repo/'out/override')
            import retribution as rt
            self.addCleanup(setattr, rt, 'held', rt.held)
            rt.held = lambda: []
            _, files = package_pack.pack_files(temp, False)
            art = [p for p in files if any('/'+f+'/' in p for f in ['audio','models','cards','hud'])]
            self.assertGreater(len(art), 700)
            self.assertFalse([p for p in art if '/override/' not in p or '/old.' in p])
            cfg = tmp/'pack/pack.json'
            cfg.write_text(cfg.read_text(encoding='utf-8').replace('  "localArt": "retribution",\n', ''), encoding='utf-8')
            with self.assertRaisesRegex(SystemExit, 'localArt'): package_pack.pack_files(temp, False)  # how the wrong 0.6.0 zip came about

    def test_withdrawn_art(self):
        import hashlib
        import retribution as rt
        with tempfile.TemporaryDirectory() as temp:
            known = Path(temp)/'here'; known.mkdir()
            src = Path(temp)/'src/models'; src.mkdir(parents=True)
            (src/'termagant.tyrm').write_bytes(b'an old model')
            (known/'tyr_retired_art.txt').write_text('# x\n'+hashlib.sha256(b'an old model').hexdigest()[:16]+'\n')
            here, rt.HERE = rt.HERE, known
            try:
                with self.assertRaisesRegex(ValueError, 'withdrawn art'): rt.validate(src.parent)
            finally: rt.HERE = here
        if (repo/'out/override').exists(): self.assertEqual(rt.retired(repo/'out/override'), [])

    def test_sculpt(self):
        """the one shape that is not Retribution's: only the finished model may exist, on that game's own joints and clips"""
        import shutil
        import retribution as rt
        self.assertEqual(list(rt.sculpts()), ['norn_emissary'])
        if not (repo/'out/override/models/norn_emissary.tyrm').exists(): self.skipTest('convert locally first')
        with tempfile.TemporaryDirectory() as temp:   # a player's own conversion has no sculpt: the downloaded model stays
            tmp = Path(temp); src = tmp/'src'; root = tmp/'BepInEx/plugins/DoW4Factions/packs/tyr'
            shutil.copytree(repo/'pack', root)
            shutil.copytree(repo/'out/override', src)
            for k in rt.KINDS: shutil.copytree(src/k, root/k/'override')
            for f in rt.files_of('norn_emissary'): (src/f).unlink()
            self.assertEqual(rt.absent(src), {'norn_emissary'})
            rt.install(root, src, True)
            for f in rt.files_of('norn_emissary'):
                self.assertEqual((root/f.replace('/', '/override/', 1)).read_bytes(), (repo/'out/override'/f).read_bytes())
            (src/'models/norn_emissary.paint').touch()   # a part of it is no conversion
            with self.assertRaises((ValueError, OSError)): rt.validate(src)

    def test_held(self):
        """without "ship" a download holds no art, button or list entry of the sculpt (README and CREDITS name him since he ships in 0.8.0): the tables are those from before it, but for the unit that saved games may have"""
        import retribution as rt
        self.addCleanup(setattr, rt, 'held', rt.held)
        name, inside = 'norn_emissary', package_pack.TOP + 'packs/tyr/'
        content = lambda f: (f if isinstance(f, bytes) else Path(f).read_bytes()).decode('utf-8')
        art = (repo/'out/override/hud').exists()
        rt.held = lambda: []
        _, whole = package_pack.pack_files(str(repo), not art)
        rt.held = lambda: [name]
        _, less = package_pack.pack_files(str(repo), not art)
        for f in ('README.md', 'CREDITS.md'):
            self.assertIn('Kaitech', content(whole[inside+f]))
            self.assertNotIn('<!--', content(whole[inside+f]))
        self.assertIn('machines take damage instead |\n\n', content(whole[inside+'README.md']))   # still a row of the table
        t = {f: json.loads(content(less[inside+f+'.json'])) for f in ('units', 'mapping', 'ai')}
        self.assertNotIn('emissary', json.dumps(t['ai']))
        self.assertFalse([o for o in t['units']['offers'] if o['unit'] == 'unit_tyr_norn_emissary'])
        self.assertEqual(t['units']['extra']['unit_tyr_norn_emissary']['card'], 'norn')   # known: else its saved games do not load
        self.assertEqual(t['mapping']['units']['tyr_norn_emissary*'], 'norn')
        self.assertNotIn(name, list(t['mapping']['models']) + list(t['mapping']['cards']) + list(t['mapping']['units'].values()))
        for f in ('units', 'mapping', 'ai'):   # the repository's tables are untouched, the download with him has them as they are
            self.assertEqual(json.loads(content(whole[inside+f+'.json'])), pack(f))
        if not art: self.skipTest('convert locally first')
        gone = {n[len(inside):] for n in whole if n not in less}
        self.assertLessEqual({f.replace('/', '/override/', 1) for f in rt.files_of(name)}, gone)
        self.assertFalse([n for n in less if 'emissary' in n])
        self.assertFalse([n for n in gone if 'emissary' not in n])
        voices, index = (json.loads(content(less[inside+'audio/override/'+f])) for f in ('voices.json', 'index.json'))
        self.assertEqual(voices['ids']['_'+name], ['norn'])
        self.assertNotIn('emissary', json.dumps(index))

    def test_upgrade(self):
        import retribution as rt
        import shutil
        if not (repo/'out/override/cards/faction.png').exists(): self.skipTest('convert locally first')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/'BepInEx/plugins/DoW4Factions/packs/tyr'
            shutil.copytree(repo/'pack',root)
            src = repo/'out/override'
            for k in ['audio','cards','models','hud']:
                old=root/k/'override/old'
                old.parent.mkdir(parents=True)
                old.write_text('preserve')
            with self.assertRaises(ValueError): rt.install(root,src,False)
            self.assertTrue((root/'hud/override/old').exists())
            backup=rt.install(root,src,True)
            for k in ['audio','cards','models','hud']:
                self.assertEqual((backup/k/'override/old').read_text(),'preserve')
                self.assertFalse((root/k/'override/old').exists())
            import hud_names
            self.assertLessEqual(hud_names.NEEDED, {p.stem for p in (root/'hud/override').glob('*.png')})  # without them the meter says WAAAGH!
            self.assertEqual([p.name for p in (root/'hud').iterdir()], ['override'])  # Pack.cs refuses anything beside it
            self.assertEqual(len(list((root/'models/override').glob('*.paint'))), 34 + len(rt.levels()))
            self.assertEqual(len(list((root/'cards/override').rglob('*.png'))),73)
            self.assertTrue((root/'audio/override/index.json').exists())
            self.assertTrue((root/'icons.json').exists())
            rt.install(root,None,True)
            self.assertFalse((root/'models').exists())

if __name__ == '__main__': unittest.main()