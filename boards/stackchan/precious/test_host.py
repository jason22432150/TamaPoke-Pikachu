#!/usr/bin/env python3
"""Compile the shipped staging result with the pinned host filesystem, never a device."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
UP=Path(sys.argv[1]).resolve()
def run(*args,**kwargs):subprocess.run(list(map(str,args)),check=True,**kwargs)
with tempfile.TemporaryDirectory() as tmp:
    w=Path(tmp);game=w/"TamaPoke"
    run(sys.executable,ROOT/"tools/stage_precious.py",UP,game)
    shutil.copytree(UP/"test/shim",game/"test/shim")
    sys.dont_write_bytecode=True
    from host_hal import prepare
    shim=prepare(UP,game)
    card=w/"card";(card/"pe").mkdir(parents=True);(card/"save").mkdir();(card/"save/legacy").write_bytes(b"untouched")
    smoke=ROOT/"boards/stackchan/precious/smoke.cpp.in"
    sources=["pet.cpp","i18n.cpp","battle.cpp","sdmon.cpp","gestos.cpp","mimos.cpp","mina.cpp","troca.cpp","duelo.cpp","pvp.cpp","dupla.cpp","embedded_mon.cpp","pe_prefs.cpp","test/shim/shim.cpp","desktop/shim/fs.cpp"]
    run(os.environ.get("CXX","c++"),"-std=c++17","-O1","-ffunction-sections","-fdata-sections","-Wl,--gc-sections","-I",game/"test/shim","-I",shim,"-I",game,"-x","c++",smoke,*[game/f for f in sources],"-o",w/"precious-smoke")
    run(w/"precious-smoke",card)
    assert (card/"save/legacy").read_bytes()==b"untouched"
