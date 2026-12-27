"""Rebuilds every sheet: python tools/draw/build.py [name ...]"""
import importlib,os,sys
from kit import *
here=os.path.dirname(os.path.abspath(__file__));out=os.path.join(here,"..","..","attelage","companions")
for n in sys.argv[1:] or sorted(f[:-3] for f in os.listdir(here) if f.endswith(".py") and f not in("kit.py","build.py")):
    s=planche(importlib.import_module(n).ETATS);assert set(s.getchannel("A").tobytes())<={0,255}
    os.makedirs(os.path.join(out,n),exist_ok=True);s.save(os.path.join(out,n,"sheet.png"));print(n)
