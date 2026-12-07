import os, math
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
__file__ = os.path.join(os.getcwd(), "mount.py")
RUN_BUILD = False
exec(open("mount.py").read())
PARTS = make_parts()
ok = True
src = open("check.py").read()
exec(src[src.index("# --- 5. printability"):src.index('print("keyhole: shank"')])
print("PRINT OK" if ok else "PRINT PROBLEMS")
