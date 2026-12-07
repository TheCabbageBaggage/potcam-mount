import os, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
__file__ = os.path.join(os.getcwd(), "mount.py")
t0 = time.time()
RUN_BUILD = False
exec(open("mount.py").read())
mode = os.environ.get("PCM_MODE", "check")
if mode in ("check", "all"):
    exec(open("check.py").read())
if mode in ("build", "all"):
    build(globals().get("PARTS"))
print(f"done in {time.time() - t0:.0f} s")
