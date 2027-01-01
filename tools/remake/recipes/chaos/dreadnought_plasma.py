"""Chaos dreadnought with the plasma cannon it can buy: dreadnought.py, another right arm."""
import os, runpy
os.environ["DREADNOUGHT"] = "plasma"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dreadnought.py"), run_name="__main__")
