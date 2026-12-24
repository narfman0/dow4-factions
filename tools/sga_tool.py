#!/usr/bin/env python3
"""List / extract DoW1 SGA (v2) archives with amorgun/blender_dow's sga.py.

usage: sga_tool.py SGA_PY list ARCHIVE.sga [FILTER]
       sga_tool.py SGA_PY extract ARCHIVE.sga OUTDIR [FILTER]
SGA_PY = path to blender_dow/sga.py (stdlib only). FILTER = case-insensitive substring.
Run it from a clean directory (scratch root has stray .py files that shadow modules).
"""
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location('dow_sga', sys.argv[1])
sga = importlib.util.module_from_spec(spec)
sys.modules['dow_sga'] = sga  # dataclasses needs the module registered
spec.loader.exec_module(sga)
cmd, archive = sys.argv[2], pathlib.Path(sys.argv[3])
arc = sga.SgaArchive.parse(archive)


def walk(node, prefix):
    for name, item in node.items():
        p = f'{prefix}/{name}' if prefix else name
        if item.is_dir():
            yield from walk(item, p)
        else:
            yield p, item


if cmd == 'list':
    flt = (sys.argv[4] if len(sys.argv) > 4 else '').lower()
    for drive, idx in arc.index.items():
        for p, item in walk(idx[''], ''):
            if flt in p.lower():
                print(f'{item.data_size}\t{drive}:{p}')
elif cmd == 'extract':
    out = pathlib.Path(sys.argv[4])
    flt = (sys.argv[5] if len(sys.argv) > 5 else '').lower()
    n = 0
    with arc.open():
        for drive, idx in arc.index.items():
            for p, item in walk(idx[''], ''):
                if flt in p.lower():
                    dst = out / p
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(arc.read_file(item))
                    n += 1
    print(f'extracted {n} files to {out}')
