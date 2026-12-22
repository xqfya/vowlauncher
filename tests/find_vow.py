"""Finds the Vow compiler: VOW_EXE, a vow-lang folder next to this one, or PATH."""
import os, pathlib, shutil, sys

def find():
    beside = pathlib.Path(__file__).resolve().parent.parent.parent / 'vow-lang'
    for p in (os.environ.get('VOW_EXE'), beside / 'vow.exe', beside / 'target/release/vow.exe', shutil.which('vow')):
        if p and os.path.isfile(p): return os.path.abspath(p)
    sys.exit('The Vow compiler was not found. Put vow-lang next to this folder and build it, or set VOW_EXE.')
